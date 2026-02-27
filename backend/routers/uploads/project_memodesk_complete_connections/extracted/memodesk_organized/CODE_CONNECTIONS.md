# 💻 Code-Level File Connections

## 1️⃣ HTML → CSS Connection

### **base.html** (Line 15)
```html
<!-- Custom CSS -->
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}"/>
```
**↓ Connects to:**

### **static/css/style.css** (Line 1-20)
```css
:root {
  --navy:       #1e293b;
  --amber:      #f59e0b;
  --white:      #ffffff;
}

body {
  font-family: 'DM Sans', sans-serif;
  background: #f5f7fa;
}
```

**Result:** All pages inherit these colors and fonts

---

## 2️⃣ HTML → JavaScript Connection

### **base.html** (Line 89)
```html
<!-- Custom JS -->
<script src="{{ url_for('static', filename='js/main.js') }}"></script>
```
**↓ Connects to:**

### **static/js/main.js** (Line 5-15)
```javascript
document.addEventListener('DOMContentLoaded', () => {
  // Sidebar Toggle
  const sidebar = document.getElementById('sidebar');
  const sidebarToggle = document.getElementById('sidebarToggle');
  
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });
  }
});
```

**Result:** Mobile sidebar toggle works

---

## 3️⃣ HTML → Bootstrap Connection

### **base.html** (Line 8-10)
```html
<!-- Bootstrap 5 -->
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet"/>
```

**↓ Enables Bootstrap classes in all templates:**

### **index.html** (Line 10-15)
```html
<div class="col-6 col-xl-3">
  <div class="stat-card stat-total">
    <button class="btn btn-primary btn-sm">
      <i class="bi bi-plus-lg me-1"></i>New Memo
    </button>
  </div>
</div>
```

**Classes used:**
- `col-6` → Bootstrap grid (50% width)
- `col-xl-3` → Bootstrap grid (25% on large screens)
- `btn btn-primary btn-sm` → Bootstrap button styles
- `bi bi-plus-lg` → Bootstrap icon
- `me-1` → Bootstrap margin-end utility

---

## 4️⃣ Flask → HTML Connection (Route to Template)

### **app.py** (Line 25-37)
```python
@app.route('/')
def index():
    db = get_db()
    stats = {
        'total':    db.execute("SELECT COUNT(*) FROM memos").fetchone()[0],
        'sent':     db.execute("SELECT COUNT(*) FROM memos WHERE status='sent'").fetchone()[0],
        'draft':    db.execute("SELECT COUNT(*) FROM memos WHERE status='draft'").fetchone()[0],
        'urgent':   db.execute("SELECT COUNT(*) FROM memos WHERE priority='urgent'").fetchone()[0],
    }
    recent = db.execute("SELECT * FROM memos ORDER BY created_at DESC LIMIT 5").fetchall()
    db.close()
    return render_template('index.html', stats=stats, recent=recent)
    #                      ↓               ↓           ↓
    #                   Template      Variable 1   Variable 2
```

**↓ Data passed to:**

### **templates/index.html** (Line 14-17)
```html
<div class="stat-value">{{ stats.total }}</div>
<div class="stat-label">Total Memos</div>

{% for memo in recent %}
  <td class="memo-title">{{ memo.title }}</td>
{% endfor %}
```

**Result:** 
- `{{ stats.total }}` displays the count (e.g., "3")
- `{% for memo in recent %}` loops through 5 memos
- `{{ memo.title }}` displays each memo title

---

## 5️⃣ Flask → Database Connection

### **app.py** (Line 9-15)
```python
DATABASE = os.path.join(app.instance_path, 'memos.db')

def get_db():
    os.makedirs(app.instance_path, exist_ok=True)
    conn = sqlite3.connect(DATABASE)
    #                      ↓
    #            instance/memos.db
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
```

**↓ Creates/connects to:**

### **instance/memos.db** (SQLite file)
```
Created by: init_db() function
Schema from: schema.sql
Contains:
  ├── memos table (10 columns)
  ├── departments table (4 columns)
  └── memo_recipients table (3 columns)
```

---

## 6️⃣ Schema → Database Connection

### **app.py** (Line 17-22)
```python
def init_db():
    os.makedirs(app.instance_path, exist_ok=True)
    with get_db() as conn:
        with open(os.path.join(os.path.dirname(__file__), 'schema.sql'), 'r') as f:
            conn.executescript(f.read())
            #                  ↓
            #          Reads and executes schema.sql
```

