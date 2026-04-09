from flask import render_template, request, redirect
from db import get_connection
from datetime import date


def register_routes(app):

    # =========================
    # 🏠 DASHBOARD
    # =========================
    @app.route("/")
    def home():
        conn = get_connection()
        cursor = conn.cursor()

        # Student list
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()

        # Total students
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        # Total present (sum of present_count)
        cursor.execute("SELECT SUM(present_count) FROM attendance")
        result = cursor.fetchone()[0]
        total_present = result if result else 0

        # Semester 4 %
        cursor.execute("SELECT SUM(present_count) FROM attendance WHERE semester=4")
        present_4 = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM students WHERE semester=4")
        total_4 = cursor.fetchone()[0]

        sem4_percent = (present_4 / total_4 * 100) if total_4 > 0 else 0

        # Semester 6 %
        cursor.execute("SELECT SUM(present_count) FROM attendance WHERE semester=6")
        present_6 = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM students WHERE semester=6")
        total_6 = cursor.fetchone()[0]

        sem6_percent = (present_6 / total_6 * 100) if total_6 > 0 else 0

        conn.close()

        return render_template("index.html",
                               students=students,
                               total_students=total_students,
                               total_present=total_present,
                               sem4_percent=round(sem4_percent, 2),
                               sem6_percent=round(sem6_percent, 2))


    # =========================
    # ➕ ADD STUDENT
    # =========================
    @app.route("/add", methods=["GET", "POST"])
    def add_student():
        if request.method == "POST":
            data = request.form

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
            INSERT INTO students 
            (student_id, name, roll_number, mobile, email, semester, academic_year)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                data["student_id"],
                data["name"],
                data["roll"],
                data["mobile"],
                data["email"],
                int(data["semester"]),
                data["academic_year"]
            ))

            conn.commit()
            conn.close()

            return redirect("/")

        return render_template("add_student.html")


    # =========================
    # ✏️ EDIT STUDENT
    # =========================
    @app.route("/edit/<student_id>", methods=["GET", "POST"])
    def edit_student(student_id):
        conn = get_connection()
        cursor = conn.cursor()

        if request.method == "POST":
            data = request.form

            cursor.execute("""
            UPDATE students
            SET name=?, roll_number=?, mobile=?, email=?, semester=?, academic_year=?
            WHERE student_id=?
            """, (
                data["name"],
                data["roll"],
                data["mobile"],
                data["email"],
                int(data["semester"]),
                data["academic_year"],
                student_id
            ))

            conn.commit()
            conn.close()

            return redirect("/")

        cursor.execute("SELECT * FROM students WHERE student_id=?", (student_id,))
        student = cursor.fetchone()
        conn.close()

        return render_template("edit_student.html", student=student)


    # =========================
    # ❌ DELETE STUDENT
    # =========================
    @app.route("/delete/<student_id>")
    def delete_student(student_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM students WHERE student_id=?", (student_id,))
        cursor.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))

        conn.commit()
        conn.close()

        return redirect("/")


    # =========================
    # 🔍 SEARCH
    # =========================
    @app.route("/search", methods=["GET", "POST"])
    def search():
        results = []

        if request.method == "POST":
            keyword = request.form["keyword"]

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
            SELECT * FROM students
            WHERE student_id LIKE ?
               OR name LIKE ?
               OR academic_year LIKE ?
            """, (
                '%' + keyword + '%',
                '%' + keyword + '%',
                '%' + keyword + '%'
            ))

            results = cursor.fetchall()
            conn.close()

        return render_template("search.html", results=results)


    # =========================
    # 📊 ATTENDANCE ENTRY
    # =========================
    @app.route("/attendance", methods=["GET", "POST"])
    def attendance():
        if request.method == "POST":
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
            INSERT INTO attendance (semester, date, present_count)
            VALUES (?, ?, ?)
            """, (
                int(request.form["semester"]),
                request.form["date"],
                int(request.form["present"])
            ))

            conn.commit()
            conn.close()

            return redirect("/")

        return render_template("attendance.html", today=date.today())


    # =========================
    # 🔍 VIEW PREVIOUS ATTENDANCE
    # =========================
    @app.route("/view_attendance", methods=["GET", "POST"])
    def view_attendance():
        results = []

        if request.method == "POST":
            selected_date = request.form["date"]

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
            SELECT semester, present_count
            FROM attendance
            WHERE date=?
            """, (selected_date,))

            results = cursor.fetchall()
            conn.close()

        return render_template("view_attendance.html", results=results)