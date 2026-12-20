# Student Database Management System

A local portfolio project for managing student records, course enrollments, attendance, and assessment grades. It uses a normalized MySQL database and a Streamlit staff interface. All included records are fictional.

## Features

- Add and edit student records, courses, academic terms, and course enrollments.
- Record attendance by enrolled student and date. Saving a second entry for the same enrollment and date updates the existing entry.
- Create assessments and record scores. Saving a second score for the same student and assessment updates the existing score.
- View enrollment rosters, attendance rates for a selected date range, student grade summaries, and course summaries.
- Explore SQL examples using joins, grouping, subqueries, and `EXPLAIN`.

## Requirements

- Python 3.9 or newer
- MySQL 8.0.16 or newer (for enforced `CHECK` constraints)

## Setup

1. Create and activate a virtual environment, then install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create the schema and load the synthetic sample data. Run from the project root:

   ```bash
   mysql -u root -p < sql/schema.sql
   mysql -u root -p < sql/seed.sql
   ```

   The schema script creates the `student_management` database. Use a MySQL account with permission to create that database and its tables.

3. Configure the app connection:

   ```bash
   cp .env.example .env
   ```

   Set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` in `.env`. Keep `.env` local; it is excluded from version control.

4. Start the app:

   ```bash
   streamlit run app.py
   ```

## Database design

`students`, `courses`, and `academic_terms` hold the core records. `enrollments` connects a student to a course in a term. `attendance` stores one status per enrollment and date. `assessments` define course work and possible points; `assessment_scores` connect a score to both an assessment and a matching enrollment.

Primary keys identify each record. Foreign keys prevent orphaned data; composite foreign keys on scores also require the enrollment and assessment to belong to the same course and term. Unique constraints prevent duplicate student numbers, course codes, term names, enrollments, attendance entries, assessments, and scores. Indexes support roster, date, and course/term lookups. Check constraints validate term dates and positive possible points.

Scores are summarized as `total points earned / total points possible × 100`. A student with no recorded scores appears in the report with no grade percentage. Attendance treats `Present` and `Late` as attended; `Absent` and `Excused` are not counted as attended.

## SQL portfolio examples

Run `sql/reports.sql` in MySQL Workbench or the MySQL client to review the enrollment roster, attendance rates, grade summary, and subquery example. Its sample filters use the first seeded course and term IDs; change those IDs and date ranges for other records. The final statement uses `EXPLAIN` to inspect the optimizer's access plan. On MySQL 8.0.18 or newer, replace `EXPLAIN` with `EXPLAIN ANALYZE` to execute and measure the query.

The app's parameterized report queries are in `queries.py`; values are passed separately from SQL text.

## Verification

After schema setup, load the seed data and confirm that the app shows six students, three courses, and Fall 2026 enrollments. Use `sql/reports.sql` to inspect the sample reports and `EXPLAIN` output.

The optional MySQL integrity tests require the schema to be loaded and `DB_*` settings to point to a disposable development database. They create temporary records inside a transaction and roll them back:

```bash
pip install -r requirements-dev.txt
pytest -q
```

They check invalid foreign keys and duplicate enrollment, attendance, and score records. The app also validates required fields, email shape, term date order, and score bounds before saving.

## Project files

- `app.py`: Streamlit staff interface.
- `db.py`: short-lived MySQL connections and parameterized reads/writes.
- `queries.py`: enrollment and reporting queries.
- `sql/schema.sql`: database and table definitions.
- `sql/seed.sql`: synthetic sample data.
- `sql/reports.sql`: standalone reporting and query-plan examples.
