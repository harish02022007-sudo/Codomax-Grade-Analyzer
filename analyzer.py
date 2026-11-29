"""Core calculation, analytics, and storage functions for the Student Grade Analyzer."""

import csv
import json
from pathlib import Path
from typing import Any

DEFAULT_PASS_MARK = 40.0
MAX_MARK = 100.0
MIN_MARK = 0.0

DEFAULT_SUBJECTS = ["Python", "Deep Learning", "MLOps", "Computer Vision", "Natural Language Processing"]

GRADE_THRESHOLDS = [
    (90.0, "A+", "Outstanding"),
    (80.0, "A", "Excellent"),
    (70.0, "B", "Very Good"),
    (60.0, "C", "Good"),
    (50.0, "D", "Satisfactory"),
    (40.0, "E", "Pass"),
]


def determine_grade(average: float, passed_all_subjects: bool) -> tuple[str, str]:
    """Return (grade, remark) based on average marks and subject-level pass status."""
    if not passed_all_subjects:
        return "F", "Fail (Failed in one or more subjects)"

    for threshold, grade, remark in GRADE_THRESHOLDS:
        if average >= threshold:
            return grade, remark

    return "F", "Fail"


def evaluate_student(
    student_id: str,
    name: str,
    marks: dict[str, float],
    pass_mark: float = DEFAULT_PASS_MARK,
) -> dict[str, Any]:
    """Compute total, average, grade, status, and failed subjects for a student record."""
    if not marks:
        raise ValueError("Student must have at least one subject mark.")

    cleaned_marks: dict[str, float] = {}
    for subject, score in marks.items():
        numeric_score = float(score)
        if numeric_score < MIN_MARK or numeric_score > MAX_MARK:
            raise ValueError(f"Mark for {subject} must be between {MIN_MARK} and {MAX_MARK}.")
        cleaned_marks[subject] = round(numeric_score, 2)

    total = round(sum(cleaned_marks.values()), 2)
    subject_count = len(cleaned_marks)
    average = round(total / subject_count, 2)
    failed_subjects = [subj for subj, score in cleaned_marks.items() if score < pass_mark]
    passed_all = len(failed_subjects) == 0
    grade, remark = determine_grade(average, passed_all)
    status = "PASS" if passed_all and average >= pass_mark else "FAIL"

    highest_subject = max(cleaned_marks.items(), key=lambda item: item[1])
    lowest_subject = min(cleaned_marks.items(), key=lambda item: item[1])

    return {
        "id": student_id.strip(),
        "name": name.strip(),
        "marks": cleaned_marks,
        "total": total,
        "max_total": round(subject_count * MAX_MARK, 2),
        "average": average,
        "grade": grade,
        "remark": remark,
        "status": status,
        "failed_subjects": failed_subjects,
        "highest_subject": highest_subject,
        "lowest_subject": lowest_subject,
    }


def add_or_update_student(
    students: list[dict[str, Any]],
    student_id: str,
    name: str,
    marks: dict[str, float],
    pass_mark: float = DEFAULT_PASS_MARK,
) -> tuple[dict[str, Any], bool]:
    """Add a new student or update an existing one by ID. Returns (record, was_updated)."""
    record = evaluate_student(student_id, name, marks, pass_mark=pass_mark)
    target_id = record["id"].lower()

    for index, existing in enumerate(students):
        if existing["id"].lower() == target_id:
            students[index] = record
            return record, True

    students.append(record)
    return record, False


def delete_student(students: list[dict[str, Any]], student_id: str) -> bool:
    """Remove a student by ID (case-insensitive). Returns True if deleted."""
    target_id = student_id.strip().lower()
    for index, student in enumerate(students):
        if student["id"].lower() == target_id:
            students.pop(index)
            return True
    return False


