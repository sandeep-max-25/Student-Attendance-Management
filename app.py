from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
from datetime import date

app = Flask(__name__)
app.secret_key = 'attendance_secret_key'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'sandeep345'
app.config['MYSQL_DB'] = 'attendance_db'

mysql = MySQL(app)
# Login Page
@app.route('/login', methods=['GET', 'POST'])

def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Default Admin Credentials
        if username == 'admin' and password == 'admin123':

            session['logged_in'] = True

            return redirect('/')

        else:

            return render_template(
                'login.html',
                error='Invalid Username or Password'
            )

    return render_template('login.html')
# Logout
@app.route('/logout')

def logout():

    session.pop('logged_in', None)

    return redirect('/login')
# Home Page
@app.route('/')

def home():

    if 'logged_in' not in session:

        return redirect('/login')

    cur = mysql.connection.cursor()

    # Total Students
    cur.execute(
        "SELECT COUNT(*) FROM students"
    )

    total_students = cur.fetchone()[0]

    # Present Today
    cur.execute(
        """
        SELECT COUNT(*)

        FROM attendance

        WHERE status='Present'
        """
    )

    present_students = cur.fetchone()[0]

    # Absent Today
    cur.execute(
        """
        SELECT COUNT(*)

        FROM attendance

        WHERE status='Absent'
        """
    )

    absent_students = cur.fetchone()[0]

    cur.close()

    return render_template(
        'index.html',

        total_students=total_students,

        present_students=present_students,

        absent_students=absent_students
    )

# Add Student
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():

    if request.method == 'POST':

        name = request.form['name']
        branch = request.form['branch']
        year = request.form['year']

        cur = mysql.connection.cursor()

        cur.execute(
            """
            INSERT INTO students(name, branch, year)
            VALUES(%s, %s, %s)
            """,
            (name, branch, year)
        )

        mysql.connection.commit()

        cur.close()

        return redirect('/students')

    return render_template('add_student.html')

# View Students
@app.route('/students')
def students():

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM students")

    data = cur.fetchall()

    cur.close()

    return render_template(
        'students.html',
        students=data
    )
# Mark Attendance
@app.route('/mark_attendance', methods=['GET', 'POST'])
def mark_attendance():

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM students")

    students = cur.fetchall()

    if request.method == 'POST':

        attendance_date = date.today()

        for student in students:

            student_id = student[0]

            status = request.form.get(str(student_id))

            cur.execute(
                """
                INSERT INTO attendance
                (student_id, attendance_date, status)

                VALUES(%s, %s, %s)
                """,

                (student_id,
                 attendance_date,
                 status)
            )

        mysql.connection.commit()

        cur.close()

        return redirect('/attendance_report')

    return render_template(
        'mark_attendance.html',
        students=students
    )

# Attendance Report
@app.route('/attendance_report')
def attendance_report():


    cur = mysql.connection.cursor()

    cur.execute(
        """
        SELECT students.name,
               attendance.attendance_date,
               attendance.status

        FROM attendance

        JOIN students
        ON students.id = attendance.student_id
        """
    )

    report = cur.fetchall()

    cur.close()

    return render_template(
        'attendance_report.html',
        report=report
    )
# Delete Student
@app.route('/delete_student/<int:id>')
def delete_student(id):

    cur = mysql.connection.cursor()

    # Delete attendance records first
    cur.execute(
        "DELETE FROM attendance WHERE student_id=%s",
        (id,)
    )

    # Then delete student
    cur.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    mysql.connection.commit()

    cur.close()

    return redirect('/students')
# Edit Student
@app.route('/edit_student/<int:id>',
           methods=['GET', 'POST'])

def edit_student(id):

    cur = mysql.connection.cursor()

    if request.method == 'POST':

        name = request.form['name']
        branch = request.form['branch']
        year = request.form['year']

        cur.execute(
            """
            UPDATE students

            SET name=%s,
                branch=%s,
                year=%s

            WHERE id=%s
            """,

            (name, branch, year, id)
        )

        mysql.connection.commit()

        cur.close()

        return redirect('/students')

    cur.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    student = cur.fetchone()

    cur.close()

    return render_template(
        'edit_student.html',
        student=student
    )
if __name__ == '__main__':
    app.run(debug=True)