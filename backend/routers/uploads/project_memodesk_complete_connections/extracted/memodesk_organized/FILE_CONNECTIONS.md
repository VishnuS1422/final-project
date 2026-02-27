# 🔗 MemoDesk - Complete File Connection Guide

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER'S BROWSER                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   HTML       │  │     CSS      │  │  JavaScript  │         │
│  │ (Templates)  │  │  (Styling)   │  │  (Logic)     │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
│         │                  │                  │                 │
│         └──────────────────┴──────────────────┘                │
│                            │                                    │
│                    ┌───────▼────────┐                          │
│                    │   Bootstrap 5   │                          │
│                    │  (Framework)    │                          │
│                    └────────────────┘                          │
└─────────────────────────────┬───────────────────────────────────┘
                              │ HTTP Requests
                              │ (GET/POST)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FLASK SERVER                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                      app.py                               │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐         │  │
│  │  │  Routes    │  │  Database  │  │  Templates │         │  │
│  │  │  Handler   │◄─┤   Helper   │◄─┤  Renderer  │         │  │
│  │  └────────────┘  └────────────┘  └────────────┘         │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                  │
│                              ▼                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   schema.sql                              │  │
│  │  Creates:  memos, departments, memo_recipients tables    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                  │
│                              ▼                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              instance/memos.db                            │  │
│  │              (SQLite Database)                            │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔗 Detailed File Connections

### **1. Frontend → Backend Connection**

#### **HTML Templates** (Jinja2)
```
templates/base.html          ← Master template
    ├── Includes: Bootstrap CSS (CDN)
    ├── Includes: Bootstrap Icons (CDN)
    ├── Includes: Google Fonts (CDN)
    ├── Links to: static/css/style.css
    └── Links to: static/js/main.js
    
    ↓ Extended by:
    
templates/index.html         ← Dashboard
templates/memos.html         ← Memos list
templates/form.html          ← Create/Edit form
templates/view.html          ← Single memo view
templates/departments.html   ← Departments grid
```

**Connection Method:** Jinja2 Template Inheritance
```html
<!-- In base.html -->
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}"/>
<script src="{{ url_for('static', filename='js/main.js') }}"></script>

<!-- In child templates -->
{% extends 'base.html' %}
{% block content %}
  <!-- Page content here -->
{% endblock %}
```

---

### **2. CSS Connection Chain**

```
┌────────────────────────────────────────────┐
│  Browser loads HTML (base.html)            │
└─────────────────┬──────────────────────────┘
                  │
                  ▼
┌────────────────────────────────────────────┐
│  Loads Bootstrap 5 CSS (CDN)               │
│  https://cdn.jsdelivr.net/.../bootstrap... │
└─────────────────┬──────────────────────────┘
                  │
                  ▼
┌────────────────────────────────────────────┐
│  Loads Bootstrap Icons (CDN)               │
│  https://cdn.jsdelivr.net/.../bootstrap... │
└─────────────────┬──────────────────────────┘
                  │
                  ▼
┌────────────────────────────────────────────┐
│  Loads Google Fonts (CDN)                  │
│  DM Serif Display + DM Sans                │
└─────────────────┬──────────────────────────┘
                  │
                  ▼
┌────────────────────────────────────────────┐
│  Loads Custom CSS                          │
│  /static/css/style.css                     │
│  (Overrides Bootstrap defaults)            │
└────────────────────────────────────────────┘
```

**Priority Order (Cascade):**
1. Bootstrap 5 base styles
2. Bootstrap Icons
3. Google Fonts
4. **Custom CSS** (highest priority - overrides everything)

**Example Override:**
```css
/* Bootstrap default button */
.btn-primary { background: #0d6efd; }

/* Our custom override in style.css */
.btn-primary { background: var(--navy); } /* #1e293b */
```

---

### **3. JavaScript Connection**

```
┌────────────────────────────────────────────┐
│  Browser loads HTML                        │
└─────────────────┬──────────────────────────┘
                  │
                  ▼
┌────────────────────────────────────────────┐
│  Loads Bootstrap JS Bundle (CDN)           │
│  Includes: Popper.js, Bootstrap utilities  │
└─────────────────┬──────────────────────────┘
                  │
                  ▼
┌────────────────────────────────────────────┐
│  Loads Custom JavaScript                   │
│  /static/js/main.js                        │
│  - Sidebar toggle                          │
│  - Form validation                         │
│  - Toast notifications                     │
│  - Delete confirmations                    │
│  - Stats counter animation                 │
└────────────────────────────────────────────┘
```

