# HR_analytics
# HR Analytics (Flask + SQL)

A web app to manage employees and view HR reports. The SQL does the main work, and Flask and HTML show the results.

## Features
- Dashboard with payroll and department reports (each shows its SQL query)
- Add, edit, delete, search and sort employees
- Audit log filled automatically by SQL triggers

## SQL used
JOIN, GROUP BY, aggregates, view, window function (`RANK() OVER`), CTE, indexes, foreign keys, triggers, parameterised queries

## Tech
Python, Flask, SQLite, HTML, CSS

## Run
```
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 (on Windows, use `py` instead of `python` if needed).

## Author
Sama Mythili
