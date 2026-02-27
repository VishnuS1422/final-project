"""
SQLAlchemy ORM models for the Project Authenticity System.
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, JSON
from sqlalchemy.sql import func
from database import Base


class Project(Base):
    """Represents a submitted project for analysis."""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    submitted_at = Column(DateTime, server_default=func.now())
    file_path = Column(String(512), nullable=True)
    git_url = Column(String(512), nullable=True)
    status = Column(String(50), default="pending")  # pending, analyzing, completed, failed
    languages_detected = Column(JSON, default=list)
    frameworks_detected = Column(JSON, default=list)
    total_files = Column(Integer, default=0)
    total_lines = Column(Integer, default=0)
    claims_text = Column(Text, nullable=True)


class AnalysisResult(Base):
    """Stores the complete analysis result for a project."""
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    project_id = Column(Integer, nullable=False, index=True)
    analyzed_at = Column(DateTime, server_default=func.now())

    # Overall score
    authenticity_score = Column(Float, default=0.0)
    score_label = Column(String(50), default="Unknown")

    # Dimension sub-scores (0-100 each)
    originality_score = Column(Float, default=0.0)
    backend_reality_score = Column(Float, default=0.0)
    architecture_depth_score = Column(Float, default=0.0)
    code_complexity_score = Column(Float, default=0.0)
    claim_consistency_score = Column(Float, default=0.0)

    # Flags
    flags = Column(JSON, default=list)

    # Detailed explanations per dimension
    originality_details = Column(JSON, default=dict)
    backend_reality_details = Column(JSON, default=dict)
    architecture_depth_details = Column(JSON, default=dict)
    code_complexity_details = Column(JSON, default=dict)
    claim_consistency_details = Column(JSON, default=dict)

    # Code metrics summary
    code_metrics = Column(JSON, default=dict)

    # Human-readable summary
    summary = Column(Text, nullable=True)


class TemplateFingerprint(Base):
    """Known template fingerprints for similarity detection."""
    __tablename__ = "template_fingerprints"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    framework = Column(String(100), nullable=True)
    file_structure_hash = Column(String(256), nullable=False)
    key_files = Column(JSON, default=list)
    characteristic_patterns = Column(JSON, default=list)
    created_at = Column(DateTime, server_default=func.now())