**Loading Order (Critical!):**
```html
<!-- MUST load Bootstrap first -->
<script src="https://cdn.../bootstrap.bundle.min.js"></script>

<!-- Then load our custom JS -->
<script src="{{ url_for('static', filename='js/main.js') }}"></script>
```

---

### **4. Backend Routing (Flask → Templates)**

#### **app.py Routes → Templates Mapping:**

```python
# app.py
@app.route('/')
def index():
    return render_template('index.html', stats=stats, recent=recent)
    #                      ↓
    #             templates/index.html
    #                      ↓
    #             {% extends 'base.html' %}
    #                      ↓
    #             Loads: CSS + JS + Bootstrap
```

**Complete Flow:**
```
User visits: http://localhost:5000/
         ↓
Flask executes: @app.route('/')
         ↓
Function: index()
         ↓
Queries database: db.execute("SELECT COUNT(*) FROM memos")
         ↓
Renders template: render_template('index.html', stats=stats)
         ↓
Jinja2 processes: {% extends 'base.html' %}
         ↓
Inserts: {% block content %}...{% endblock %}
         ↓
Sends HTML to browser
         ↓
Browser loads: CSS, JS, Bootstrap
         ↓
Page displays!
```

---

### **5. Static Files URL Resolution**

#### **Flask's url_for() Function:**

```python
# In templates (Jinja2)
{{ url_for('static', filename='css/style.css') }}
#     ↓
# Becomes:
/static/css/style.css
#     ↓
# Flask maps to:
memodesk_organized/static/css/style.css
```

**Complete Path:**
```
HTML:    {{ url_for('static', filename='css/style.css') }}
         ↓
Flask:   /static/css/style.css
         ↓
Server:  memodesk_organized/static/css/style.css
         ↓
Browser: Downloads and applies CSS
```

---

### **6. Database Connection**

```
app.py
  ↓
def get_db():
  conn = sqlite3.connect(DATABASE)
  #                      ↓
  #          instance/memos.db
  #                      ↓
  #          Created from schema.sql on first run
  
def init_db():
  with open('schema.sql', 'r') as f:
    conn.executescript(f.read())
  #                   ↓
  #   Creates tables: memos, departments, memo_recipients
  #   Inserts sample data
```

**Query Flow:**
```
User clicks "View All Memos"
         ↓
Browser: GET /memos
         ↓
Flask: @app.route('/memos')
         ↓
Function: memos()
         ↓
Database: db.execute("SELECT * FROM memos ORDER BY created_at DESC")
         ↓
Returns: List of Row objects
         ↓
Template: render_template('memos.html', memos=all_memos)
         ↓
Jinja2: {% for memo in memos %}
         ↓
HTML: <td>{{ memo.title }}</td>
         ↓
Browser: Displays table
```

---

## 📁 File Connection Map

### **Frontend Files:**

```
base.html (Master Template)
├── Links to Bootstrap CSS ─────────────► CDN
├── Links to Bootstrap Icons ───────────► CDN
├── Links to Google Fonts ──────────────► CDN
├── Links to /static/css/style.css ─────► static/css/style.css
├── Links to /static/js/main.js ────────► static/js/main.js
└── Includes Bootstrap JS ──────────────► CDN

index.html
├── Extends base.html
├── Uses Bootstrap classes: .col-6, .btn, .card
├── Uses custom classes: .stat-card, .memo-table
└── Displays: {{ stats.total }}, {{ memo.title }}

memos.html
├── Extends base.html
├── Bootstrap form: .form-control, .form-select
├── Bootstrap table: .table, .table-responsive
└── Displays: {% for memo in memos %}

form.html
├── Extends base.html
├── Bootstrap forms: .form-label, .form-control
├── JavaScript validation: main.js (memoForm)
└── Submits to: POST /memos/new or /memos/<id>/edit

view.html
├── Extends base.html
├── Custom styles: .memo-paper, .memo-body-text
└── Displays: {{ memo.to_field }}, {{ memo.body }}

departments.html
├── Extends base.html
├── Bootstrap grid: .row, .col-12, .col-md-6
└── Displays: {% for dept in departments %}
```

### **Backend Files:**

```
app.py (Flask Application)
├── Imports Flask, sqlite3
├── Connects to instance/memos.db
├── Routes:
│   ├── / ────────────────────────► renders index.html
│   ├── /memos ────────────────────► renders memos.html
│   ├── /memos/new ────────────────► renders form.html
│   ├── /memos/<id> ───────────────► renders view.html
│   ├── /memos/<id>/edit ──────────► renders form.html
│   ├── /departments ──────────────► renders departments.html
│   ├── /api/memos ────────────────► returns JSON
│   └── /api/stats ────────────────► returns JSON
└── Functions:
    ├── get_db() ──────────────────► Connects to SQLite
    ├── init_db() ─────────────────► Runs schema.sql
    └── render_template() ─────────► Processes Jinja2

schema.sql
├── CREATE TABLE memos
├── CREATE TABLE departments
├── CREATE TABLE memo_recipients
└── INSERT sample data ────────────► 3 memos, 6 departments

instance/memos.db (Created automatically)
├── memos table (10 columns)
├── departments table (4 columns)
└── memo_recipients table (3 columns)
```

