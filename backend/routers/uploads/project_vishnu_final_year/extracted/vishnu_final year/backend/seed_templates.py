"""
Seed script to populate template fingerprints in the database.
Run this once to initialize the known-template database.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, init_db
from models import TemplateFingerprint


def seed_templates():
    """Insert known template fingerprints."""
    init_db()
    db = SessionLocal()

    templates = [
        {
            "name": "Create React App (Default)",
            "framework": "React",
            "file_structure_hash": "cra_default_v5",
            "key_files": [
                "src/App.js", "src/App.css", "src/index.js",
                "src/reportWebVitals.js", "public/index.html",
            ],
            "characteristic_patterns": [
                "Learn React", "logo.svg", "reportWebVitals",
            ],
        },
        {
            "name": "Vite React Starter",
            "framework": "React",
            "file_structure_hash": "vite_react_v4",
            "key_files": [
                "src/App.jsx", "src/main.jsx", "vite.config.js", "index.html",
            ],
            "characteristic_patterns": [
                "Vite + React", "useState", "count is",
            ],
        },
        {
            "name": "Next.js Default Starter",
            "framework": "Next.js",
            "file_structure_hash": "nextjs_default_v13",
            "key_files": [
                "pages/index.js", "pages/_app.js", "pages/api/hello.js",
            ],
            "characteristic_patterns": [
                "Welcome to Next.js", "Vercel", "Get started by editing",
            ],
        },
        {
            "name": "Express Generator",
            "framework": "Express.js",
            "file_structure_hash": "express_gen_v4",
            "key_files": [
                "app.js", "bin/www", "routes/index.js", "routes/users.js",
            ],
            "characteristic_patterns": [
                "express-generator", "createError", "http-errors",
            ],
        },
        {
            "name": "Django Default Project",
            "framework": "Django",
            "file_structure_hash": "django_default_v4",
            "key_files": [
                "manage.py", "settings.py", "urls.py", "wsgi.py",
            ],
            "characteristic_patterns": [
                "django-admin startproject", "INSTALLED_APPS",
            ],
        },
        {
            "name": "Flask Minimal",
            "framework": "Flask",
            "file_structure_hash": "flask_minimal_v2",
            "key_files": ["app.py"],
            "characteristic_patterns": [
                "Hello, World", "Flask(__name__)",
            ],
        },
        {
            "name": "Spring Boot Initializr",
            "framework": "Spring Boot",
            "file_structure_hash": "spring_initializr_v3",
            "key_files": [
                "pom.xml", "src/main/java", "application.properties",
            ],
            "characteristic_patterns": [
                "spring-boot-starter", "@SpringBootApplication",
            ],
        },
        {
            "name": "Generic Todo App",
            "framework": "Various",
            "file_structure_hash": "todo_generic_v1",
            "key_files": [],
            "characteristic_patterns": [
                "addTodo", "deleteTodo", "toggleTodo", "todoList",
            ],
        },
    ]

    count = 0
    for t in templates:
        existing = db.query(TemplateFingerprint).filter(
            TemplateFingerprint.name == t["name"]
        ).first()
        if not existing:
            db.add(TemplateFingerprint(**t))
            count += 1

    db.commit()
    db.close()
    print(f"✅ Seeded {count} template fingerprints.")


if __name__ == "__main__":
    seed_templates()
