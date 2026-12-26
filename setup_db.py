"""Day 1: create a sample college database and run three queries on it.

Run with:  python setup_db.py
Needs only Python. All names and marks are made up.
"""
import random
import sqlite3

random.seed(42)  # same data every time, so your test answers never change

FIRST_NAMES = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Isha", "Arjun", "Nisha"]
LAST_NAMES = ["Sharma", "Rao", "Nair", "Gupta", "Shetty", "Das"]
DEPARTMENTS = ["Computer Science", "Electronics", "Mechanical"]
COURSES = [  # (course name, department id)
    ("Databases", 1), ("Operating Systems", 1),
    ("Digital Circuits", 2), ("Signals", 2),
    ("Thermodynamics", 3), ("Machine Design", 3),
]

conn = sqlite3.connect("college.db")
conn.execute("PRAGMA foreign_keys = ON")

# 1. Create the tables (old ones are removed so you can re-run this safely)
conn.executescript("""
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS departments;

CREATE TABLE departments (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE students (
    id             INTEGER PRIMARY KEY,
    name           TEXT NOT NULL,
    department_id  INTEGER NOT NULL REFERENCES departments(id),
    admission_year INTEGER NOT NULL
);
CREATE TABLE courses (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id)
);
CREATE TABLE enrollments (
    student_id INTEGER NOT NULL REFERENCES students(id),
    course_id  INTEGER NOT NULL REFERENCES courses(id),
    marks      INTEGER NOT NULL CHECK (marks BETWEEN 0 AND 100),
    PRIMARY KEY (student_id, course_id)
);
""")

# 2. Add the data
conn.executemany("INSERT INTO departments (name) VALUES (?)", [(d,) for d in DEPARTMENTS])
conn.executemany("INSERT INTO courses (name, department_id) VALUES (?, ?)", COURSES)

full_names = [f"{first} {last}" for first in FIRST_NAMES for last in LAST_NAMES]
random.shuffle(full_names)
for student_id, name in enumerate(full_names, start=1):
    dept_id = random.randint(1, len(DEPARTMENTS))
    conn.execute(
        "INSERT INTO students VALUES (?, ?, ?, ?)",
        (student_id, name, dept_id, random.choice([2023, 2024, 2025])),
    )
    # each student takes every course in their own department
    for course_id, (_, course_dept) in enumerate(COURSES, start=1):
        if course_dept == dept_id:
            conn.execute(
                "INSERT INTO enrollments VALUES (?, ?, ?)",
                (student_id, course_id, random.randint(35, 100)),
            )
conn.commit()

# 3. Ask three questions. Later, the AI will write this SQL for you.
QUESTIONS = {
    "How many students are in each department?": """
        SELECT d.name, COUNT(*) AS students
        FROM students s
        JOIN departments d ON d.id = s.department_id
        GROUP BY d.name
        ORDER BY students DESC
    """,
    "What are the average marks in each course?": """
        SELECT c.name, ROUND(AVG(e.marks), 1) AS average_marks
        FROM enrollments e
        JOIN courses c ON c.id = e.course_id
        GROUP BY c.name
        ORDER BY average_marks DESC
    """,
    "Who are the top 5 students in Databases?": """
        SELECT s.name, e.marks
        FROM enrollments e
        JOIN students s ON s.id = e.student_id
        JOIN courses c ON c.id = e.course_id
        WHERE c.name = 'Databases'
        ORDER BY e.marks DESC, s.name
        LIMIT 5
    """,
}

for question, sql in QUESTIONS.items():
    print("\n" + question)
    for row in conn.execute(sql):
        print("  ", *row, sep="  ")

conn.close()
