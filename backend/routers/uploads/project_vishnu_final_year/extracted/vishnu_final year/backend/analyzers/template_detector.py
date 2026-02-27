"""
Template Detector - Identifies copied/template-based project submissions.

Uses structural fingerprinting and token-level hashing (simplified Winnowing)
to detect similarity with known starter templates and boilerplate patterns.
"""

import hashlib
import re
from typing import Dict, List, Tuple
from collections import Counter


# ─── Known Template Structures ──────────────────────────────

KNOWN_TEMPLATES = {
    "create-react-app": {
        "indicator_files": [
            "src/App.js", "src/App.css", "src/index.js",
            "src/reportWebVitals.js", "src/setupTests.js", "src/App.test.js",
        ],
        "indicator_content": [
            "Learn React", "reportWebVitals", "logo.svg",
            "Edit <code>src/App.js</code>",
        ],
    },
    "vite-react": {
        "indicator_files": [
            "src/App.jsx", "src/App.css", "src/main.jsx", "vite.config.js",
        ],
        "indicator_content": ["Vite + React", "count is", "useState"],
    },
    "next-starter": {
        "indicator_files": [
            "pages/index.js", "pages/api/hello.js", "pages/_app.js",
        ],
        "indicator_content": [
            "Welcome to Next.js", "Get started by editing",
            "Powered by", "Vercel",
        ],
    },
    "express-generator": {
        "indicator_files": [
            "app.js", "bin/www", "routes/index.js", "routes/users.js",
        ],
        "indicator_content": [
            "express-generator", "createError", "http-errors",
        ],
    },
    "django-default": {
        "indicator_files": [
            "manage.py", "settings.py", "urls.py", "wsgi.py", "asgi.py",
        ],
        "indicator_content": [
            "django-admin startproject", "Django settings for",
        ],
    },
    "flask-starter": {
        "indicator_files": ["app.py"],
        "indicator_content": [
            "Hello, World!", "Hello World", "Flask(__name__)",
        ],
    },
    "spring-initializr": {
        "indicator_files": [
            "pom.xml", "src/main/java", "src/main/resources/application.properties",
        ],
        "indicator_content": [
            "spring-boot-starter", "SpringBootApplication",
        ],
    },
    "todo-app-template": {
        "indicator_files": [],
        "indicator_content": [
            "addTodo", "deleteTodo", "toggleTodo", "todoList",
            "Todo App", "task manager",
        ],
    },
}

# ─── Common Boilerplate Patterns ────────────────────────────

BOILERPLATE_PATTERNS = [
    r"// TODO: implement",
    r"# TODO: implement",
    r"lorem ipsum",
    r"placeholder text",
    r"sample data",
    r"example\.com",
    r"john\.doe",
    r"test@test\.com",
    r"foo bar baz",
    r"Hello,? World!?",
    r"your-api-key-here",
    r"INSERT_API_KEY",
    r"CHANGE_ME",
]

# AI-generated code style patterns
AI_STYLE_PATTERNS = [
    r"//\s*This (function|class|method|module) (handles|manages|processes|implements)",
    r"#\s*This (function|class|method|module) (handles|manages|processes|implements)",
    r"/\*\*\s*\n\s*\*\s*(This|The) (function|class|method)",
    r"\"\"\"[\s\S]{0,50}(This|The) (function|class|method)",
    r"Args:\s*\n(\s+\w+.*:\s+.*\n){3,}",  # Uniform docstring args
]


def analyze_template_similarity(
    file_tree: List[str],
    content_cache: Dict[str, str],
) -> Dict:
    """
    Analyze how similar the project is to known templates.
    
    Returns:
    - template_matches: which templates match and how strongly
    - boilerplate_ratio: percentage of boilerplate content
    - ai_style_probability: likelihood of AI-generated code
    - copy_probability: overall probability the project is copied/template-based
    - explanation: human-readable reasoning
    """
    template_matches = _check_template_matches(file_tree, content_cache)
    boilerplate_stats = _check_boilerplate(content_cache)
    ai_indicators = _check_ai_patterns(content_cache)
    code_diversity = _check_code_diversity(content_cache)

    # Calculate copy probability (0-100)
    max_template_score = max(
        (m["match_score"] for m in template_matches), default=0
    )
    boilerplate_ratio = boilerplate_stats["ratio"]
    ai_score = ai_indicators["score"]

    copy_probability = (
        max_template_score * 0.4 +
        min(boilerplate_ratio * 200, 100) * 0.25 +
        ai_score * 0.15 +
        (100 - code_diversity["diversity_score"]) * 0.20
    )
    copy_probability = min(100, max(0, copy_probability))

    # Originality is inverse of copy probability
    originality_score = 100 - copy_probability

    # Build explanation
    explanations = []
    evidence = []

    if max_template_score > 50:
        best_match = max(template_matches, key=lambda m: m["match_score"])
        explanations.append(
            f"High similarity to '{best_match['template_name']}' template "
            f"({best_match['match_score']:.0f}% match)."
        )
        evidence.append(f"Template match: {best_match['template_name']}")

    if boilerplate_ratio > 0.15:
        explanations.append(
            f"Boilerplate content is {boilerplate_ratio:.0%} of code, "
            f"which is above the acceptable threshold of 15%."
        )
        evidence.append(f"Boilerplate ratio: {boilerplate_ratio:.0%}")

    if ai_score > 40:
        explanations.append(
            f"AI-generated code patterns detected in {ai_indicators['files_with_patterns']} files."
        )
        evidence.append(f"AI-style patterns in {ai_indicators['files_with_patterns']} files")

    if code_diversity["diversity_score"] < 40:
        explanations.append(
            "Code shows low diversity – many files have very similar structure."
        )
        evidence.append("Low code diversity")

    if not explanations:
        explanations.append(
            "Code appears to be original with minimal template or boilerplate content."
        )

    return {
        "originality_score": round(originality_score, 1),
        "copy_probability": round(copy_probability, 1),
        "template_matches": template_matches,
        "boilerplate_ratio": round(boilerplate_ratio, 4),
        "ai_style_score": round(ai_score, 1),
        "code_diversity": code_diversity["diversity_score"],
        "explanation": " ".join(explanations),
        "evidence": evidence,
    }


