# 📋 MemoDesk - Complete Installation & Structure Guide

## 📁 **REQUIRED FOLDER STRUCTURE** (EXACT LAYOUT)

```
memodesk_organized/
│
├── 📄 app.py                          ← Flask backend (Python)
├── 📄 schema.sql                      ← Database schema (SQL)
├── 📄 requirements.txt                ← Python dependencies
├── 📄 README.md                       ← Project documentation
│
├── 📁 templates/                      ← HTML Templates (Jinja2)
│   ├── base.html                      ← Base layout with sidebar/topbar
│   ├── index.html                     ← Dashboard page
│   ├── memos.html                     ← All memos list with filters
│   ├── form.html                      ← Create/Edit memo form
│   ├── view.html                      ← Single memo view (paper style)
│   └── departments.html               ← Departments grid
│
├── 📁 static/                         ← Static Assets (CSS/JS)
│   ├── 📁 css/
│   │   └── style.css                  ← Custom CSS styling
│   └── 📁 js/
│       └── main.js                    ← JavaScript functionality
│
└── 📁 instance/                       ← Auto-generated (database storage)
    └── memos.db                       ← SQLite database (created on first run)
```

---

## 🎯 **CRITICAL: Folder Structure Rules**

### ✅ **DO's**
1. **Keep exact folder names**: `templates`, `static`, `instance`
2. **Create nested folders**: `static/css/` and `static/js/`
3. **Place files in correct locations** as shown above
4. **All 6 HTML files** must be in `templates/` folder
5. **CSS in** `static/css/` **folder** (not root!)
6. **JS in** `static/js/` **folder** (not root!)

### ❌ **DON'Ts**
- Don't put HTML files in root folder
- Don't rename `templates` or `static` folders
- Don't put CSS/JS files in root
- Don't create random subfolders

---

## 🚀 **Step-by-Step Setup**

### **Option A: Windows (Command Prompt)**

```cmd
REM 1. Create main folder
mkdir memodesk_organized
cd memodesk_organized

REM 2. Create all subfolders
mkdir templates
mkdir static
mkdir static\css
mkdir static\js
mkdir instance

REM 3. Download all 12 files from above

REM 4. Place files in correct folders:
REM    Root: app.py, schema.sql, requirements.txt, README.md
REM    templates\: all 6 .html files
REM    static\css\: style.css
REM    static\js\: main.js

REM 5. Install Flask
pip install -r requirements.txt

REM 6. Run the app
python app.py
```

### **Option B: Mac/Linux (Terminal)**

```bash
# 1. Create folder structure
mkdir -p memodesk_organized/{templates,static/{css,js},instance}
cd memodesk_organized

# 2. Download all 12 files from above

# 3. Place files in correct locations

# 4. Install Flask
pip3 install -r requirements.txt

# 5. Run the app
python3 app.py
```

---

## 📦 **File Placement Checklist**

Copy this checklist and verify each file:

```
memodesk_organized/
├── ✅ app.py                           (7.8 KB)
├── ✅ schema.sql                       (2.9 KB)
├── ✅ requirements.txt                 (13 bytes)
├── ✅ README.md                        (2.7 KB)
│
├── templates/
│   ├── ✅ base.html                    (3.5 KB)
│   ├── ✅ index.html                   (4.2 KB)
│   ├── ✅ memos.html                   (4.7 KB)
│   ├── ✅ form.html                    (4.9 KB)
│   ├── ✅ view.html                    (2.5 KB)
│   └── ✅ departments.html             (1.1 KB)
│
└── static/
    ├── css/
    │   └── ✅ style.css                (12.9 KB)
    └── js/
        └── ✅ main.js                  (4.9 KB)
```

**Total: 12 files across 4 directories**

---

## 🔍 **Verify Installation**

After placing all files, verify structure:

### Windows:
```cmd
dir /s
```

### Mac/Linux:
```bash
find . -type f
```

You should see exactly 12 files in the output.

---

## ▶️ **Running the Application**

### First Run:
```bash
python app.py
# or
python3 app.py
```

**Expected Output:**
```
✅ Database initialized
🚀 Starting server at http://localhost:5000
 * Running on http://0.0.0.0:5000
```

### Open Browser:
```
http://localhost:5000
```

You should see:
- ✅ Dashboard with 4 stat cards
- ✅ 3 sample memos in the table
- ✅ Working sidebar navigation
- ✅ Navy blue + amber color scheme

---

## 🎨 **Visual Structure Map**

### **Backend (Python Flask)**
```
app.py
  ├── Routes (URLs)
  │   ├── / → Dashboard
  │   ├── /memos → All memos list
  │   ├── /memos/new → Create form
  │   ├── /memos/<id> → View single memo
  │   ├── /memos/<id>/edit → Edit form
  │   ├── /departments → Departments grid
  │   └── /api/* → JSON endpoints
  │
  └── Database (SQLite)
      └── instance/memos.db
          ├── memos table (memo records)
          ├── departments table (dept info)
          └── memo_recipients table (relationships)
```

