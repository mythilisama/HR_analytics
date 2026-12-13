"""
HR Analytics - a web application built around SQL (SQLite) with Flask.
SQL concepts used: JOIN, GROUP BY, aggregates, subquery, CTE, window function (RANK),
views, indexes, triggers, foreign keys, constraints, parameterised queries.
"""
import os
import re
import sqlite3
from datetime import datetime

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "hr.db")

app = Flask(__name__)
app.secret_key = "change-this-secret-key"


# ---------------------------------------------------------------- database helpers
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_FILE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def read_file(name):
    with open(os.path.join(BASE_DIR, name), "r", encoding="utf-8") as f:
        return f.read()


def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.executescript(read_file("schema.sql"))
    if conn.execute("SELECT COUNT(*) FROM departments").fetchone()[0] == 0:
        conn.executescript(read_file("seed.sql"))
        conn.execute("DELETE FROM audit_log")   # do not log the demo data
    conn.commit()
    conn.close()


@app.template_filter("money")
def money(value):
    return "₹{:,.0f}".format(value or 0)


# ---------------------------------------------------------------- dashboard queries
KPI_SQL = """
SELECT COUNT(*)                AS total,
       SUM(salary)             AS payroll,
       ROUND(AVG(salary), 0)   AS avg_salary,
       MAX(salary)             AS top_salary
FROM employees
"""

DASHBOARD_SECTIONS = [
    {
        "title": "Department overview",
        "note": "VIEW + LEFT JOIN + GROUP BY + COUNT / AVG / MAX / SUM",
        "sql": "SELECT * FROM v_department_stats ORDER BY headcount DESC",
        "columns": [("name", "Department", None), ("location", "Location", None),
                    ("headcount", "Employees", None), ("avg_salary", "Avg salary", "money"),
                    ("max_salary", "Highest", "money"), ("payroll", "Payroll", "money")],
        "bar": "headcount",
    },
    {
        "title": "Highest paid in each department",
        "note": "Window function: RANK() OVER (PARTITION BY ...)",
        "sql": """SELECT department, name, role, salary
FROM (
    SELECT d.name AS department, e.name, e.role, e.salary,
           RANK() OVER (PARTITION BY d.id ORDER BY e.salary DESC) AS rnk
    FROM employees e
    JOIN departments d ON d.id = e.department_id
)
WHERE rnk = 1
ORDER BY salary DESC""",
        "columns": [("department", "Department", None), ("name", "Employee", None),
                    ("role", "Role", None), ("salary", "Salary", "money")],
    },
    {
        "title": "Paid above their department average",
        "note": "CTE (WITH) + JOIN + comparison against an aggregate",
        "sql": """WITH dept_avg AS (
    SELECT department_id, AVG(salary) AS avg_sal
    FROM employees
    GROUP BY department_id
)
SELECT e.name, d.name AS department, e.salary, ROUND(a.avg_sal, 0) AS dept_avg
FROM employees e
JOIN dept_avg a    ON a.department_id = e.department_id
JOIN departments d ON d.id = e.department_id
WHERE e.salary > a.avg_sal
ORDER BY e.salary DESC
LIMIT 6""",
        "columns": [("name", "Employee", None), ("department", "Department", None),
                    ("salary", "Salary", "money"), ("dept_avg", "Dept average", "money")],
    },
    {
        "title": "Hiring trend by year",
        "note": "strftime() + GROUP BY + COUNT",
        "sql": """SELECT strftime('%Y', hire_date) AS year, COUNT(*) AS hires
FROM employees
GROUP BY year
ORDER BY year""",
        "columns": [("year", "Year", None), ("hires", "Hires", None)],
        "bar": "hires",
    },
]


@app.route("/")
def dashboard():
    db = get_db()
    kpi = db.execute(KPI_SQL).fetchone()
    sections = []
    for sec in DASHBOARD_SECTIONS:
        rows = db.execute(sec["sql"]).fetchall()
        bar_max = max([r[sec["bar"]] for r in rows], default=1) if sec.get("bar") else 1
        sections.append({**sec, "rows": rows, "bar_max": bar_max or 1})
    return render_template("dashboard.html", kpi=kpi, kpi_sql=KPI_SQL, sections=sections)


# ---------------------------------------------------------------- employees (CRUD)
SORTS = {
    "name": "e.name ASC",
    "salary_desc": "e.salary DESC",
    "salary_asc": "e.salary ASC",
    "newest": "e.hire_date DESC",
}


