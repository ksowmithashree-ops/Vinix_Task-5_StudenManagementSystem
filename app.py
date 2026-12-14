"""Student Management System - Flask + SQLite"""
import os
import re
import sqlite3
from datetime import date

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "students.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-in-production")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SORT_COLUMNS = {
    "name": "name",
    "course": "course",
    "grade": "grade",
    "date": "enrollment_date",
}


# ---------- Database ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute(
        """CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            course TEXT NOT NULL,
            grade REAL NOT NULL,
            enrollment_date TEXT NOT NULL
        )"""
    )
    if db.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO students (name,email,course,grade,enrollment_date) VALUES (?,?,?,?,?)",
            [
                ("Aarav Sharma", "aarav@example.com", "Computer Science", 88.5, "2026-01-12"),
                ("Priya Patel", "priya@example.com", "Data Science", 92.0, "2026-01-15"),
                ("Rohan Mehta", "rohan@example.com", "Web Development", 76.0, "2026-02-03"),
                ("Sneha Reddy", "sneha@example.com", "Computer Science", 81.5, "2026-02-10"),
            ],
        )
    db.commit()
    db.close()


# ---------- Validation ----------
def validate(form, student_id=None):
    data = {
        "name": form.get("name", "").strip(),
        "email": form.get("email", "").strip().lower(),
        "course": form.get("course", "").strip(),
        "grade": form.get("grade", "").strip(),
        "enrollment_date": form.get("enrollment_date", "").strip(),
    }
    errors = []
    if len(data["name"]) < 2:
        errors.append("Name must be at least 2 characters.")
    if not EMAIL_RE.match(data["email"]):
        errors.append("Enter a valid email address.")
    if not data["course"]:
        errors.append("Course is required.")
    try:
        grade = float(data["grade"])
        if not 0 <= grade <= 100:
            raise ValueError
        data["grade"] = grade
    except ValueError:
        errors.append("Grade must be a number between 0 and 100.")
    try:
        date.fromisoformat(data["enrollment_date"])
    except ValueError:
        errors.append("Enter a valid enrollment date.")

    if not errors:
        row = get_db().execute(
            "SELECT id FROM students WHERE email = ? AND id IS NOT ?",
            (data["email"], student_id),
        ).fetchone()
        if row:
            errors.append("A student with this email already exists.")
    return data, errors


# ---------- Routes ----------
@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    course = request.args.get("course", "").strip()
    sort = request.args.get("sort", "name")
    order = "DESC" if request.args.get("order") == "desc" else "ASC"
    sort_col = SORT_COLUMNS.get(sort, "name")

    sql = "SELECT * FROM students WHERE 1=1"
    params = []
    if q:
        sql += " AND (name LIKE ? OR email LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    if course:
        sql += " AND course = ?"
        params.append(course)
    sql += f" ORDER BY {sort_col} {order}"

    db = get_db()
    students = db.execute(sql, params).fetchall()
    courses = [r[0] for r in db.execute("SELECT DISTINCT course FROM students ORDER BY course")]
    stats = db.execute(
        "SELECT COUNT(*) AS total, COALESCE(AVG(grade),0) AS avg, "
        "COALESCE(MAX(grade),0) AS top, COUNT(DISTINCT course) AS courses FROM students"
    ).fetchone()
    return render_template(
        "index.html", students=students, courses=courses, stats=stats,
        q=q, course=course, sort=sort, order=order.lower(),
    )


@app.route("/add", methods=["GET", "POST"])
def add_student():
    data = {"enrollment_date": date.today().isoformat()}
    if request.method == "POST":
        data, errors = validate(request.form)
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            db = get_db()
            db.execute(
                "INSERT INTO students (name,email,course,grade,enrollment_date) VALUES (?,?,?,?,?)",
                (data["name"], data["email"], data["course"], data["grade"], data["enrollment_date"]),
            )
            db.commit()
            flash("Student added successfully.", "success")
            return redirect(url_for("index"))
    return render_template("form.html", student=data, title="Add Student")


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    db = get_db()
    student = db.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("index"))
    if request.method == "POST":
        data, errors = validate(request.form, student_id)
        if errors:
            for e in errors:
                flash(e, "error")
            student = data
        else:
            db.execute(
                "UPDATE students SET name=?, email=?, course=?, grade=?, enrollment_date=? WHERE id=?",
                (data["name"], data["email"], data["course"], data["grade"],
                 data["enrollment_date"], student_id),
            )
            db.commit()
            flash("Student updated successfully.", "success")
            return redirect(url_for("index"))
    return render_template("form.html", student=student, title="Edit Student")


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    db = get_db()
    db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    db.commit()
    flash("Student deleted.", "success")
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
