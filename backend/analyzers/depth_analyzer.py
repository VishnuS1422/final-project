"""
Project Depth Analyzer - Measures architectural depth and code complexity.

Goes beyond simple line-counting to evaluate:
- Layered architecture (Controller → Service → Repository)
- Error handling maturity
- Input validation
- Authentication/authorization patterns
- Cyclomatic complexity estimates
"""

import re
from typing import Dict, List
from collections import Counter


# ─── Architecture Layer Detection ───────────────────────────

LAYER_PATTERNS = {
    "Controller/Router Layer": [
        r"class\s+\w*Controller",
        r"class\s+\w*View(Set)?",
        r"@(app|router)\.(get|post|put|delete)",
        r"router\.(get|post|put|delete)",
        r"@RequestMapping",
        r"@(Get|Post|Put|Delete)Mapping",
    ],
    "Service/Business Layer": [
        r"class\s+\w*Service",
        r"class\s+\w*Manager",
        r"class\s+\w*Handler",
        r"class\s+\w*UseCase",
        r"class\s+\w*Interactor",
        r"def\s+(process|handle|execute|compute|calculate)\w*\s*\(",
    ],
    "Repository/Data Layer": [
        r"class\s+\w*Repository",
        r"class\s+\w*DAO",
        r"class\s+\w*Store",
        r"class\s+\w*Model",
        r"session\.(query|add|commit)",
        r"\.(findOne|findAll|create|save)\s*\(",
    ],
    "Middleware Layer": [
        r"class\s+\w*Middleware",
        r"def\s+\w*_middleware\s*\(",
        r"app\.use\s*\(",
        r"@middleware",
    ],
    "Utility/Helper Layer": [
        r"class\s+\w*(Utils?|Helper|Util)",
        r"def\s+(format|validate|convert|parse|sanitize)\w*\s*\(",
        r"function\s+(format|validate|convert|parse|sanitize)\w*\s*\(",
    ],
}

# ─── Quality Patterns ──────────────────────────────────────

ERROR_HANDLING_PATTERNS = [
    r"try\s*:",
    r"try\s*\{",
    r"except\s+\w+(\s+as\s+\w+)?:",
    r"catch\s*\(\w+",
    r"finally\s*[:{]",
    r"raise\s+\w+Error",
    r"raise\s+\w+Exception",
    r"throw\s+new\s+\w*(Error|Exception)",
    r"logging\.(error|warning|exception|critical)",
    r"logger\.(error|warn|fatal)",
    r"console\.error\(",
]

VALIDATION_PATTERNS = [
    r"if\s+not\s+\w+:",
    r"if\s+!\w+",
    r"assert\s+",
    r"validate\w*\s*\(",
    r"Schema\s*\(",
    r"validators?\.\w+",
    r"@validator",
    r"@field_validator",
    r"Joi\.\w+",
    r"yup\.\w+",
    r"zod\.\w+",
    r"isNaN\s*\(",
    r"typeof\s+\w+\s*[!=]==?\s*['\"]",
    r"isinstance\s*\(",
    r"\.strip\(\)|\\.trim\(\)",
]

AUTH_PATTERNS = [
    r"(login|authenticate|authorize|signin|signup)",
    r"jwt\.",
    r"JWT",
    r"bcrypt",
    r"password_hash",
    r"hashlib",
    r"token",
    r"Bearer",
    r"session\[.user.\]",
    r"req\.user",
    r"current_user",
    r"@login_required",
    r"@authenticated",
    r"IsAuthenticated",
    r"passport\.",
    r"OAuth",
]

CONFIG_PATTERNS = [
    r"\.env",
    r"config\.",
    r"settings\.",
    r"os\.environ",
    r"process\.env",
    r"dotenv",
]

TESTING_PATTERNS = [
    r"def\s+test_\w+",
    r"(describe|it|test)\s*\(",
    r"assert\s+",
    r"expect\s*\(",
    r"@pytest",
    r"unittest",
    r"jest",
    r"mocha",
]


