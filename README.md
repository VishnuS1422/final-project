# AI-Based Project Authenticity & Engineering Depth Evaluation System

A full-stack web application that analyzes student project source code to detect fake, copied, template-based, UI-only, shallow, or overclaimed project submissions and produces an **explainable Project Authenticity Score (0–100)**.

---

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [How to Run](#how-to-run)
3. [API Documentation](#api-documentation)
4. [Scoring Logic](#scoring-logic)
5. [Folder Structure](#folder-structure)
6. [Sample Demo](#sample-demo)
7. [Viva-Ready Explanation](#viva-ready-explanation)
8. [Future Scope](#future-scope)

---

## 🏗️ Architecture Overview

```
┌──────────────┐        REST API         ┌──────────────────────┐
│   Frontend   │ ◄──────────────────────► │      Backend         │
│  React+Vite  │    (JSON over HTTP)     │     FastAPI          │
│              │                          │                      │
│  Dashboard   │                          │  ┌────────────────┐  │
│  Upload Form │                          │  │ Code Scanner   │  │
│  Score Gauge │                          │  │ Template Det.  │  │
│  Charts      │                          │  │ Backend Check  │  │
│  Claim Table │                          │  │ Depth Analyzer │  │
└──────────────┘                          │  │ Claim Checker  │  │
                                          │  │ Scoring Engine │  │
                                          │  └────────────────┘  │
                                          │         ▼            │
                                          │  ┌────────────┐      │
                                          │  │  SQLite DB  │      │
                                          │  └────────────┘      │
                                          └──────────────────────┘
```

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Vite, Recharts, React Router |
| Backend | Python 3.10+, FastAPI, SQLAlchemy |
| Database | SQLite (`projects.db`) |
| Analysis | AST-based patterns, token hashing, rule engines |

---

## 🚀 How to Run

### Prerequisites

- Python 3.10 or higher
- Node.js 16+ and npm
- Git (optional)

### Step 1: Start the Backend

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Seed template fingerprints
python seed_templates.py

# Start the server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: **http://localhost:8000**  
Swagger API docs at: **http://localhost:8000/docs**

### Step 2: Start the Frontend

```bash
cd frontend

# Install dependencies (if not already done)
npm install

# Start development server
npm run dev
```

Frontend will be available at: **http://localhost:5173**

---

## 📡 API Documentation

### `POST /api/projects/upload`

Upload a project ZIP file for analysis.

**Request**: `multipart/form-data`
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | File (.zip) | Yes | Project source code ZIP |
| `name` | String | Yes | Project name |
| `claims_text` | String | No | Feature claims from report |

**Response**: `200 OK` → `ProjectWithAnalysis`

---

### `GET /api/projects/`

List all submitted projects.

**Response**: `200 OK` → `ProjectResponse[]`

---

### `GET /api/projects/{project_id}`

Get project details with analysis result.

**Response**: `200 OK` → `ProjectWithAnalysis`

---

### `DELETE /api/projects/{project_id}`

Delete a project and its analysis.

**Response**: `200 OK`

---

### `POST /api/projects/{project_id}/reanalyze`

Re-run analysis with updated claims.

**Request**: `multipart/form-data` with optional `claims_text`

---

## 📊 Scoring Logic

### Five Dimensions (Weighted)

| Dimension | Weight | What It Measures |
|-----------|--------|------------------|
| **Code Originality** | 25% | Template similarity, boilerplate ratio, AI-generation patterns, code diversity |
| **Backend Reality** | 25% | Real API routes, database operations, business logic vs mock/fake data |
| **Architecture Depth** | 20% | Layered architecture (Controller→Service→Repository), error handling, validation |
| **Code Complexity** | 15% | Cyclomatic complexity estimate (decision points per file), module count |
| **Claim Consistency** | 15% | Feature claims vs actual code evidence (keyword + pattern matching) |

### Score Ranges

| Range | Label | Meaning |
|-------|-------|---------|
| 0–30 | **Likely Fake / Copied** | High template similarity, no real backend, minimal logic |
| 31–60 | **Partially Genuine, Shallow** | Some original code, but lacks depth or has mock backend |
| 61–80 | **Mostly Genuine** | Real engineering effort with some gaps |
| 81–100 | **Genuine, Strong Engineering** | Clear architecture, real backend, good complexity |

### Flags

| Flag | Trigger Condition |
|------|-------------------|
| COPIED | Originality score < 40 |
| UI_ONLY | Backend reality score < 25 |
| MOCK_BACKEND | Backend reality 25–50 |
| SHALLOW | Architecture depth < 35 |
| OVERCLAIMED | Claim consistency < 40 |
| LOW_COMPLEXITY | Code complexity < 20 |
| AI_GENERATED | AI-style pattern score > 60 |

### How Each Score Is Calculated

**Code Originality (0–100)**
- Checks against 8 known template fingerprints (CRA, Vite, Next.js, Express, Django, Flask, Spring Boot, Todo)
- Measures boilerplate ratio (TODO comments, placeholder text, example data)
- Detects AI-generated code patterns (uniform docstrings, standard structure)
- Measures code diversity using file-structure hashing

**Backend Reality (0–100)**
- Searches for API route definitions (Flask/FastAPI decorators, Express routes, Spring annotations)
- Detects database operations (SQL queries, ORM calls, connection setup)
- Counts business logic patterns (complex conditionals, data processing, service classes)
- Penalizes for mock indicators (mockData, fakeApi, localStorage as DB, setTimeout delays)

**Architecture Depth (0–100)**
- Detects 5 architectural layers: Controller, Service, Repository, Middleware, Utility
- Evaluates error handling maturity (try/catch coverage)
- Measures input validation coverage (schema validation, type checking)
- Checks for auth implementation (JWT, bcrypt, login decorators)
- Detects config management and testing presence

**Code Complexity (0–100)**
- Counts decision points: if, else, elif, for, while, switch, case, try, catch, &&, ||
- Calculates average decisions per file
- Normalizes: 15+ average decisions/file = 100 score

**Claim Consistency (0–100)**
- Parses claims from free text (bullet points, numbered lists, keywords)
- Maps claims to 17 feature categories (ML, database, auth, real-time, payment, etc.)
- Each category has keywords, patterns, and strong patterns for evidence detection
- Verified% = score. >50% overclaiming gets additional penalty

---

## 📁 Folder Structure

```
project-root/
├── backend/
│   ├── main.py                  # FastAPI entry point
│   ├── database.py              # SQLAlchemy + SQLite setup
│   ├── models.py                # ORM models
│   ├── schemas.py               # Pydantic schemas
│   ├── seed_templates.py        # Template fingerprint seeder
│   ├── requirements.txt         # Python dependencies
│   ├── analyzers/
│   │   ├── __init__.py
│   │   ├── code_scanner.py      # Language/framework detector
│   │   ├── template_detector.py # Originality analysis
│   │   ├── backend_checker.py   # Backend reality check
│   │   ├── depth_analyzer.py    # Architecture depth
│   │   └── claim_checker.py     # Claim vs code
│   ├── scoring/
│   │   ├── __init__.py
│   │   └── engine.py            # Weighted scoring
│   └── routers/
│       ├── __init__.py
│       └── projects.py          # REST API endpoints
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Root component + routing
│   │   ├── main.jsx             # React entry
│   │   ├── index.css            # Design system
│   │   ├── api.js               # Backend API client
│   │   ├── components/
│   │   │   ├── ScoreGauge.jsx   # Circular score gauge
│   │   │   ├── FlagBadges.jsx   # Warning flag badges
│   │   │   ├── MetricsChart.jsx # Radar + bar charts
│   │   │   └── UploadForm.jsx   # ZIP upload form
│   │   └── pages/
│   │       ├── Dashboard.jsx    # Upload + history
│   │       └── AnalysisResult.jsx # Detailed results
│   ├── package.json
│   └── vite.config.js
│
└── README.md                    # This file
```

---

## 🧪 Sample Demo

### How to Test

1. Start both backend and frontend (see above)
2. Create a test project ZIP:
   - Take any small project folder
   - ZIP it: right-click → Send to → Compressed (zipped) folder
3. Open http://localhost:5173
4. Enter a project name
5. Upload the ZIP file
6. (Optional) Enter feature claims
7. Click "Analyze Project"
8. View the detailed analysis results

### What to Expect

The system will show:
- **Authenticity Score** (0–100) with color-coded gauge
- **Flags** if any issues detected (Copied, UI-Only, Shallow, etc.)
- **Radar chart** of all 5 dimensions
- **Bar chart** with color-coded scores
- **Dimension breakdown** with explanations and evidence
- **Claim comparison table** (if claims were provided)
- **Architecture info** (project type, layers, DB operations)

---

## 🎓 Viva-Ready Explanation

### Q: What problem does this system solve?

**A:** Students sometimes submit fake, copied, or template-based projects. Manual evaluation is time-consuming and subjective. This system automates the detection of project inauthenticity by analyzing the actual source code rather than UI or presentations.

### Q: How is the score calculated?

**A:** The score is a weighted average of 5 independent dimensions: Code Originality (25%), Backend Reality (25%), Architecture Depth (20%), Code Complexity (15%), and Claim Consistency (15%). Each dimension uses pattern matching and rule-based analysis to produce a 0–100 sub-score with human-readable explanations.

### Q: Why not use AI/ML for detection?

**A:** Rule-based analysis is chosen because: (1) it produces explainable results that evaluators can understand and defend, (2) it does not require training data or labeled datasets, (3) every score has clear, verifiable reasoning. This makes the system trustworthy for academic evaluation.

### Q: How does template detection work?

**A:** We maintain fingerprints of 8 common starter templates. For each uploaded project, we check for matching file names, content patterns, and directory structures. We also measure boilerplate ratio and code diversity using file-level hashing.

### Q: How do you detect fake backends?

**A:** We search for API route definitions (Flask decorators, Express routes, etc.), database operations (SQL queries, ORM calls), and business logic patterns. We also check for mock indicators like mockData, fakeApi, localStorage usage, and hardcoded arrays.

### Q: What is the claim checker?

**A:** Students submit a list of features they claim in their report. We map each claim to 17 feature categories (ML, database, auth, payment, etc.). Each category has specific code patterns we search for. This reveals overclaimed features — e.g., claiming "AI" when the code only has if-else logic.

### Q: What tech stack is used?

**A:** Backend: Python FastAPI with SQLAlchemy and SQLite. Frontend: React with Vite, Recharts for charts. Analysis: regex-based pattern matching, file-structure fingerprinting, decision-point counting for complexity.

---

## 🔮 Future Scope

1. **AST-Based Analysis** — Use Python AST and JavaScript parsers for deeper code understanding
2. **Machine Learning Similarity** — Train a model on genuine vs. copied projects for better detection
3. **Git History Analysis** — Analyze commit patterns to detect bulk-commit fraud
4. **Multi-Project Comparison** — Detect plagiarism across student submissions
5. **PDF Report Parsing** — Auto-extract claims from uploaded PDF reports
6. **LLM Integration** — Use GPT/Claude API for intelligent claim-to-code verification
7. **Batch Processing** — Upload and analyze multiple projects at once
8. **Export Reports** — Generate PDF analysis reports for faculty
9. **User Authentication** — Role-based access for students, evaluators, and admins
10. **Cloud Deployment** — Deploy on AWS/Azure/GCP with CI/CD pipeline

---

## 📄 License

This project is developed for academic purposes as part of a final year project.