def find_students(students: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    """Search students by exact/partial ID or name (case-insensitive)."""
    needle = query.strip().lower()
    if not needle:
        return []
    return [
        student
        for student in students
        if needle in student["id"].lower() or needle in student["name"].lower()
    ]


def filter_students(
    students: list[dict[str, Any]],
    status: str | None = None,
    grade: str | None = None,
) -> list[dict[str, Any]]:
    """Filter students by pass/fail status and/or letter grade."""
    results = list(students)
    if status:
        target_status = status.strip().upper()
        results = [s for s in results if s["status"].upper() == target_status]
    if grade:
        target_grade = grade.strip().upper()
        results = [s for s in results if s["grade"].upper() == target_grade]
    return results


def rank_students(students: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return students sorted by average descending with dense-tie competition ranking."""
    sorted_students = sorted(
        students,
        key=lambda s: (-s["average"], -s["total"], s["name"].lower()),
    )
    ranked: list[dict[str, Any]] = []
    previous_average: float | None = None
    current_rank = 0

    for position, student in enumerate(sorted_students, start=1):
        if student["average"] != previous_average:
            current_rank = position
            previous_average = student["average"]
        entry = dict(student)
        entry["rank"] = current_rank
        ranked.append(entry)

    return ranked


def calculate_class_summary(students: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute overall class statistics, grade distribution, and subject-wise performance."""
    if not students:
        return {
            "total_students": 0,
            "passed_count": 0,
            "failed_count": 0,
            "pass_rate": 0.0,
            "class_average": 0.0,
            "highest_average": 0.0,
            "lowest_average": 0.0,
            "toppers": [],
            "lowest_scorers": [],
            "grade_distribution": {},
            "subject_analytics": {},
        }

    total_students = len(students)
    passed_count = sum(1 for s in students if s["status"] == "PASS")
    failed_count = total_students - passed_count
    pass_rate = round((passed_count / total_students) * 100, 2)

    averages = [s["average"] for s in students]
    class_average = round(sum(averages) / total_students, 2)
    highest_average = max(averages)
    lowest_average = min(averages)

    toppers = [s for s in students if s["average"] == highest_average]
    lowest_scorers = [s for s in students if s["average"] == lowest_average]

    grade_order = ["A+", "A", "B", "C", "D", "E", "F"]
    grade_distribution = {grade: 0 for grade in grade_order}
    for student in students:
        grade = student["grade"]
        grade_distribution[grade] = grade_distribution.get(grade, 0) + 1

    subject_scores: dict[str, list[float]] = {}
    for student in students:
        for subject, score in student["marks"].items():
            subject_scores.setdefault(subject, []).append(score)

    subject_analytics: dict[str, dict[str, Any]] = {}
    for subject, scores in subject_scores.items():
        subj_passed = sum(1 for score in scores if score >= DEFAULT_PASS_MARK)
        subject_analytics[subject] = {
            "count": len(scores),
            "average": round(sum(scores) / len(scores), 2),
            "highest": max(scores),
            "lowest": min(scores),
            "pass_rate": round((subj_passed / len(scores)) * 100, 2),
        }

    return {
        "total_students": total_students,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "pass_rate": pass_rate,
        "class_average": class_average,
        "highest_average": highest_average,
        "lowest_average": lowest_average,
        "toppers": toppers,
        "lowest_scorers": lowest_scorers,
        "grade_distribution": grade_distribution,
        "subject_analytics": subject_analytics,
    }


def get_sample_students(pass_mark: float = DEFAULT_PASS_MARK) -> list[dict[str, Any]]:
    """Return a ready-to-use sample dataset covering diverse grade levels."""
    raw_samples = [
        (
            "S101",
            "Harish R",
            {"Python": 50, "Deep Learning": 60, "MLOps": 55, "Computer Vision": 59, "Natural Language Processing": 62},
        ),
        (
            "S102",
            "Karthick T",
            {"Python": 99, "Deep Learning": 95, "MLOps": 91, "Computer Vision": 89, "Natural Language Processing": 93},
        ),
        (
            "S103",
            "Nobita N",
            {"Python": 25, "Deep Learning": 27, "MLOps": 22, "Computer Vision": 20, "Natural Language Processing": 15},
        ),
    ]
    return [evaluate_student(sid, name, marks, pass_mark=pass_mark) for sid, name, marks in raw_samples]


def save_students_json(students: list[dict[str, Any]], filepath: str | Path) -> Path:
    """Save raw student marks to a JSON file."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [
        {"id": student["id"], "name": student["name"], "marks": student["marks"]}
        for student in students
    ]
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def load_students_json(
    filepath: str | Path,
    pass_mark: float = DEFAULT_PASS_MARK,
) -> list[dict[str, Any]]:
    """Load student records from a JSON file and recalculate performance metrics."""
    path = Path(filepath)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("JSON file must contain a list of student records.")

    loaded: list[dict[str, Any]] = []
    for item in data:
        record = evaluate_student(
            student_id=str(item["id"]),
            name=str(item["name"]),
            marks=dict(item["marks"]),
            pass_mark=pass_mark,
        )
        loaded.append(record)
    return loaded


def export_report_csv(students: list[dict[str, Any]], filepath: str | Path) -> Path:
    """Export ranked student performance report to a CSV file."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    ranked = rank_students(students)

    all_subjects: list[str] = []
    for student in ranked:
        for subject in student["marks"]:
            if subject not in all_subjects:
                all_subjects.append(subject)

    headers = ["Rank", "ID", "Name", *all_subjects, "Total", "Max Total", "Average", "Grade", "Status", "Remark"]
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(headers)
        for student in ranked:
            subject_values = [student["marks"].get(subject, "") for subject in all_subjects]
            writer.writerow(
                [
                    student["rank"],
                    student["id"],
                    student["name"],
                    *subject_values,
                    student["total"],
                    student["max_total"],
                    student["average"],
                    student["grade"],
                    student["status"],
                    student["remark"],
                ]
            )
    return path