---

## 🔄 Request/Response Flow

### **Example: Viewing a Memo**

```
1. USER ACTION
   User clicks: "View" button on memo #1
                    ↓
2. BROWSER
   Sends: GET /memos/1
                    ↓
3. FLASK (app.py)
   Route: @app.route('/memos/<int:memo_id>')
   Function: view_memo(1)
                    ↓
4. DATABASE
   Query: SELECT * FROM memos WHERE id = 1
   Returns: Row(id=1, title="Q1 2026 Strategy", ...)
                    ↓
5. TEMPLATE ENGINE (Jinja2)
   Renders: templates/view.html
   Variables: memo.title, memo.body, memo.date
                    ↓
6. HTML GENERATION
   Extends: base.html
   Includes: CSS + JS + Bootstrap
   Populates: {{ memo.title }} → "Q1 2026 Strategy"
                    ↓
7. BROWSER RECEIVES
   HTML with inline data
                    ↓
8. BROWSER LOADS ASSETS
   /static/css/style.css
   /static/js/main.js
   Bootstrap CSS/JS (CDN)
                    ↓
9. BROWSER RENDERS
   Final styled page displayed
```

---

## 🎯 Key Connection Points

### **1. Template Variables (Python → HTML)**
```python
# app.py
return render_template('index.html', stats={'total': 10})
```
```html
<!-- index.html -->
{{ stats.total }}  <!-- Outputs: 10 -->
```

### **2. URL Routing (Flask)**
```python
# app.py
@app.route('/memos/<int:memo_id>')  # Route pattern
def view_memo(memo_id):              # Function receives ID
    memo = db.execute("SELECT * FROM memos WHERE id = ?", (memo_id,))
    return render_template('view.html', memo=memo)
```

### **3. Form Submission (HTML → Flask)**
```html
<!-- form.html -->
<form method="POST" action="{{ url_for('new_memo') }}">
  <input name="title" value="{{ memo.title if memo else '' }}">
  <button type="submit">Save</button>
</form>
```
```python
# app.py
@app.route('/memos/new', methods=['POST'])
def new_memo():
    title = request.form.get('title')  # Gets form data
    db.execute("INSERT INTO memos (title) VALUES (?)", (title,))
```

### **4. Static Files (Flask → Browser)**
```html
<!-- base.html -->
<link href="{{ url_for('static', filename='css/style.css') }}" rel="stylesheet"/>
<!--         ↓ Flask converts to: /static/css/style.css -->
```

### **5. Bootstrap Components (CSS → HTML)**
```html
<!-- Uses Bootstrap classes -->
<button class="btn btn-primary">Click Me</button>
<!--           ↓ Bootstrap CSS styles this -->
```
```css
/* Bootstrap CSS defines */
.btn-primary { background: #0d6efd; }

/* style.css overrides */
.btn-primary { background: var(--navy); }
```

---

## 📋 Connection Checklist

To verify all connections work:

```
✅ app.py can find templates/ folder
✅ Templates can extend base.html
✅ base.html can load static/css/style.css
✅ base.html can load static/js/main.js
✅ Bootstrap CSS/JS load from CDN
✅ Google Fonts load from CDN
✅ Flask can connect to instance/memos.db
✅ schema.sql creates tables successfully
✅ Routes map to correct templates
✅ Form submissions reach Flask
✅ Database queries return data
✅ Templates display data correctly
```

---

## 🚀 Startup Connection Flow

```
1. Run: python run.py
         ↓
2. Python executes: from app import app, init_db
         ↓
3. Flask initializes: app = Flask(__name__)
         ↓
4. Database check: init_db() → instance/memos.db
         ↓
5. If DB missing: Runs schema.sql
         ↓
6. Server starts: http://localhost:5000
         ↓
7. User visits: http://localhost:5000
         ↓
8. Flask routes: @app.route('/') → index()
         ↓
9. Template renders: render_template('index.html')
         ↓
10. Browser loads: HTML + CSS + JS + Bootstrap
         ↓
11. Page displays: Fully styled dashboard
```

---

**This is how all files connect to create a working full-stack application!** 🎯
