"""
API Router for project-related endpoints.

Handles:
- Project ZIP upload and analysis
- Analysis result retrieval
- Project listing
- Claim submission
"""

import os
import shutil
import tempfile
import zipfile
from typing import List

from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Project, AnalysisResult
from schemas import (
    ProjectResponse,
    AnalysisResultResponse,
    ProjectWithAnalysis,
    ClaimsSubmitRequest,
)
from analyzers.code_scanner import scan_project
from analyzers.template_detector import analyze_template_similarity
from analyzers.backend_checker import analyze_backend_reality
from analyzers.depth_analyzer import analyze_project_depth
from analyzers.claim_checker import analyze_claim_consistency
from scoring.engine import calculate_authenticity_score

router = APIRouter(prefix="/api/projects", tags=["Projects"])

# Directory to store uploaded projects
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=ProjectWithAnalysis)
async def upload_project(
    file: UploadFile = File(...),
    name: str = Form(...),
    claims_text: str = Form(default=""),
    db: Session = Depends(get_db),
):
    """
    Upload a project ZIP file for analysis.
    
    - Accepts a ZIP file containing project source code
    - Extracts and scans the code
    - Runs all analysis engines
    - Returns the complete analysis result with score
    """
    # Validate file type
    if not file.filename.endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Only ZIP files are accepted. Please upload a .zip file."
        )

    # Save uploaded file
    project_dir = os.path.join(UPLOAD_DIR, f"project_{name.replace(' ', '_')}")
    os.makedirs(project_dir, exist_ok=True)

    zip_path = os.path.join(project_dir, file.filename)
    try:
        with open(zip_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Extract ZIP
    extract_dir = os.path.join(project_dir, "extracted")
    try:
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_dir)
    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid ZIP file.")

    # Find the actual project root (handle nested single folder)
    project_root = _find_project_root(extract_dir)

    # Create project record
    project = Project(
        name=name,
        file_path=project_root,
        status="analyzing",
        claims_text=claims_text if claims_text else None,
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    try:
        # Run analysis pipeline
        analysis_result = _run_analysis(project_root, claims_text)

        # Update project metadata
        project.languages_detected = list(analysis_result["scan"]["languages"].keys())
        project.frameworks_detected = analysis_result["scan"]["frameworks"]
        project.total_files = analysis_result["scan"]["total_files"]
        project.total_lines = analysis_result["scan"]["total_lines"]
        project.status = "completed"

        # Store analysis result
        scoring = analysis_result["scoring"]
        db_result = AnalysisResult(
            project_id=project.id,
            authenticity_score=scoring["authenticity_score"],
            score_label=scoring["score_label"],
            originality_score=scoring["dimension_scores"]["originality"],
            backend_reality_score=scoring["dimension_scores"]["backend_reality"],
            architecture_depth_score=scoring["dimension_scores"]["architecture_depth"],
            code_complexity_score=scoring["dimension_scores"]["code_complexity"],
            claim_consistency_score=scoring["dimension_scores"]["claim_consistency"],
            flags=scoring["flags"],
            originality_details=scoring["dimension_explanations"]["originality"],
            backend_reality_details=scoring["dimension_explanations"]["backend_reality"],
            architecture_depth_details=scoring["dimension_explanations"]["architecture_depth"],
            code_complexity_details=scoring["dimension_explanations"]["code_complexity"],
            claim_consistency_details=scoring["dimension_explanations"]["claim_consistency"],
            code_metrics=scoring["code_metrics"],
            summary=scoring["summary"],
        )
        db.add(db_result)
        db.commit()
        db.refresh(db_result)

        return ProjectWithAnalysis(
            project=ProjectResponse.model_validate(project),
            analysis=AnalysisResultResponse.model_validate(db_result),
        )

    except Exception as e:
        project.status = "failed"
        db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@router.get("/", response_model=List[ProjectResponse])
async def list_projects(db: Session = Depends(get_db)):
    """List all submitted projects."""
    projects = db.query(Project).order_by(Project.submitted_at.desc()).all()
    return [ProjectResponse.model_validate(p) for p in projects]


@router.get("/{project_id}", response_model=ProjectWithAnalysis)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a project with its analysis result."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    analysis = (
        db.query(AnalysisResult)
        .filter(AnalysisResult.project_id == project_id)
        .order_by(AnalysisResult.analyzed_at.desc())
        .first()
    )

    return ProjectWithAnalysis(
        project=ProjectResponse.model_validate(project),
        analysis=AnalysisResultResponse.model_validate(analysis) if analysis else None,
    )