def analyze_project_depth(
    file_tree: List[str],
    content_cache: Dict[str, str],
    total_files: int,
    total_lines: int,
) -> Dict:
    """
    Analyze architectural depth and code quality.
    
    Returns:
    - architecture_depth_score: 0-100
    - layers_detected: which architectural layers exist
    - error_handling_maturity: score for error handling
    - validation_coverage: score for input validation
    - auth_implementation: whether auth is present
    - complexity_metrics: cyclomatic complexity estimates
    - explanation: human-readable reasoning
    """
    layers = _detect_layers(content_cache)
    error_handling = _evaluate_error_handling(content_cache)
    validation = _evaluate_validation(content_cache)
    auth = _detect_auth(content_cache)
    config = _detect_config_management(content_cache)
    testing = _detect_testing(content_cache, file_tree)
    complexity = _estimate_complexity(content_cache)
    module_analysis = _analyze_modules(file_tree, content_cache)

    # Calculate architecture depth score
    layer_score = min(100, len(layers["detected"]) * 25)
    error_score = error_handling["score"]
    validation_score = validation["score"]
    auth_score = 15 if auth["present"] else 0
    config_score = 10 if config["present"] else 0
    testing_score = 10 if testing["present"] else 0

    depth_score = (
        layer_score * 0.30 +
        error_score * 0.20 +
        validation_score * 0.15 +
        complexity["normalized_score"] * 0.15 +
        auth_score * 0.05 +
        config_score * 0.05 +
        testing_score * 0.05 +
        module_analysis["modularity_score"] * 0.05
    )
    depth_score = min(100, max(0, depth_score))

    # Calculate code complexity score
    complexity_score = complexity["normalized_score"]

    # Build explanations
    explanations = []
    evidence = []

    if len(layers["detected"]) >= 3:
        explanations.append(
            f"Project has a well-layered architecture with {len(layers['detected'])} "
            f"distinct layers: {', '.join(layers['detected'])}."
        )
    elif len(layers["detected"]) >= 2:
        explanations.append(
            f"Project has some architectural layering ({', '.join(layers['detected'])}) "
            f"but could be more structured."
        )
    else:
        explanations.append(
            "Project lacks clear architectural layering; most logic "
            "appears to be in a flat structure."
        )
        evidence.append("No clear architectural layers")

    if error_handling["count"] < 3:
        explanations.append("Minimal error handling detected.")
        evidence.append("Low error handling coverage")

    if not auth["present"]:
        evidence.append("No authentication implementation found")

    if testing["present"]:
        evidence.append(f"Tests found: {testing['test_count']} test patterns")

    evidence.append(f"Modules: {module_analysis['real_module_count']}")
    evidence.append(f"Complexity estimate: {complexity['average_per_file']:.1f}/file")

    return {
        "architecture_depth_score": round(depth_score, 1),
        "code_complexity_score": round(complexity_score, 1),
        "layers_detected": layers["detected"],
        "layer_details": layers["details"],
        "error_handling": error_handling,
        "validation": validation,
        "auth_present": auth["present"],
        "auth_details": auth,
        "config_management": config["present"],
        "testing_present": testing["present"],
        "testing_details": testing,
        "complexity_metrics": complexity,
        "module_analysis": module_analysis,
        "explanation": " ".join(explanations),
        "evidence": evidence,
    }


def _detect_layers(content_cache: Dict[str, str]) -> Dict:
    """Detect which architectural layers are present."""
    detected = []
    details = {}

    for layer_name, patterns in LAYER_PATTERNS.items():
        layer_files = []
        total_matches = 0

        for path, content in content_cache.items():
            file_matches = 0
            for pattern in patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                file_matches += len(matches)

            if file_matches > 0:
                layer_files.append(path)
                total_matches += file_matches

        if total_matches > 0:
            detected.append(layer_name)
            details[layer_name] = {
                "files": layer_files[:5],
                "match_count": total_matches,
            }

    return {"detected": detected, "details": details}


def _evaluate_error_handling(content_cache: Dict[str, str]) -> Dict:
    """Evaluate error handling maturity."""
    count = 0
    files_with_handling = 0

    for path, content in content_cache.items():
        file_count = 0
        for pattern in ERROR_HANDLING_PATTERNS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            file_count += len(matches)

        if file_count > 0:
            files_with_handling += 1
            count += file_count

    total_files = max(len(content_cache), 1)
    coverage = files_with_handling / total_files
    score = min(100, coverage * 150)  # 66% coverage = 100 score

    return {
        "count": count,
        "files_with_handling": files_with_handling,
        "coverage": round(coverage, 2),
        "score": round(score, 1),
    }