**↓ Executes:**

### **schema.sql** (Line 4-13)
```sql
CREATE TABLE IF NOT EXISTS memos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    to_field TEXT NOT NULL,
    from_field TEXT NOT NULL,
    date TEXT NOT NULL,
    re_field TEXT NOT NULL,
    body TEXT NOT NULL,
    priority TEXT DEFAULT 'normal' CHECK(priority IN ('low', 'normal', 'high', 'urgent')),
    status TEXT DEFAULT 'draft' CHECK(status IN ('draft', 'sent', 'archived')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Result:** Tables created in `instance/memos.db`

---

## 7️⃣ Template Inheritance

### **base.html** (Line 82-85)
```html
<!-- Page Content -->
<main class="page-content">
  {% block content %}{% endblock %}
  <!--  ↑ Placeholder for child content -->
</main>
```

**↓ Extended by:**

### **index.html** (Line 1-4)
```html
{% extends 'base.html' %}
{% block title %}Dashboard — MemoDesk{% endblock %}
{% block page_title %}Dashboard{% endblock %}

{% block content %}
<!-- This content replaces {% block content %} in base.html -->
<div class="row g-4 mt-1">
  <!-- Dashboard content here -->
</div>
{% endblock %}
```

**Result:** 
- `base.html` provides: sidebar, topbar, CSS, JS
- `index.html` provides: dashboard-specific content
- Final page = base layout + dashboard content

---

## 8️⃣ Form → Flask Connection (POST)

### **form.html** (Line 17-20)
```html
<form method="POST" id="memoForm" novalidate>
  <!--        ↓ Submits to current URL -->
  
  <input type="text" name="title" class="form-control" required>
  <!--                ↓ Form field name -->
  
  <input type="text" name="to_field" class="form-control" required>
  <input type="text" name="from_field" class="form-control" required>
  
  <button type="submit" name="status" value="sent" class="btn btn-primary">
    Send Memo
  </button>
</form>
```

**↓ Submits to:**

### **app.py** (Line 68-91)
```python
@app.route('/memos/new', methods=['GET', 'POST'])
def new_memo():
    if request.method == 'POST':
        title    = request.form.get('title', '').strip()
        #                          ↑ Gets 'title' field
        to_field = request.form.get('to_field', '').strip()
        #                          ↑ Gets 'to_field' field
        from_f   = request.form.get('from_field', '').strip()
        #                          ↑ Gets 'from_field' field
        
        # ... validation ...
        
        cur = db.execute(
            "INSERT INTO memos (title, to_field, from_field, ...) VALUES (?, ?, ?, ...)",
            (title, to_field, from_f, ...)
        )
        #  ↓ Saves to database
        
        db.commit()
        return redirect(url_for('view_memo', memo_id=cur.lastrowid))
```

**Result:** Form data → Flask → Database → Redirect to view page

---

## 9️⃣ CSS Custom Classes → HTML

### **static/css/style.css** (Line 170-180)
```css
.stat-card {
  background: var(--white);
  border-radius: 14px;
  padding: 20px;
  border: 1px solid var(--border);
}

.stat-icon {
  width: 52px; 
  height: 52px;
  border-radius: 13px;
}
```

**↓ Applied in:**

### **index.html** (Line 11-18)
```html
<div class="stat-card stat-total">
  <!--   ↑ Custom class defined in style.css -->
  <div class="stat-icon"><i class="bi bi-files"></i></div>
  <!--   ↑ Custom class -->
  <div class="stat-body">
    <div class="stat-value">{{ stats.total }}</div>
    <!--   ↑ Custom class -->
  </div>
</div>
```

**Result:** Cards styled with custom colors and spacing

---

## 🔟 JavaScript DOM → HTML

### **static/js/main.js** (Line 45-68)
```javascript
// Form Validation
const memoForm = document.getElementById('memoForm');
//                                      ↑ Finds form by ID