@router.delete("/{project_id}")
async def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Delete a project and its analysis results."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    # Delete analysis results
    db.query(AnalysisResult).filter(AnalysisResult.project_id == project_id).delete()
    
    # Delete project files
    if project.file_path and os.path.exists(project.file_path):
        try:
            shutil.rmtree(os.path.dirname(project.file_path))
        except OSError:
            pass

    db.delete(project)
    db.commit()
    return {"message": f"Project '{project.name}' deleted successfully."}


@router.post("/{project_id}/reanalyze", response_model=ProjectWithAnalysis)
async def reanalyze_project(
    project_id: int,
    claims_text: str = Form(default=""),
    db: Session = Depends(get_db),
):
    """Re-run analysis on an existing project, optionally with updated claims."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    
    if not project.file_path or not os.path.exists(project.file_path):
        raise HTTPException(status_code=400, detail="Project files not found on disk.")

    if claims_text:
        project.claims_text = claims_text

    project.status = "analyzing"
    db.commit()

    try:
        analysis_result = _run_analysis(project.file_path, project.claims_text or "")
        scoring = analysis_result["scoring"]

        # Delete old analysis results
        db.query(AnalysisResult).filter(AnalysisResult.project_id == project_id).delete()

        db_result = AnalysisResult(
            project_id=project.id,
            authenticity_score=scoring["authenticity_score"],
            score_label=scoring["score_label"],
            originality_score=scoring["dimension_scores"]["originality"],
            backend_reality_score=scoring["dimension_scores"]["backend_reality"],
            architecture_depth_score=scoring["dimension_scores"]["architecture_depth"],
            code_complexity_score=scoring["dimension_scores"]["code_complexity"],
            claim_consistency_score=scoring["dimension_scores"]["claim_consistency"],
            flags=scoring["flags"],
            originality_details=scoring["dimension_explanations"]["originality"],
            backend_reality_details=scoring["dimension_explanations"]["backend_reality"],
            architecture_depth_details=scoring["dimension_explanations"]["architecture_depth"],
            code_complexity_details=scoring["dimension_explanations"]["code_complexity"],
            claim_consistency_details=scoring["dimension_explanations"]["claim_consistency"],
            code_metrics=scoring["code_metrics"],
            summary=scoring["summary"],
        )
        db.add(db_result)
        project.status = "completed"
        db.commit()
        db.refresh(db_result)

        return ProjectWithAnalysis(
            project=ProjectResponse.model_validate(project),
            analysis=AnalysisResultResponse.model_validate(db_result),
        )

    except Exception as e:
        project.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Re-analysis failed: {str(e)}")


# ─── Internal Helpers ───────────────────────────────────────

def _find_project_root(extract_dir: str) -> str:
    """
    Find the actual project root directory.
    If the ZIP contains a single top-level folder, use that as root.
    """
    entries = os.listdir(extract_dir)
    if len(entries) == 1:
        single_entry = os.path.join(extract_dir, entries[0])
        if os.path.isdir(single_entry):
            return single_entry
    return extract_dir


def _run_analysis(project_root: str, claims_text: str) -> dict:
    """Run the complete analysis pipeline on a project directory."""
    
    # Step 1: Scan the project
    scan_result = scan_project(project_root)
    
    # Step 2: Template similarity analysis
    originality_result = analyze_template_similarity(
        file_tree=scan_result["file_tree"],
        content_cache=scan_result["content_cache"],
    )

    # Step 3: Backend reality check
    backend_result = analyze_backend_reality(
        file_tree=scan_result["file_tree"],
        content_cache=scan_result["content_cache"],
        frameworks=scan_result["frameworks"],
    )

    # Step 4: Architecture depth analysis
    depth_result = analyze_project_depth(
        file_tree=scan_result["file_tree"],
        content_cache=scan_result["content_cache"],
        total_files=scan_result["total_files"],
        total_lines=scan_result["total_lines"],
    )

    # Step 5: Claim consistency check
    claim_result = analyze_claim_consistency(
        claims_text=claims_text,
        content_cache=scan_result["content_cache"],
        frameworks=scan_result["frameworks"],
    )

    # Step 6: Calculate final score
    scoring_result = calculate_authenticity_score(
        originality_result=originality_result,
        backend_result=backend_result,
        depth_result=depth_result,
        claim_result=claim_result,
    )

    return {
        "scan": scan_result,
        "originality": originality_result,
        "backend": backend_result,
        "depth": depth_result,
        "claims": claim_result,
        "scoring": scoring_result,
    }