def _evaluate_validation(content_cache: Dict[str, str]) -> Dict:
    """Evaluate input validation coverage."""
    count = 0
    files_with_validation = 0

    for path, content in content_cache.items():
        file_count = 0
        for pattern in VALIDATION_PATTERNS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            file_count += len(matches)

        if file_count > 0:
            files_with_validation += 1
            count += file_count

    total_files = max(len(content_cache), 1)
    coverage = files_with_validation / total_files
    score = min(100, coverage * 200)

    return {
        "count": count,
        "files_with_validation": files_with_validation,
        "coverage": round(coverage, 2),
        "score": round(score, 1),
    }


def _detect_auth(content_cache: Dict[str, str]) -> Dict:
    """Detect authentication/authorization implementation."""
    count = 0
    files_with_auth = []

    for path, content in content_cache.items():
        file_count = 0
        for pattern in AUTH_PATTERNS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            file_count += len(matches)

        if file_count > 1:
            files_with_auth.append(path)
            count += file_count

    return {
        "present": len(files_with_auth) > 0,
        "count": count,
        "files": files_with_auth[:5],
    }


def _detect_config_management(content_cache: Dict[str, str]) -> Dict:
    """Detect proper configuration management."""
    count = 0
    for path, content in content_cache.items():
        for pattern in CONFIG_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                count += 1

    return {"present": count > 1, "count": count}


def _detect_testing(
    content_cache: Dict[str, str], file_tree: List[str]
) -> Dict:
    """Detect test files and patterns."""
    test_files = [
        f for f in file_tree
        if "test" in f.lower() or "spec" in f.lower()
    ]
    test_count = 0

    for path, content in content_cache.items():
        for pattern in TESTING_PATTERNS:
            matches = re.findall(pattern, content)
            test_count += len(matches)

    return {
        "present": len(test_files) > 0 or test_count > 0,
        "test_files": test_files[:10],
        "test_count": test_count,
    }


def _estimate_complexity(content_cache: Dict[str, str]) -> Dict:
    """
    Estimate cyclomatic complexity using branch/decision point counting.
    This is a simplified heuristic, not full AST-based McCabe complexity.
    """
    decision_patterns = [
        r"\bif\b", r"\belse\b", r"\belif\b", r"\bfor\b", r"\bwhile\b",
        r"\bswitch\b", r"\bcase\b", r"\bcatch\b", r"\btry\b",
        r"\b\?\s*.*\s*:", r"&&", r"\|\|", r"\band\b", r"\bor\b",
    ]

    total_decisions = 0
    file_complexities = []

    for path, content in content_cache.items():
        file_decisions = 0
        for pattern in decision_patterns:
            matches = re.findall(pattern, content)
            file_decisions += len(matches)

        file_complexities.append({
            "path": path,
            "decisions": file_decisions,
        })
        total_decisions += file_decisions

    total_files = max(len(content_cache), 1)
    avg_per_file = total_decisions / total_files

    # Normalize: 0 decisions=0, 15+ avg decisions per file = 100
    normalized = min(100, (avg_per_file / 15) * 100)

    # Sort to find most complex files
    file_complexities.sort(key=lambda x: x["decisions"], reverse=True)

    return {
        "total_decisions": total_decisions,
        "average_per_file": round(avg_per_file, 2),
        "normalized_score": round(normalized, 1),
        "most_complex_files": file_complexities[:5],
    }


def _analyze_modules(
    file_tree: List[str], content_cache: Dict[str, str]
) -> Dict:
    """Analyze module structure and real module count."""
    # Count directories as modules
    directories = set()
    for f in file_tree:
        parts = f.replace("\\", "/").split("/")
        if len(parts) > 1:
            directories.add(parts[0])

    # Count classes and function definitions as logical modules
    class_count = 0
    function_count = 0

    for path, content in content_cache.items():
        class_count += len(re.findall(r"class\s+\w+", content))
        function_count += len(re.findall(
            r"(def|function|const\s+\w+\s*=\s*(\(|async))\s", content
        ))

    real_module_count = len(directories) + class_count
    modularity_score = min(100, (real_module_count / max(len(file_tree), 1)) * 100)

    return {
        "real_module_count": real_module_count,
        "directory_modules": len(directories),
        "class_count": class_count,
        "function_count": function_count,
        "modularity_score": round(modularity_score, 1),
    }
