from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'memo-secret-key-2026'

DATABASE = os.path.join(app.instance_path, 'memos.db')

def get_db():
    os.makedirs(app.instance_path, exist_ok=True)
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    os.makedirs(app.instance_path, exist_ok=True)
    with get_db() as conn:
        with open(os.path.join(os.path.dirname(__file__), 'schema.sql'), 'r') as f:
            conn.executescript(f.read())

# ─── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    db = get_db()
    stats = {
        'total':    db.execute("SELECT COUNT(*) FROM memos").fetchone()[0],
        'sent':     db.execute("SELECT COUNT(*) FROM memos WHERE status='sent'").fetchone()[0],
        'draft':    db.execute("SELECT COUNT(*) FROM memos WHERE status='draft'").fetchone()[0],
        'urgent':   db.execute("SELECT COUNT(*) FROM memos WHERE priority='urgent'").fetchone()[0],
    }
    recent = db.execute(
        "SELECT * FROM memos ORDER BY created_at DESC LIMIT 5"
    ).fetchall()
    db.close()
    return render_template('index.html', stats=stats, recent=recent)

@app.route('/memos')
def memos():
    db = get_db()
    status_filter   = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    search          = request.args.get('search', '')

    query  = "SELECT * FROM memos WHERE 1=1"
    params = []
    if status_filter:
        query += " AND status = ?"; params.append(status_filter)
    if priority_filter:
        query += " AND priority = ?"; params.append(priority_filter)
    if search:
        query += " AND (title LIKE ? OR to_field LIKE ? OR re_field LIKE ?)"
        params += [f'%{search}%', f'%{search}%', f'%{search}%']
    query += " ORDER BY created_at DESC"

    all_memos = db.execute(query, params).fetchall()
    db.close()
    return render_template('memos.html', memos=all_memos,
                           status_filter=status_filter,
                           priority_filter=priority_filter, search=search)

@app.route('/memos/new', methods=['GET', 'POST'])
def new_memo():
    db = get_db()
    departments = db.execute("SELECT * FROM departments ORDER BY name").fetchall()

    if request.method == 'POST':
        title    = request.form.get('title', '').strip()
        to_field = request.form.get('to_field', '').strip()
        from_f   = request.form.get('from_field', '').strip()
        date     = request.form.get('date', datetime.today().strftime('%Y-%m-%d'))
        re_field = request.form.get('re_field', '').strip()
        body     = request.form.get('body', '').strip()
        priority = request.form.get('priority', 'normal')
        status   = request.form.get('status', 'draft')

        if not all([title, to_field, from_f, date, re_field, body]):
            flash('All fields are required.', 'danger')
            db.close()
            return render_template('form.html', memo=request.form,
                                   departments=departments, action='new')

        cur = db.execute(
            "INSERT INTO memos (title, to_field, from_field, date, re_field, body, priority, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (title, to_field, from_f, date, re_field, body, priority, status)
        )
        db.commit()
        flash('Memo created successfully!', 'success')
        db.close()
        return redirect(url_for('view_memo', memo_id=cur.lastrowid))

    db.close()
    return render_template('form.html', memo=None, departments=departments, action='new')

@app.route('/memos/<int:memo_id>')
def view_memo(memo_id):
    db = get_db()
    memo = db.execute("SELECT * FROM memos WHERE id = ?", (memo_id,)).fetchone()
    db.close()
    if not memo:
        flash('Memo not found.', 'danger')
        return redirect(url_for('memos'))
    return render_template('view.html', memo=memo)

@app.route('/memos/<int:memo_id>/edit', methods=['GET', 'POST'])
def edit_memo(memo_id):
    db = get_db()
    memo        = db.execute("SELECT * FROM memos WHERE id = ?", (memo_id,)).fetchone()
    departments = db.execute("SELECT * FROM departments ORDER BY name").fetchall()

    if not memo:
        flash('Memo not found.', 'danger')
        db.close()
        return redirect(url_for('memos'))

    if request.method == 'POST':
        title    = request.form.get('title', '').strip()
        to_field = request.form.get('to_field', '').strip()
        from_f   = request.form.get('from_field', '').strip()
        date     = request.form.get('date', '')
        re_field = request.form.get('re_field', '').strip()
        body     = request.form.get('body', '').strip()
        priority = request.form.get('priority', 'normal')
        status   = request.form.get('status', 'draft')

        db.execute(
            "UPDATE memos SET title=?, to_field=?, from_field=?, date=?, re_field=?, "
            "body=?, priority=?, status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (title, to_field, from_f, date, re_field, body, priority, status, memo_id)
        )
        db.commit()
        flash('Memo updated successfully!', 'success')
        db.close()
        return redirect(url_for('view_memo', memo_id=memo_id))

    db.close()
    return render_template('form.html', memo=memo, departments=departments, action='edit')

@app.route('/memos/<int:memo_id>/delete', methods=['POST'])
def delete_memo(memo_id):
    db = get_db()
    db.execute("DELETE FROM memos WHERE id = ?", (memo_id,))
    db.commit()
    db.close()
    flash('Memo deleted.', 'info')
    return redirect(url_for('memos'))

@app.route('/departments')
def departments():
    db = get_db()
    depts = db.execute(
        "SELECT d.*, COUNT(m.id) as memo_count "
        "FROM departments d LEFT JOIN memo_recipients mr ON d.id = mr.department_id "
        "LEFT JOIN memos m ON mr.memo_id = m.id GROUP BY d.id ORDER BY d.name"
    ).fetchall()
    db.close()
    return render_template('departments.html', departments=depts)

# ─── API ───────────────────────────────────────────────────────────────────────

@app.route('/api/memos')
def api_memos():
    db = get_db()
    rows = db.execute("SELECT * FROM memos ORDER BY created_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/stats')
def api_stats():
    db = get_db()
    stats = {
        'total':    db.execute("SELECT COUNT(*) FROM memos").fetchone()[0],
        'sent':     db.execute("SELECT COUNT(*) FROM memos WHERE status='sent'").fetchone()[0],
        'draft':    db.execute("SELECT COUNT(*) FROM memos WHERE status='draft'").fetchone()[0],
        'urgent':   db.execute("SELECT COUNT(*) FROM memos WHERE priority='urgent'").fetchone()[0],
        'archived': db.execute("SELECT COUNT(*) FROM memos WHERE status='archived'").fetchone()[0],
    }
    db.close()
    return jsonify(stats)

# ─── Init ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    print("✅ Database initialized")
    print("🚀 Starting server at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