if (memoForm) {
  memoForm.addEventListener('submit', (e) => {
    let valid = true;
    
    memoForm.querySelectorAll('[required]').forEach(field => {
      //                       ↑ Finds all required fields
      
      if (!field.value.trim()) {
        field.classList.add('is-invalid');
        //               ↑ Adds Bootstrap validation class
        valid = false;
      }
    });
    
    if (!valid) {
      e.preventDefault();
      showToast('Please fill in all required fields.', 'danger');
    }
  });
}
```

**↓ Interacts with:**

### **form.html** (Line 17)
```html
<form method="POST" id="memoForm" novalidate>
<!--                ↑ JavaScript finds this ID -->

  <input type="text" name="title" class="form-control" required>
  <!--                                                  ↑ JS validates this -->
</form>
```

**Result:** Real-time form validation before submission

---

## 1️⃣1️⃣ API Endpoint → JSON

### **app.py** (Line 179-185)
```python
@app.route('/api/memos')
def api_memos():
    db = get_db()
    rows = db.execute("SELECT * FROM memos ORDER BY created_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])
    #      ↓ Converts to JSON
```

**↓ Returns JSON like:**
```json
[
  {
    "id": 1,
    "title": "Q1 2026 Strategy",
    "to_field": "All Department Managers",
    "from_field": "Jane Smith, COO",
    "date": "2026-02-16",
    "priority": "high",
    "status": "sent"
  },
  ...
]
```

**Can be accessed via:**
```javascript
// In JavaScript (if needed)
fetch('/api/memos')
  .then(res => res.json())
  .then(data => console.log(data));
```

---

## 1️⃣2️⃣ Bootstrap → Custom CSS Override

### **Bootstrap Default** (from CDN)
```css
.btn-primary {
  background-color: #0d6efd;  /* Bootstrap blue */
  border-color: #0d6efd;
}
```

**↓ Overridden by:**

### **static/css/style.css** (Line 360-365)
```css
.btn-primary {
  background: var(--navy);  /* #1e293b - our navy */
  border-color: var(--navy);
  font-weight: 600;
}
```

**Result:** All primary buttons use navy instead of blue

**How it works:**
1. Bootstrap CSS loads first (from CDN)
2. Custom CSS loads after (from `/static/css/style.css`)
3. CSS cascade: Later rules override earlier ones
4. Result: Custom navy color wins

---

## 📊 Complete Data Flow Example

### **User Action: Create a Memo**

```
1. USER
   Fills form in browser
        ↓

2. HTML (form.html)
   <form method="POST">
     <input name="title" value="New Memo">
     <button type="submit">Send</button>
   </form>
        ↓

3. JAVASCRIPT (main.js)
   Validates form fields
   if (valid) { form.submit() }
        ↓

4. BROWSER
   POST /memos/new
   Body: title=New Memo&to_field=All Staff&...
        ↓

5. FLASK (app.py)
   @app.route('/memos/new', methods=['POST'])
   title = request.form.get('title')
        ↓

6. DATABASE (memos.db)
   INSERT INTO memos (title, ...) VALUES ('New Memo', ...)
        ↓

7. FLASK (app.py)
   return redirect(url_for('view_memo', memo_id=4))
        ↓

8. BROWSER
   GET /memos/4
        ↓

9. FLASK (app.py)
   SELECT * FROM memos WHERE id = 4
   render_template('view.html', memo=memo)
        ↓

10. TEMPLATE ENGINE (Jinja2)
    Extends base.html
    Displays {{ memo.title }}
        ↓

11. BROWSER
    Loads CSS, JS, Bootstrap
    Renders styled page
        ↓

12. USER
    Sees new memo displayed!
```

---

## 🔗 Key Connection Points Summary

| Connection Type | From | To | Method |
|----------------|------|-----|--------|
| Template Extends | index.html | base.html | `{% extends %}` |
| CSS Link | base.html | style.css | `{{ url_for('static', ...) }}` |
| JS Link | base.html | main.js | `{{ url_for('static', ...) }}` |
| Route → Template | app.py | index.html | `render_template()` |
| Template → Data | index.html | app.py | `{{ stats.total }}` |
| Form → Backend | form.html | app.py | `request.form.get()` |
| Backend → DB | app.py | memos.db | `sqlite3.connect()` |
| Schema → DB | schema.sql | memos.db | `conn.executescript()` |
| CSS Override | style.css | Bootstrap | CSS cascade |
| JS DOM Access | main.js | HTML | `getElementById()` |

---

**This shows exactly how every file connects at the code level!** 🎯
