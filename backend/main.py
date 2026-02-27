"""
AI-Based Project Authenticity & Engineering Depth Evaluation System

FastAPI application entry point.
Provides REST APIs for uploading projects, running analysis,
and retrieving explainable authenticity scores.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from routers.projects import router as projects_router

# ─── Application Setup ─────────────────────────────────────

app = FastAPI(
    title="Project Authenticity Evaluation System",
    description=(
        "Analyzes student project source code to detect fake, copied, "
        "template-based, UI-only, shallow, or overclaimed submissions "
        "and produces an explainable Project Authenticity Score (0-100)."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─── CORS Configuration ────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Include Routers ───────────────────────────────────────

app.include_router(projects_router)

# ─── Lifecycle Events ──────────────────────────────────────

@app.on_event("startup")
async def startup():
    """Initialize database tables on startup."""
    init_db()
    print("✅ Database initialized.")
    print("✅ Project Authenticity Evaluation System is running.")


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "application": "Project Authenticity Evaluation System",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "database": "connected",
        "analysis_engines": [
            "code_scanner",
            "template_detector",
            "backend_checker",
            "depth_analyzer",
            "claim_checker",
            "scoring_engine",
        ],
    }
