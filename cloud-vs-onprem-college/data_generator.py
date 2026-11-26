"""Generates synthetic college data (students, attendance, exams)."""
from pathlib import Path
import numpy as np
import pandas as pd
from config import ASSUMPTIONS as A

DEPARTMENTS = ["Computer Science", "Information Technology", "Commerce",
               "Management", "Science", "Arts"]
SUBJECTS = ["Maths", "Data Engineering", "Python", "Databases", "Networks", "Statistics"]


def generate_students(n=None, seed=42):
    rng = np.random.default_rng(seed)
    n = n or A["start_students"]
    return pd.DataFrame({
        "student_id": [f"STU{i:05d}" for i in range(1, n + 1)],
        "department": rng.choice(DEPARTMENTS, n),
        "semester": rng.integers(1, 9, n),
        "admission_year": rng.integers(2022, 2027, n),
    })


def generate_attendance(students, records_per_student=20, seed=43):
    rng = np.random.default_rng(seed)
    ids = np.repeat(students["student_id"].values, records_per_student)
    dates = pd.to_datetime("2026-07-01") + pd.to_timedelta(rng.integers(0, 120, len(ids)), unit="D")
    status = rng.choice(["P", "A"], len(ids), p=[0.82, 0.18])
    return pd.DataFrame({"student_id": ids, "date": dates.date, "status": status})


def generate_exams(students, per_student=3, seed=44):
    rng = np.random.default_rng(seed)
    ids = np.repeat(students["student_id"].values, per_student)
    score = np.clip(rng.normal(65, 15, len(ids)), 0, 100).round(1)
    return pd.DataFrame({
        "student_id": ids,
        "subject": rng.choice(SUBJECTS, len(ids)),
        "score": score,
        "time_taken_min": rng.integers(20, 121, len(ids)),
    })


def save_all(out_dir="data"):
    """Create the three CSV files and return their sizes in MB."""
    Path(out_dir).mkdir(exist_ok=True)
    students = generate_students()
    files = {
        "students.csv": students,
        "attendance.csv": generate_attendance(students),
        "exams.csv": generate_exams(students),
    }
    sizes = {}
    for name, df in files.items():
        path = Path(out_dir) / name
        df.to_csv(path, index=False)
        sizes[name] = round(path.stat().st_size / 1_000_000, 2)
    return files, sizes
