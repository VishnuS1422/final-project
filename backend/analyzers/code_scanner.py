"""
Code Scanner - Detects languages, frameworks, file stats, and architecture.

Scans the extracted project directory to gather structural metadata
used by downstream analysis engines.
"""

import os
import re
from typing import Dict, List, Tuple
from collections import Counter

# ─── Language Detection by Extension ────────────────────────

LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript (React)",
    ".ts": "TypeScript",
    ".tsx": "TypeScript (React)",
    ".java": "Java",
    ".cpp": "C++",
    ".c": "C",
    ".cs": "C#",
    ".go": "Go",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".rs": "Rust",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sql": "SQL",
    ".r": "R",
    ".dart": "Dart",
    ".vue": "Vue",
}

# ─── Framework Detection Patterns ───────────────────────────

FRAMEWORK_INDICATORS = {
    "React": {
        "files": ["package.json"],
        "content_patterns": [r'"react"', r"import React", r"from 'react'", r'from "react"'],
        "dirs": ["src/components"],
    },
    "Next.js": {
        "files": ["next.config.js", "next.config.mjs", "next.config.ts"],
        "content_patterns": [r'"next"', r"from 'next"],
        "dirs": ["pages", "app"],
    },
    "Angular": {
        "files": ["angular.json", "angular.cli.json"],
        "content_patterns": [r"@angular/core"],
        "dirs": ["src/app"],
    },
    "Vue.js": {
        "files": ["vue.config.js"],
        "content_patterns": [r'"vue"', r"from 'vue'"],
        "dirs": [],
    },
    "Django": {
        "files": ["manage.py", "settings.py"],
        "content_patterns": [r"django", r"INSTALLED_APPS"],
        "dirs": [],
    },
    "Flask": {
        "files": [],
        "content_patterns": [r"from flask", r"import flask", r"Flask\(__name__\)"],
        "dirs": [],
    },
    "FastAPI": {
        "files": [],
        "content_patterns": [r"from fastapi", r"import fastapi", r"FastAPI\(\)"],
        "dirs": [],
    },
    "Express.js": {
        "files": [],
        "content_patterns": [r"require\(['\"]express['\"]\)", r"from 'express'", r"express\(\)"],
        "dirs": [],
    },
    "Spring Boot": {
        "files": ["pom.xml", "build.gradle"],
        "content_patterns": [r"spring-boot", r"@SpringBootApplication"],
        "dirs": [],
    },
    "Laravel": {
        "files": ["artisan"],
        "content_patterns": [r"laravel", r"Illuminate"],
        "dirs": ["app/Http/Controllers"],
    },
    "ASP.NET": {
        "files": [],
        "content_patterns": [r"Microsoft\.AspNetCore", r"using Microsoft"],
        "dirs": [],
    },
    "Flutter": {
        "files": ["pubspec.yaml"],
        "content_patterns": [r"flutter:", r"import 'package:flutter"],
        "dirs": ["lib"],
    },
    "TensorFlow": {
        "files": [],
        "content_patterns": [r"import tensorflow", r"from tensorflow", r"import tf"],
        "dirs": [],
    },
    "PyTorch": {
        "files": [],
        "content_patterns": [r"import torch", r"from torch"],
        "dirs": [],
    },
    "Scikit-learn": {
        "files": [],
        "content_patterns": [r"from sklearn", r"import sklearn"],
        "dirs": [],
    },
}

# Directories and files to skip during scanning
SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", ".venv", "venv", "env",
    ".idea", ".vscode", "dist", "build", ".next", ".nuxt",
    "vendor", "bower_components", ".tox", "eggs", "*.egg-info",
}

SKIP_FILES = {".DS_Store", "Thumbs.db", ".gitignore", ".env"}


def scan_project(project_dir: str) -> Dict:
    """
    Scan the project directory and return comprehensive metadata.
    
    Returns a dictionary containing:
    - languages: detected programming languages with file counts
    - frameworks: detected frameworks
    - total_files: number of source files
    - total_lines: total lines of code
    - file_tree: list of relative file paths
    - file_details: per-file details (language, lines, size)
    - directory_structure: set of directory paths
    """
    languages = Counter()
    file_tree = []
    file_details = []
    total_lines = 0
    all_content_cache = {}  # path -> content (for downstream analyzers)
    directory_structure = set()

    for root, dirs, files in os.walk(project_dir):
        # Filter out skip directories
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        rel_root = os.path.relpath(root, project_dir)
        if rel_root != ".":
            directory_structure.add(rel_root.replace("\\", "/"))

        for filename in files:
            if filename in SKIP_FILES:
                continue

            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, project_dir).replace("\\", "/")
            ext = os.path.splitext(filename)[1].lower()

            if ext in LANGUAGE_MAP:
                lang = LANGUAGE_MAP[ext]
                languages[lang] += 1
                file_tree.append(rel_path)

                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        lines = content.count("\n") + 1
                        total_lines += lines
                        all_content_cache[rel_path] = content
                        file_details.append({
                            "path": rel_path,
                            "language": lang,
                            "lines": lines,
                            "size_bytes": os.path.getsize(filepath),
                        })
                except (IOError, OSError):
                    pass

    # Detect frameworks
    detected_frameworks = _detect_frameworks(project_dir, all_content_cache, directory_structure)

    return {
        "languages": dict(languages),
        "frameworks": detected_frameworks,
        "total_files": len(file_tree),
        "total_lines": total_lines,
        "file_tree": file_tree,
        "file_details": file_details,
        "directory_structure": list(directory_structure),
        "content_cache": all_content_cache,
    }


def _detect_frameworks(
    project_dir: str, 
    content_cache: Dict[str, str], 
    directory_structure: set
) -> List[str]:
    """Detect frameworks based on files, content patterns, and directory structure."""
    detected = []

    for framework, indicators in FRAMEWORK_INDICATORS.items():
        found = False

        # Check for indicator files
        for indicator_file in indicators["files"]:
            for cached_path in content_cache:
                if cached_path.endswith(indicator_file):
                    found = True
                    break
            if not found:
                # Check file existence directly
                for root, _, files in os.walk(project_dir):
                    if indicator_file in files:
                        found = True
                        break
            if found:
                break

        # Check content patterns
        if not found:
            for pattern in indicators["content_patterns"]:
                for content in content_cache.values():
                    if re.search(pattern, content):
                        found = True
                        break
                if found:
                    break

        # Check directory structure
        if not found:
            for dir_name in indicators["dirs"]:
                normalized = dir_name.replace("\\", "/")
                if any(normalized in d for d in directory_structure):
                    found = True
                    break

        if found:
            detected.append(framework)

    return detected


def get_language_summary(languages: Dict[str, int]) -> str:
    """Generate a human-readable language summary."""
    if not languages:
        return "No source code files detected."
    
    sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)
    parts = [f"{lang} ({count} files)" for lang, count in sorted_langs[:5]]
    return ", ".join(parts)