### **Frontend (HTML/CSS/JS)**
```
templates/
  ├── base.html (Master Template)
  │   ├── Sidebar navigation
  │   ├── Top bar
  │   └── Content area {% block content %}
  │
  └── Page Templates (extend base.html)
      ├── index.html → Dashboard stats & recent memos
      ├── memos.html → Filterable table of all memos
      ├── form.html → Create/edit form
      ├── view.html → Memo paper display
      └── departments.html → Department cards grid

static/
  ├── css/style.css
  │   ├── Color variables (navy/amber/cream)
  │   ├── Sidebar & topbar styles
  │   ├── Card & table components
  │   ├── Form controls
  │   └── Responsive breakpoints
  │
  └── js/main.js
      ├── Sidebar toggle (mobile)
      ├── Form validation
      ├── Toast notifications
      ├── Delete confirmations
      └── Stats counter animation
```

---

## 🛠️ **Tech Stack Architecture**

### **Layer Breakdown:**

| Layer | Technology | Files |
|-------|-----------|-------|
| **Frontend UI** | HTML5 + Jinja2 | `templates/*.html` |
| **Styling** | CSS3 + Bootstrap 5 | `static/css/style.css` |
| **Interactivity** | JavaScript ES6 | `static/js/main.js` |
| **Backend** | Python 3 + Flask | `app.py` |
| **Database** | SQLite 3 | `schema.sql` → `instance/memos.db` |
| **Fonts** | Google Fonts | DM Serif Display + DM Sans |
| **Icons** | Bootstrap Icons | 1.11.3 (CDN) |

---

## 🐛 **Troubleshooting**

### ❌ **Error: "Template not found"**
**Cause:** HTML files not in `templates/` folder  
**Fix:** Move all `.html` files into `templates/` directory

### ❌ **Error: "Static file not found" (CSS/JS broken)**
**Cause:** CSS or JS files in wrong location  
**Fix:** 
- Move `style.css` to `static/css/style.css`
- Move `main.js` to `static/js/main.js`

### ❌ **Error: "No module named 'flask'"**
**Cause:** Flask not installed  
**Fix:** `pip install flask`

### ❌ **Error: "Unable to open database file"**
**Cause:** No write permissions or `instance/` folder missing  
**Fix:** Create `instance/` folder manually

### ❌ **Port 5000 already in use**
**Cause:** Another app using port 5000  
**Fix:** Edit `app.py` line 196:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change to 5001
```

---

## 📊 **Database Schema (3 Tables)**

### **memos** (Main table)
- `id` (PK)
- `title`, `to_field`, `from_field`, `date`, `re_field`, `body`
- `priority` (low/normal/high/urgent)
- `status` (draft/sent/archived)
- `created_at`, `updated_at`

### **departments**
- `id` (PK)
- `name`, `head`, `email`

### **memo_recipients** (Junction table)
- `id` (PK)
- `memo_id` (FK → memos)
- `department_id` (FK → departments)

---

## 🎯 **Quick Start Checklist**

- [ ] Created folder: `memodesk_organized/`
- [ ] Created subfolder: `templates/`
- [ ] Created subfolder: `static/css/`
- [ ] Created subfolder: `static/js/`
- [ ] Copied 4 files to root
- [ ] Copied 6 HTML files to `templates/`
- [ ] Copied `style.css` to `static/css/`
- [ ] Copied `main.js` to `static/js/`
- [ ] Installed Flask: `pip install -r requirements.txt`
- [ ] Ran app: `python app.py`
- [ ] Opened browser: `http://localhost:5000`
- [ ] Saw working dashboard with sample data

---

## 🌐 **URL Routes Map**

| URL | Page | Template |
|-----|------|----------|
| `/` | Dashboard | `index.html` |
| `/memos` | All memos list | `memos.html` |
| `/memos/new` | Create new memo | `form.html` |
| `/memos/1` | View memo #1 | `view.html` |
| `/memos/1/edit` | Edit memo #1 | `form.html` |
| `/departments` | Departments grid | `departments.html` |
| `/api/memos` | JSON: All memos | (API) |
| `/api/stats` | JSON: Statistics | (API) |

---

## 📝 **Development Tips**

### Modify Colors:
Edit `static/css/style.css` (lines 8-18) CSS variables:
```css
:root {
  --navy:       #1a2744;  /* Primary color */
  --amber:      #e8a020;  /* Accent color */
  --cream:      #f8f5f0;  /* Background */
}
```

### Add New Route:
Edit `app.py`, add before `if __name__`:
```python
@app.route('/my-page')
def my_page():
    return render_template('my_page.html')
```

### Debug Mode:
Already enabled on line 196 of `app.py`:
```python
app.run(debug=True, ...)  # Auto-reload on file changes
```

---

**Need help?** Double-check folder structure matches the diagram at the top! 🎯
