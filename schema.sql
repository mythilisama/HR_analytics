-- HR Analytics database schema (SQLite)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS departments (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL UNIQUE,
    location TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS employees (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    role          TEXT NOT NULL,
    salary        REAL NOT NULL CHECK (salary > 0),
    hire_date     TEXT NOT NULL,                  -- YYYY-MM-DD
    department_id INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS audit_log (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id   INTEGER,
    employee_name TEXT,
    action        TEXT NOT NULL,
    details       TEXT,
    logged_at     TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- Indexes speed up joins, filters and sorting
CREATE INDEX IF NOT EXISTS idx_employees_department ON employees(department_id);
CREATE INDEX IF NOT EXISTS idx_employees_salary     ON employees(salary);

-- View: department level statistics
CREATE VIEW IF NOT EXISTS v_department_stats AS
SELECT d.id,
       d.name,
       d.location,
       COUNT(e.id)                         AS headcount,
       COALESCE(ROUND(AVG(e.salary), 2), 0) AS avg_salary,
       COALESCE(MAX(e.salary), 0)          AS max_salary,
       COALESCE(SUM(e.salary), 0)          AS payroll
FROM departments d
LEFT JOIN employees e ON e.department_id = d.id
GROUP BY d.id;

-- Triggers: automatic audit trail
CREATE TRIGGER IF NOT EXISTS trg_employee_hired
AFTER INSERT ON employees
BEGIN
    INSERT INTO audit_log (employee_id, employee_name, action, details)
    VALUES (NEW.id, NEW.name, 'HIRED', 'Starting salary ' || NEW.salary);
END;

CREATE TRIGGER IF NOT EXISTS trg_salary_changed
AFTER UPDATE OF salary ON employees
WHEN OLD.salary <> NEW.salary
BEGIN
    INSERT INTO audit_log (employee_id, employee_name, action, details)
    VALUES (NEW.id, NEW.name, 'SALARY CHANGE', 'From ' || OLD.salary || ' to ' || NEW.salary);
END;

CREATE TRIGGER IF NOT EXISTS trg_employee_removed
AFTER DELETE ON employees
BEGIN
    INSERT INTO audit_log (employee_id, employee_name, action, details)
    VALUES (OLD.id, OLD.name, 'REMOVED', 'Last salary ' || OLD.salary);
END;