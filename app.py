from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "mysecretkey"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="marks_management"
)

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cursor = db.cursor()

        cursor.execute("""
            SELECT * FROM faculty
            WHERE username=%s AND password=%s
        """, (username, password))

        user = cursor.fetchone()

        if user:
            session['user'] = username
            return redirect('/')

        return render_template("login.html", error="Invalid Username or Password")

    return render_template("login.html")


# ---------------- HOME PAGE ----------------
@app.route('/')
def home():

    if 'user' not in session:
        return redirect('/login')

    cursor = db.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    return render_template("index.html", students=students)


# ---------------- ADD STUDENT ----------------
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():

    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':

        roll_no = request.form['roll_no']
        name = request.form['name']
        department = request.form['department']
        semester = request.form['semester']
        year = request.form['year']

        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO students
            (roll_no, name, department, semester, year)
            VALUES (%s, %s, %s, %s, %s)
        """, (roll_no, name, department, semester, year))

        db.commit()

        return redirect('/')

    return render_template("add_student.html")


# ---------------- ADD MARKS ----------------
@app.route('/add_marks', methods=['GET', 'POST'])
def add_marks():

    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':

        student_id = request.form['student_id']
        subject = request.form['subject']
        marks = request.form['marks']

        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO marks
            (student_id, subject, marks)
            VALUES (%s, %s, %s)
        """, (student_id, marks, subject))

        db.commit()

        return redirect('/')

    return render_template("add_marks.html")


# ---------------- RESULTS ----------------
@app.route('/results')
def results():

    if 'user' not in session:
        return redirect('/login')

    cursor = db.cursor()

    cursor.execute("""
        SELECT
            s.name,
            s.roll_no,
            SUM(m.marks) AS total_marks
        FROM students s
        JOIN marks m
        ON s.id = m.student_id
        GROUP BY s.id
    """)

    data = cursor.fetchall()

    results = []

    for row in data:

        name = row[0]
        roll_no = row[1]
        total = row[2]

        percentage = round((total / 300) * 100, 2)

        # Grade Calculation
        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        else:
            grade = "F"

        # Pass / Fail
        if percentage >= 40:
            status = "PASS"
        else:
            status = "FAIL"

        results.append((name, roll_no, total, percentage, grade, status))

    return render_template("result.html", results=results)


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')


# ---------------- RUN APP ----------------
print(app.url_map)

if __name__ == "__main__":
    app.run(debug=True)