-- Business Memo Management System Database Schema
-- SQLite compatible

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

CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    head TEXT,
    email TEXT
);

CREATE TABLE IF NOT EXISTS memo_recipients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memo_id INTEGER NOT NULL,
    department_id INTEGER NOT NULL,
    FOREIGN KEY (memo_id) REFERENCES memos(id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

-- Seed departments
INSERT OR IGNORE INTO departments (name, head, email) VALUES
    ('Sales', 'John Carter', 'sales@acme.com'),
    ('Marketing', 'Sara Lee', 'marketing@acme.com'),
    ('Operations', 'Mike Ross', 'operations@acme.com'),
    ('Customer Success', 'Anna Bell', 'cs@acme.com'),
    ('Finance', 'Tom Hardy', 'finance@acme.com'),
    ('Engineering', 'Nina Patel', 'engineering@acme.com');

-- Seed sample memos
INSERT OR IGNORE INTO memos (title, to_field, from_field, date, re_field, body, priority, status) VALUES
    (
        'Q1 2026 Strategy',
        'All Department Managers',
        'Jane Smith, COO',
        '2026-02-16',
        'Q1 2026 Strategic Initiatives and Performance Review',
        'This memo outlines our strategic priorities for Q1 2026 and provides a comprehensive review of our current operational status. Key highlights include revenue growth targets, process optimization efforts, and enhanced customer engagement strategies.',
        'high',
        'sent'
    ),
    (
        'Remote Work Policy Update',
        'All Staff',
        'HR Department',
        '2026-02-10',
        'Updated Remote Work Guidelines Effective March 1',
        'We are pleased to announce updates to our remote work policy effective March 1, 2026. All employees may now work remotely up to 3 days per week with manager approval. Please review the attached guidelines.',
        'normal',
        'sent'
    ),
    (
        'Office Renovation Notice',
        'Floor 3 Employees',
        'Facilities Management',
        '2026-02-12',
        'Temporary Office Relocation During Renovation',
        'Please be advised that floor 3 will undergo renovation from March 10 to April 5. Affected employees will be temporarily relocated to floor 2. Detailed seating assignments will follow.',
        'urgent',
        'draft'
    );
