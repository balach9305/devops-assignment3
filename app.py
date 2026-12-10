import os

import psycopg
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)


def connect_db():
    return psycopg.connect(
        host=os.environ.get("DB_HOST", "student-db"),
        dbname="students",
        user="studentuser",
        password=os.environ["DB_PASSWORD"]
    )


@app.route("/health")
def health():
    with connect_db() as conn:
        conn.execute("SELECT 1")
    return "OK"


@app.route("/", methods=["GET", "POST"])
def index():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL
            )
        """)

        if request.method == "POST":
            name = request.form.get("name", "").strip()

            if 0 < len(name) <= 100:
                conn.execute(
                    "INSERT INTO students (name) VALUES (%s)",
                    (name,)
                )
                conn.commit()

            return redirect("/")

        students = conn.execute(
            "SELECT name FROM students ORDER BY id"
        ).fetchall()

    return render_template_string("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Student Management System</title>
            <style>
                body {
                    font-family: Arial;
                    background: #eef2f7;
                    padding: 50px;
                }
                .card {
                    max-width: 600px;
                    margin: auto;
                    background: white;
                    padding: 30px;
                    border-radius: 12px;
                }
                input, button {
                    padding: 12px;
                }
                button {
                    background: #2563eb;
                    color: white;
                    border: none;
                }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>Student Management System</h1>
                <form method="POST">
                    <input id="name" name="name"
                           placeholder="Student Name"
                           required maxlength="100">
                    <button id="add" type="submit">
                        Add Student
                    </button>
                </form>

                <h2>Student Records</h2>
                <ul id="students">
                    {% for student in students %}
                        <li>{{ student[0] }}</li>
                    {% endfor %}
                </ul>
            </div>
        </body>
        </html>
    """, students=students)
