"""
Scoring Engine - Generates the final Project Authenticity Score (0-100).

Combines all analysis dimensions into a weighted, explainable score
with human-readable reasoning for each component.
"""

from typing import Dict, List


# ─── Score Weights ──────────────────────────────────────────

DIMENSION_WEIGHTS = {
    "originality": 0.25,
    "backend_reality": 0.25,
    "architecture_depth": 0.20,
    "code_complexity": 0.15,
    "claim_consistency": 0.15,
}

# ─── Score Range Labels ────────────────────────────────────

SCORE_RANGES = [
    (0, 30, "Likely Fake / Copied", "critical"),
    (31, 60, "Partially Genuine, Shallow", "warning"),
    (61, 80, "Mostly Genuine", "moderate"),
    (81, 100, "Genuine, Strong Engineering", "excellent"),
]

# ─── Flag Definitions ──────────────────────────────────────

FLAG_DEFINITIONS = {
    "COPIED": {
        "label": "Likely Copied",
        "description": "High similarity to known templates or very low code diversity.",
        "condition": lambda scores: scores.get("originality", 100) < 40,
    },
    "UI_ONLY": {
        "label": "UI-Only Project",
        "description": "No real backend logic, database, or API implementation found.",
        "condition": lambda scores: scores.get("backend_reality", 100) < 25,
    },
    "MOCK_BACKEND": {
        "label": "Mock/Fake Backend",
        "description": "Backend appears to use mock data or hardcoded responses.",
        "condition": lambda scores: (
            25 <= scores.get("backend_reality", 100) < 50
        ),
    },
    "SHALLOW": {
        "label": "Shallow Implementation",
        "description": "Code lacks architectural depth, error handling, and validation.",
        "condition": lambda scores: scores.get("architecture_depth", 100) < 35,
    },
    "OVERCLAIMED": {
        "label": "Overclaimed Features",
        "description": "Significant mismatch between claimed features and actual code.",
        "condition": lambda scores: scores.get("claim_consistency", 100) < 40,
    },
    "LOW_COMPLEXITY": {
        "label": "Low Complexity",
        "description": "Code has very little decision logic or algorithmic complexity.",
        "condition": lambda scores: scores.get("code_complexity", 100) < 20,
    },
    "AI_GENERATED": {
        "label": "Possibly AI-Generated",
        "description": "Code patterns suggest automated or AI-assisted generation.",
        "condition": lambda scores: scores.get("ai_style_score", 0) > 60,
    },
}