@app.route("/employees")
def employees():
    db = get_db()
    q = request.args.get("q", "").strip()
    dept = request.args.get("dept", "")
    sort = request.args.get("sort", "name")

    sql = """SELECT e.id, e.name, e.email, e.role, e.salary, e.hire_date, d.name AS department
             FROM employees e
             JOIN departments d ON d.id = e.department_id
             WHERE 1 = 1"""
    params = []
    if q:
        sql += " AND (e.name LIKE ? OR e.role LIKE ? OR e.email LIKE ?)"
        params += [f"%{q}%"] * 3
    if dept.isdigit():
        sql += " AND e.department_id = ?"
        params.append(int(dept))
    sql += " ORDER BY " + SORTS.get(sort, SORTS["name"])    # whitelist, never user text

    rows = db.execute(sql, params).fetchall()
    depts = db.execute("SELECT id, name FROM departments ORDER BY name").fetchall()
    return render_template("employees.html", rows=rows, depts=depts, q=q, dept=dept, sort=sort)


def validate(form, db):
    data = {k: form.get(k, "").strip() for k in
            ("name", "email", "role", "salary", "hire_date", "department_id")}
    errors = []
    if len(data["name"]) < 2:
        errors.append("Name must be at least 2 characters.")
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", data["email"]):
        errors.append("Enter a valid email address.")
    if len(data["role"]) < 2:
        errors.append("Role is required.")
    try:
        if float(data["salary"]) <= 0:
            raise ValueError
    except ValueError:
        errors.append("Salary must be a number greater than 0.")
    try:
        datetime.strptime(data["hire_date"], "%Y-%m-%d")
    except ValueError:
        errors.append("Hire date must be a valid date.")
    exists = data["department_id"].isdigit() and db.execute(
        "SELECT 1 FROM departments WHERE id = ?", (int(data["department_id"]),)).fetchone()
    if not exists:
        errors.append("Choose a valid department.")
    return data, errors


def save_employee(db, data, emp_id=None):
    """Returns an error message, or None when saved."""
    values = (data["name"], data["email"], data["role"], float(data["salary"]),
              data["hire_date"], int(data["department_id"]))
    try:
        if emp_id is None:
            db.execute("""INSERT INTO employees (name, email, role, salary, hire_date, department_id)
                          VALUES (?, ?, ?, ?, ?, ?)""", values)
        else:
            db.execute("""UPDATE employees
                          SET name = ?, email = ?, role = ?, salary = ?, hire_date = ?, department_id = ?
                          WHERE id = ?""", values + (emp_id,))
        db.commit()
    except sqlite3.IntegrityError:
        return "That email already belongs to another employee."
    return None


@app.route("/employees/add", methods=["GET", "POST"])
def add_employee():
    db = get_db()
    depts = db.execute("SELECT id, name FROM departments ORDER BY name").fetchall()
    emp = {"hire_date": datetime.today().strftime("%Y-%m-%d")}
    if request.method == "POST":
        emp, errors = validate(request.form, db)
        if not errors:
            err = save_employee(db, emp)
            if err is None:
                flash("Employee added.", "ok")
                return redirect(url_for("employees"))
            errors.append(err)
        for e in errors:
            flash(e, "error")
    return render_template("form.html", emp=emp, depts=depts, title="Add employee")


@app.route("/employees/<int:emp_id>/edit", methods=["GET", "POST"])
def edit_employee(emp_id):
    db = get_db()
    emp = db.execute("SELECT * FROM employees WHERE id = ?", (emp_id,)).fetchone()
    if emp is None:
        flash("Employee not found.", "error")
        return redirect(url_for("employees"))
    depts = db.execute("SELECT id, name FROM departments ORDER BY name").fetchall()
    if request.method == "POST":
        emp, errors = validate(request.form, db)
        if not errors:
            err = save_employee(db, emp, emp_id)
            if err is None:
                flash("Employee updated.", "ok")
                return redirect(url_for("employees"))
            errors.append(err)
        for e in errors:
            flash(e, "error")
    return render_template("form.html", emp=emp, depts=depts, title="Edit employee")


@app.route("/employees/<int:emp_id>/delete", methods=["POST"])
def delete_employee(emp_id):
    db = get_db()
    cur = db.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
    db.commit()
    flash("Employee removed." if cur.rowcount else "Employee not found.", "ok" if cur.rowcount else "error")
    return redirect(url_for("employees"))


@app.route("/audit")
def audit():
    rows = get_db().execute(
        "SELECT * FROM audit_log ORDER BY id DESC LIMIT 50").fetchall()
    return render_template("audit.html", rows=rows)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)