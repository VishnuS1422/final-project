# 📄 MemoDesk — Business Memo Management System

A full-stack web app for composing, managing, and tracking internal business memos.

---

## 🗂️ Project Structure

```
memo_fullstack/
├── app.py                  ← Flask backend (routes + API)
├── schema.sql              ← SQLite database schema + seed data
├── requirements.txt        ← Python dependencies
├── templates/
│   ├── base.html           ← Base layout (sidebar, topbar)
│   ├── index.html          ← Dashboard
│   ├── memos.html          ← Memo list with filters
│   ├── form.html           ← Create / Edit memo form
│   ├── view.html           ← Memo detail (memo paper view)
│   └── departments.html    ← Departments list
└── static/
    ├── css/style.css       ← Custom CSS (DM Serif + DM Sans)
    └── js/main.js          ← Sidebar toggle, validation, animations
```

---

## ⚙️ Setup & Run

### 1. Install Python (3.9+)
Download from https://python.org

### 2. Install Flask
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

The database (`instance/memos.db`) is created automatically on first run with sample data.

---

## 🔧 Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Frontend   | HTML5, CSS3, JavaScript (ES6)       |
| UI Framework | Bootstrap 5.3                     |
| Icons      | Bootstrap Icons 1.11                |
| Fonts      | Google Fonts (DM Serif + DM Sans)   |
| Backend    | Python 3 + Flask                    |
| Database   | SQLite (via Python sqlite3)         |
| Templating | Jinja2                              |

---

## ✨ Features

- **Dashboard** with animated stat counters and recent memos
- **Create / Edit / Delete** memos with full form validation
- **Filter & Search** memos by status, priority, and keyword
- **Memo Paper View** — a styled printable memo document
- **Departments** listing with memo count
- **REST API** endpoints: `GET /api/memos`, `GET /api/stats`
- Responsive sidebar layout (collapsible on mobile)
- Priority badges: Low / Normal / High / Urgent
- Status badges: Draft / Sent / Archived

---

## 🗄️ Database Tables

- `memos` — memo records
- `departments` — department directory
- `memo_recipients` — many-to-many memo ↔ department

---

## 📡 API Endpoints

| Method | URL           | Description          |
|--------|---------------|----------------------|
| GET    | `/api/memos`  | All memos as JSON    |
| GET    | `/api/stats`  | Count stats as JSON  |
