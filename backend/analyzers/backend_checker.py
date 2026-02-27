"""
Backend Reality Checker - Detects UI-only, mock, or shallow backend projects.

Analyzes the project to determine if it has REAL backend logic
(APIs, database operations, business logic) vs mock/fake implementations.
"""

import re
from typing import Dict, List


# ─── Backend Evidence Patterns ──────────────────────────────

API_ROUTE_PATTERNS = {
    "Python (Flask/FastAPI)": [
        r"@app\.(get|post|put|delete|patch)\s*\(",
        r"@router\.(get|post|put|delete|patch)\s*\(",
        r"@api_view\s*\(",
        r"path\(['\"][\w/]+['\"]",
    ],
    "JavaScript (Express)": [
        r"(app|router)\.(get|post|put|delete|patch)\s*\(",
        r"express\.Router\(\)",
    ],
    "Java (Spring)": [
        r"@(Get|Post|Put|Delete|Patch)Mapping",
        r"@RequestMapping",
    ],
    "PHP (Laravel)": [
        r"Route::(get|post|put|delete|patch)\s*\(",
    ],
}

DATABASE_PATTERNS = {
    "SQL queries": [
        r"(SELECT|INSERT|UPDATE|DELETE|CREATE TABLE)\s",
        r"\.execute\s*\(",
        r"\.query\s*\(",
    ],
    "ORM operations": [
        r"\.objects\.(filter|get|create|all|exclude)\s*\(",  # Django
        r"session\.(add|query|commit|delete)\s*\(",  # SQLAlchemy
        r"\.(findOne|findAll|create|update|destroy)\s*\(",  # Sequelize
        r"\.find\s*\(\{",  # MongoDB
        r"\.save\s*\(",
        r"\.aggregate\s*\(",
    ],
    "Database connection": [
        r"(connect|createConnection|createPool)\s*\(",
        r"(mongoose|sequelize|prisma|knex)",
        r"DATABASE_URL",
        r"SQLALCHEMY_DATABASE",
    ],
}

BUSINESS_LOGIC_PATTERNS = [
    r"if\s+.*and\s+.*:",  # Complex conditionals
    r"if\s+.*&&\s+.*\{",
    r"for\s+\w+\s+in\s+",  # Data processing loops
    r"\.map\s*\(\s*(function|\w+\s*=>)",
    r"\.filter\s*\(\s*(function|\w+\s*=>)",
    r"\.reduce\s*\(\s*(function|\w+\s*=>)",
    r"try\s*[:{]",  # Error handling
    r"except\s+\w+",
    r"catch\s*\(",
    r"raise\s+\w+",
    r"throw\s+new\s+",
    r"class\s+\w+(Service|Manager|Handler|Controller|Repository)",
    r"def\s+(validate|process|calculate|compute|transform|parse)",
    r"function\s+(validate|process|calculate|compute|transform|parse)",
]

# ─── Mock / Fake Backend Indicators ─────────────────────────

MOCK_INDICATORS = [
    r"mock(Data|Response|Api|Server)",
    r"fake(Data|Response|Api)",
    r"dummy(Data|Response)",
    r"hardcoded",
    r"json-server",
    r"msw",  # Mock Service Worker
    r"localStorage\.(getItem|setItem)",  # Using localStorage as "database"
    r"const\s+\w+\s*=\s*\[",  # Hardcoded arrays as data
    r"setTimeout\s*\(.*,\s*\d+\s*\)",  # Fake delays
]

STATIC_JSON_PATTERNS = [
    r"\.json$",  # JSON files used as data
    r"data\.json",
    r"db\.json",
]


