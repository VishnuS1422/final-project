"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


# ─── Request Schemas ────────────────────────────────────────

class ProjectUploadRequest(BaseModel):
    name: str
    claims_text: Optional[str] = None
    git_url: Optional[str] = None


class ClaimsSubmitRequest(BaseModel):
    project_id: int
    claims_text: str


# ─── Response Schemas ───────────────────────────────────────

class ProjectResponse(BaseModel):
    id: int
    name: str
    submitted_at: Optional[datetime] = None
    status: str
    languages_detected: List[str] = []
    frameworks_detected: List[str] = []
    total_files: int = 0
    total_lines: int = 0
    claims_text: Optional[str] = None

    class Config:
        from_attributes = True


class DimensionDetail(BaseModel):
    score: float
    explanation: str
    evidence: List[str] = []


class AnalysisResultResponse(BaseModel):
    id: int
    project_id: int
    analyzed_at: Optional[datetime] = None
    authenticity_score: float
    score_label: str
    originality_score: float
    backend_reality_score: float
    architecture_depth_score: float
    code_complexity_score: float
    claim_consistency_score: float
    flags: List[str] = []
    originality_details: Dict[str, Any] = {}
    backend_reality_details: Dict[str, Any] = {}
    architecture_depth_details: Dict[str, Any] = {}
    code_complexity_details: Dict[str, Any] = {}
    claim_consistency_details: Dict[str, Any] = {}
    code_metrics: Dict[str, Any] = {}
    summary: Optional[str] = None

    class Config:
        from_attributes = True


class ProjectWithAnalysis(BaseModel):
    project: ProjectResponse
    analysis: Optional[AnalysisResultResponse] = None