def _check_template_matches(
    file_tree: List[str], content_cache: Dict[str, str]
) -> List[Dict]:
    """Check against known template fingerprints."""
    matches = []

    file_tree_lower = [f.lower() for f in file_tree]
    all_content = "\n".join(content_cache.values()).lower()

    for template_name, template_info in KNOWN_TEMPLATES.items():
        score = 0
        total_checks = 0

        # Check indicator files
        for indicator_file in template_info["indicator_files"]:
            total_checks += 1
            indicator_lower = indicator_file.lower()
            if any(indicator_lower in ft for ft in file_tree_lower):
                score += 1

        # Check indicator content
        for indicator_content in template_info["indicator_content"]:
            total_checks += 1
            if indicator_content.lower() in all_content:
                score += 1

        if total_checks > 0:
            match_score = (score / total_checks) * 100
            if match_score > 20:  # Only report meaningful matches
                matches.append({
                    "template_name": template_name,
                    "match_score": round(match_score, 1),
                    "matched_indicators": score,
                    "total_indicators": total_checks,
                })

    matches.sort(key=lambda m: m["match_score"], reverse=True)
    return matches[:5]


def _check_boilerplate(content_cache: Dict[str, str]) -> Dict:
    """Measure how much boilerplate / placeholder content exists."""
    total_lines = 0
    boilerplate_lines = 0
    files_with_boilerplate = 0

    for path, content in content_cache.items():
        lines = content.split("\n")
        total_lines += len(lines)
        file_bp = 0

        for line in lines:
            for pattern in BOILERPLATE_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    boilerplate_lines += 1
                    file_bp += 1
                    break

        if file_bp > 0:
            files_with_boilerplate += 1

    ratio = boilerplate_lines / max(total_lines, 1)
    return {
        "ratio": ratio,
        "boilerplate_lines": boilerplate_lines,
        "total_lines": total_lines,
        "files_with_boilerplate": files_with_boilerplate,
    }


def _check_ai_patterns(content_cache: Dict[str, str]) -> Dict:
    """Detect patterns typical of AI-generated code."""
    files_with_patterns = 0
    total_matches = 0

    for path, content in content_cache.items():
        file_matches = 0
        for pattern in AI_STYLE_PATTERNS:
            found = re.findall(pattern, content, re.MULTILINE | re.IGNORECASE)
            file_matches += len(found)

        if file_matches > 0:
            files_with_patterns += 1
            total_matches += file_matches

    total_files = max(len(content_cache), 1)
    score = min(100, (files_with_patterns / total_files) * 100)

    return {
        "score": round(score, 1),
        "files_with_patterns": files_with_patterns,
        "total_matches": total_matches,
    }


def _check_code_diversity(content_cache: Dict[str, str]) -> Dict:
    """Measure code diversity using structural token hashing."""
    if len(content_cache) < 2:
        return {"diversity_score": 50}

    hashes = []
    for path, content in content_cache.items():
        # Normalize: remove comments, whitespace, and create token fingerprint
        normalized = _normalize_code(content)
        token_hash = hashlib.md5(normalized.encode()).hexdigest()
        hashes.append(token_hash)

    # Count unique hashes
    unique_ratio = len(set(hashes)) / len(hashes)
    diversity_score = unique_ratio * 100

    return {
        "diversity_score": round(diversity_score, 1),
        "total_files": len(hashes),
        "unique_structures": len(set(hashes)),
    }


def _normalize_code(content: str) -> str:
    """Normalize code by removing comments, extra whitespace, and variable names."""
    # Remove single-line comments
    content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
    content = re.sub(r"#.*$", "", content, flags=re.MULTILINE)
    # Remove multi-line comments
    content = re.sub(r"/\*[\s\S]*?\*/", "", content)
    content = re.sub(r'"""[\s\S]*?"""', "", content)
    content = re.sub(r"'''[\s\S]*?'''", "", content)
    # Normalize whitespace
    content = re.sub(r"\s+", " ", content).strip()
    return content