def calculate_authenticity_score(
    originality_result: Dict,
    backend_result: Dict,
    depth_result: Dict,
    claim_result: Dict,
) -> Dict:
    """
    Calculate the final weighted authenticity score with full explanations.
    
    Parameters:
    - originality_result: from template_detector
    - backend_result: from backend_checker
    - depth_result: from depth_analyzer
    - claim_result: from claim_checker
    
    Returns:
    - authenticity_score: final 0-100 score
    - score_label: human-readable label
    - dimension_scores: per-dimension breakdown
    - flags: triggered warning flags
    - summary: overall human-readable summary
    - dimension_explanations: detailed per-dimension reasoning
    """
    # Extract dimension scores
    dimension_scores = {
        "originality": originality_result.get("originality_score", 50),
        "backend_reality": backend_result.get("backend_reality_score", 50),
        "architecture_depth": depth_result.get("architecture_depth_score", 50),
        "code_complexity": depth_result.get("code_complexity_score", 50),
        "claim_consistency": claim_result.get("claim_consistency_score", 50),
    }

    # Additional metadata for flag evaluation
    extended_scores = {
        **dimension_scores,
        "ai_style_score": originality_result.get("ai_style_score", 0),
    }

    # Calculate weighted final score
    final_score = sum(
        dimension_scores[dim] * weight
        for dim, weight in DIMENSION_WEIGHTS.items()
    )
    final_score = round(min(100, max(0, final_score)), 1)

    # Determine score label
    score_label = "Unknown"
    score_severity = "moderate"
    for low, high, label, severity in SCORE_RANGES:
        if low <= final_score <= high:
            score_label = label
            score_severity = severity
            break

    # Evaluate flags
    triggered_flags = []
    for flag_id, flag_def in FLAG_DEFINITIONS.items():
        if flag_def["condition"](extended_scores):
            triggered_flags.append({
                "id": flag_id,
                "label": flag_def["label"],
                "description": flag_def["description"],
            })

    # Build dimension explanations
    dimension_explanations = {
        "originality": {
            "score": dimension_scores["originality"],
            "weight": f"{DIMENSION_WEIGHTS['originality']*100:.0f}%",
            "explanation": originality_result.get("explanation", ""),
            "evidence": originality_result.get("evidence", []),
        },
        "backend_reality": {
            "score": dimension_scores["backend_reality"],
            "weight": f"{DIMENSION_WEIGHTS['backend_reality']*100:.0f}%",
            "explanation": backend_result.get("explanation", ""),
            "evidence": backend_result.get("evidence", []),
            "project_type": backend_result.get("project_type", "unknown"),
        },
        "architecture_depth": {
            "score": dimension_scores["architecture_depth"],
            "weight": f"{DIMENSION_WEIGHTS['architecture_depth']*100:.0f}%",
            "explanation": depth_result.get("explanation", ""),
            "evidence": depth_result.get("evidence", []),
        },
        "code_complexity": {
            "score": dimension_scores["code_complexity"],
            "weight": f"{DIMENSION_WEIGHTS['code_complexity']*100:.0f}%",
            "explanation": (
                f"Average complexity of {depth_result.get('complexity_metrics', {}).get('average_per_file', 0):.1f} "
                f"decision points per file."
            ),
            "evidence": [],
        },
        "claim_consistency": {
            "score": dimension_scores["claim_consistency"],
            "weight": f"{DIMENSION_WEIGHTS['claim_consistency']*100:.0f}%",
            "explanation": claim_result.get("explanation", ""),
            "evidence": claim_result.get("evidence", []),
        },
    }

    # Build overall summary
    summary = _build_summary(
        final_score, score_label, dimension_scores, triggered_flags,
        backend_result.get("project_type", "unknown"),
    )

    # Build code metrics for charting
    code_metrics = {
        "dimension_scores": dimension_scores,
        "weights": {k: v * 100 for k, v in DIMENSION_WEIGHTS.items()},
        "total_files": depth_result.get("module_analysis", {}).get("real_module_count", 0),
        "layers_detected": depth_result.get("layers_detected", []),
        "template_match_score": originality_result.get("copy_probability", 0),
        "boilerplate_ratio": originality_result.get("boilerplate_ratio", 0),
        "error_handling_coverage": depth_result.get("error_handling", {}).get("coverage", 0),
        "validation_coverage": depth_result.get("validation", {}).get("coverage", 0),
        "auth_present": depth_result.get("auth_present", False),
        "testing_present": depth_result.get("testing_present", False),
        "project_type": backend_result.get("project_type", "unknown"),
        "api_route_count": backend_result.get("api_evidence", {}).get("route_count", 0),
        "db_operation_types": backend_result.get("db_evidence", {}).get("operation_types", []),
    }

    return {
        "authenticity_score": final_score,
        "score_label": score_label,
        "score_severity": score_severity,
        "dimension_scores": dimension_scores,
        "dimension_explanations": dimension_explanations,
        "flags": [f["id"] for f in triggered_flags],
        "flag_details": triggered_flags,
        "code_metrics": code_metrics,
        "summary": summary,
    }


def _build_summary(
    score: float,
    label: str,
    dimensions: Dict[str, float],
    flags: List[Dict],
    project_type: str,
) -> str:
    """Build a human-readable summary of the analysis."""
    parts = []

    parts.append(
        f"Project Authenticity Score: {score:.0f}/100 ({label})."
    )

    if project_type == "ui-only":
        parts.append(
            "The project appears to be a frontend-only application with "
            "no real backend implementation."
        )
    elif project_type == "mock-backend":
        parts.append(
            "The project has some backend structure but relies on "
            "mock data or hardcoded responses."
        )
    elif project_type == "full-stack":
        parts.append(
            "The project has both frontend and backend components with "
            "real API and database implementations."
        )

    # Highlight strongest and weakest dimensions
    sorted_dims = sorted(dimensions.items(), key=lambda x: x[1])
    weakest = sorted_dims[0]
    strongest = sorted_dims[-1]

    parts.append(
        f"Strongest dimension: {_format_dim_name(strongest[0])} "
        f"({strongest[1]:.0f}/100). "
        f"Weakest dimension: {_format_dim_name(weakest[0])} "
        f"({weakest[1]:.0f}/100)."
    )

    if flags:
        flag_names = [f["label"] for f in flags]
        parts.append(f"Flags raised: {', '.join(flag_names)}.")

    return " ".join(parts)


def _format_dim_name(dim: str) -> str:
    """Format dimension name for display."""
    return dim.replace("_", " ").title()