def analyze_backend_reality(
    file_tree: List[str],
    content_cache: Dict[str, str],
    frameworks: List[str],
) -> Dict:
    """
    Analyze if the project has a REAL backend implementation.
    
    Returns:
    - backend_reality_score: 0-100 score
    - project_type: "full-stack", "ui-only", "mock-backend", "hardcoded-demo"
    - api_evidence: found API routes
    - db_evidence: found database operations
    - business_logic_evidence: found business logic patterns
    - mock_indicators: found mock/fake indicators
    - explanation: human-readable reasoning
    """
    api_evidence = _find_api_routes(content_cache)
    db_evidence = _find_database_operations(content_cache)
    business_logic = _find_business_logic(content_cache)
    mock_indicators = _find_mock_indicators(content_cache, file_tree)

    # Determine project type
    has_api = len(api_evidence["routes"]) > 0
    has_db = len(db_evidence["operations"]) > 0
    has_logic = business_logic["count"] > 5
    has_mock = mock_indicators["count"] > 3

    if has_api and has_db and has_logic and not has_mock:
        project_type = "full-stack"
        base_score = 85
    elif has_api and has_db and not has_mock:
        project_type = "full-stack"
        base_score = 75
    elif has_api and not has_db:
        project_type = "api-without-database"
        base_score = 55
    elif has_mock:
        project_type = "mock-backend"
        base_score = 30
    elif has_logic and not has_api:
        project_type = "logic-only"
        base_score = 45
    else:
        project_type = "ui-only"
        base_score = 15

    # Adjust score based on depth of evidence
    score_adjustments = 0
    if len(api_evidence["routes"]) >= 4:
        score_adjustments += 10
    if len(db_evidence["operations"]) >= 3:
        score_adjustments += 10
    if business_logic["count"] >= 10:
        score_adjustments += 5
    if has_mock:
        score_adjustments -= 15

    backend_score = min(100, max(0, base_score + score_adjustments))

    # Build explanation
    explanations = []
    evidence_list = []

    if project_type == "full-stack":
        explanations.append(
            f"Project has real backend implementation with "
            f"{len(api_evidence['routes'])} API routes and "
            f"{len(db_evidence['operations'])} database operations."
        )
    elif project_type == "ui-only":
        explanations.append(
            "Project appears to be UI-only with no detectable backend logic, "
            "API routes, or database operations."
        )
        evidence_list.append("No backend code detected")
    elif project_type == "mock-backend":
        explanations.append(
            "Backend appears to use mock/fake data instead of real "
            "database operations or API connections."
        )
        evidence_list.append(f"Found {mock_indicators['count']} mock/fake data indicators")
    elif project_type == "api-without-database":
        explanations.append(
            "Project has API routes but no database operations detected. "
            "Data may be hardcoded or stored in-memory."
        )

    if api_evidence["routes"]:
        evidence_list.append(f"API routes: {', '.join(api_evidence['routes'][:5])}")
    if db_evidence["operation_types"]:
        evidence_list.append(f"DB operations: {', '.join(db_evidence['operation_types'])}")

    return {
        "backend_reality_score": round(backend_score, 1),
        "project_type": project_type,
        "api_evidence": api_evidence,
        "db_evidence": db_evidence,
        "business_logic_count": business_logic["count"],
        "mock_indicator_count": mock_indicators["count"],
        "explanation": " ".join(explanations),
        "evidence": evidence_list,
    }


def _find_api_routes(content_cache: Dict[str, str]) -> Dict:
    """Find API route definitions in the codebase."""
    routes = []
    files_with_routes = []

    for path, content in content_cache.items():
        file_routes = []
        for lang, patterns in API_ROUTE_PATTERNS.items():
            for pattern in patterns:
                matches = re.findall(pattern, content)
                file_routes.extend(matches)

        if file_routes:
            files_with_routes.append(path)
            # Extract route paths
            route_paths = re.findall(
                r"""['"](/[\w/{}\-]+)['"]""", content
            )
            routes.extend(route_paths[:10])

    return {
        "routes": list(set(routes))[:20],
        "files_with_routes": files_with_routes,
        "route_count": len(set(routes)),
    }


def _find_database_operations(content_cache: Dict[str, str]) -> Dict:
    """Find database operations in the codebase."""
    operations = []
    operation_types = set()
    files_with_db = []

    for path, content in content_cache.items():
        file_ops = 0
        for category, patterns in DATABASE_PATTERNS.items():
            for pattern in patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    file_ops += len(matches)
                    operation_types.add(category)
                    operations.append({
                        "file": path,
                        "category": category,
                        "count": len(matches),
                    })

        if file_ops > 0:
            files_with_db.append(path)

    return {
        "operations": operations[:20],
        "operation_types": list(operation_types),
        "files_with_db": files_with_db,
    }


def _find_business_logic(content_cache: Dict[str, str]) -> Dict:
    """Find business logic patterns beyond simple CRUD."""
    count = 0
    files_with_logic = []

    for path, content in content_cache.items():
        file_count = 0
        for pattern in BUSINESS_LOGIC_PATTERNS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            file_count += len(matches)

        if file_count > 2:  # Threshold: at least 2 patterns per file
            files_with_logic.append(path)
            count += file_count

    return {
        "count": count,
        "files_with_logic": files_with_logic,
    }


def _find_mock_indicators(
    content_cache: Dict[str, str], file_tree: List[str]
) -> Dict:
    """Find indicators of mock/fake implementations."""
    count = 0
    indicators_found = []

    # Check code content
    for path, content in content_cache.items():
        for pattern in MOCK_INDICATORS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                count += len(matches)
                indicators_found.append(f"{pattern} in {path}")

    # Check for static JSON data files
    for path in file_tree:
        for pattern in STATIC_JSON_PATTERNS:
            if re.search(pattern, path, re.IGNORECASE):
                count += 1
                indicators_found.append(f"Static data file: {path}")

    return {
        "count": count,
        "indicators": indicators_found[:10],
    }
