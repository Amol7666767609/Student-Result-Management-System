from flask import Flask, render_template, request, redirect, url_for, flash, abort
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "students.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key-before-deployment"
SUBJECT_COUNT = 5
MAX_MARKS = 100

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_number TEXT NOT NULL UNIQUE,
                student_name TEXT NOT NULL,
                course TEXT NOT NULL,
                semester INTEGER NOT NULL,
                subject1 TEXT NOT NULL, marks1 REAL NOT NULL,
                subject2 TEXT NOT NULL, marks2 REAL NOT NULL,
                subject3 TEXT NOT NULL, marks3 REAL NOT NULL,
                subject4 TEXT NOT NULL, marks4 REAL NOT NULL,
                subject5 TEXT NOT NULL, marks5 REAL NOT NULL,
                total REAL NOT NULL,
                percentage REAL NOT NULL,
                grade TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        count = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        if count == 0:
            subjects = [
                ("Python Programming", 86), ("Database Management", 78),
                ("Operating Systems", 82), ("Computer Networks", 74),
                ("Software Engineering", 90)
            ]
            total = sum(mark for _, mark in subjects)
            percentage = total / SUBJECT_COUNT
            grade, status = calculate_grade(percentage, [m for _, m in subjects])
            db.execute("""
                INSERT INTO students (
                    roll_number, student_name, course, semester,
                    subject1, marks1, subject2, marks2, subject3, marks3,
                    subject4, marks4, subject5, marks5, total, percentage, grade, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, ("CSE2026001", "Aarav Sharma", "B.Tech Computer Science", 5,
                  subjects[0][0], subjects[0][1], subjects[1][0], subjects[1][1],
                  subjects[2][0], subjects[2][1], subjects[3][0], subjects[3][1],
                  subjects[4][0], subjects[4][1], total, percentage, grade, status))
        db.commit()

def calculate_grade(percentage, marks):
    passed = all(mark >= 35 for mark in marks)
    if not passed:
        return "F", "Fail"
    if percentage >= 90: return "O", "Pass"
    if percentage >= 80: return "A+", "Pass"
    if percentage >= 70: return "A", "Pass"
    if percentage >= 60: return "B+", "Pass"
    if percentage >= 50: return "B", "Pass"
    if percentage >= 40: return "C", "Pass"
    return "D", "Pass"

def validate_form(form, current_id=None):
    errors = []
    roll = form.get("roll_number", "").strip()
    name = form.get("student_name", "").strip()
    course = form.get("course", "").strip()
    semester_raw = form.get("semester", "").strip()

    if not roll: errors.append("Roll number is required.")
    if not name: errors.append("Student name is required.")
    if not course: errors.append("Course / branch is required.")
    try:
        semester = int(semester_raw)
        if not 1 <= semester <= 12: raise ValueError
    except ValueError:
        semester = None
        errors.append("Semester must be a whole number between 1 and 12.")

    subjects, marks = [], []
    for i in range(1, SUBJECT_COUNT + 1):
        subject = form.get(f"subject{i}", "").strip()
        raw_mark = form.get(f"marks{i}", "").strip()
        if not subject: errors.append(f"Subject {i} name is required.")
        try:
            mark = float(raw_mark)
            if not 0 <= mark <= MAX_MARKS: raise ValueError
        except ValueError:
            mark = None
            errors.append(f"Subject {i} marks must be a number from 0 to 100.")
        subjects.append(subject)
        marks.append(mark)

    if roll:
        with get_db() as db:
            query = "SELECT id FROM students WHERE roll_number = ?"
            params = [roll]
            if current_id is not None:
                query += " AND id != ?"
                params.append(current_id)
            if db.execute(query, params).fetchone():
                errors.append("That roll number already exists.")

    if errors:
        return None, errors

    total = round(sum(marks), 2)
    percentage = round(total / SUBJECT_COUNT, 2)
    grade, status = calculate_grade(percentage, marks)
    data = {
        "roll_number": roll, "student_name": name, "course": course,
        "semester": semester, "total": total, "percentage": percentage,
        "grade": grade, "status": status
    }
    for i in range(SUBJECT_COUNT):
        data[f"subject{i+1}"] = subjects[i]
        data[f"marks{i+1}"] = marks[i]
    return data, []

def save_student(data, student_id=None):
    fields = ["roll_number", "student_name", "course", "semester"]
    for i in range(1, SUBJECT_COUNT + 1):
        fields.extend([f"subject{i}", f"marks{i}"])
    fields.extend(["total", "percentage", "grade", "status"])
    values = [data[field] for field in fields]
    with get_db() as db:
        if student_id is None:
            placeholders = ", ".join(["?"] * len(fields))
            db.execute(f"INSERT INTO students ({', '.join(fields)}) VALUES ({placeholders})", values)
        else:
            assignments = ", ".join(f"{field} = ?" for field in fields)
            db.execute(f"UPDATE students SET {assignments} WHERE id = ?", values + [student_id])
        db.commit()

@app.route("/")
def index():
    with get_db() as db:
        students = db.execute("SELECT * FROM students ORDER BY created_at DESC, id DESC").fetchall()
        stats = {
            "total": len(students),
            "passed": sum(s["status"] == "Pass" for s in students),
            "failed": sum(s["status"] == "Fail" for s in students),
            "average": round(sum(s["percentage"] for s in students) / len(students), 2) if students else 0
        }
    return render_template("index.html", students=students, stats=stats)

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data, errors = validate_form(request.form)
        if errors:
            for error in errors: flash(error, "danger")
            return render_template("add_student.html", form=request.form)
        try:
            save_student(data)
            flash("Student result added successfully.", "success")
            return redirect(url_for("index"))
        except sqlite3.IntegrityError:
            flash("A student with that roll number already exists.", "danger")
    return render_template("add_student.html", form={})

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    with get_db() as db:
        student = db.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if student is None: abort(404)
    if request.method == "POST":
        data, errors = validate_form(request.form, current_id=student_id)
        if errors:
            for error in errors: flash(error, "danger")
            return render_template("edit_student.html", student=student, form=request.form)
        save_student(data, student_id)
        flash("Student record updated successfully.", "success")
        return redirect(url_for("result_card", student_id=student_id))
    return render_template("edit_student.html", student=student, form=dict(student))

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db() as db:
        cursor = db.execute("DELETE FROM students WHERE id = ?", (student_id,))
        db.commit()
    if cursor.rowcount:
        flash("Student record deleted.", "success")
    else:
        flash("Student record was not found.", "warning")
    return redirect(url_for("index"))

@app.route("/search", methods=["GET", "POST"])
def search_result():
    student = None
    searched = False
    roll_number = ""
    if request.method == "POST":
        roll_number = request.form.get("roll_number", "").strip()
        searched = True
        if roll_number:
            with get_db() as db:
                student = db.execute(
                    "SELECT * FROM students WHERE roll_number = ? COLLATE NOCASE",
                    (roll_number,)
                ).fetchone()
        if not roll_number:
            flash("Enter a roll number to search.", "warning")
        elif student is None:
            flash("No student found with that roll number.", "warning")
    return render_template("search_result.html", student=student, searched=searched, roll_number=roll_number)

@app.route("/result/<int:student_id>")
def result_card(student_id):
    with get_db() as db:
        student = db.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if student is None: abort(404)
    return render_template("result_card.html", student=student)

@app.route("/about")
def about():
    return render_template("about.html")

@app.errorhandler(404)
def not_found(_error):
    return render_template("base.html", error_message="The requested page or student record was not found."), 404

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
