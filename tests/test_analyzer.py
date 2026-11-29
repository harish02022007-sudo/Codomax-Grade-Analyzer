"""Unit tests for the Student Grade Analyzer core module."""

import csv
import tempfile
import unittest
from pathlib import Path

from analyzer import (
    add_or_update_student,
    calculate_class_summary,
    delete_student,
    evaluate_student,
    export_report_csv,
    filter_students,
    find_students,
    get_sample_students,
    load_students_json,
    rank_students,
    save_students_json,
)


class TestStudentGradeAnalyzer(unittest.TestCase):
    """Test suite covering calculations, grading, analytics, and file I/O."""

    def test_evaluate_student_passing(self) -> None:
        record = evaluate_student(
            "S001",
            "Alice",
            {"Math": 92, "Science": 88, "English": 90},
        )
        self.assertEqual(record["total"], 270.0)
        self.assertEqual(record["average"], 90.0)
        self.assertEqual(record["grade"], "A+")
        self.assertEqual(record["status"], "PASS")
        self.assertEqual(record["failed_subjects"], [])
        self.assertEqual(record["highest_subject"], ("Math", 92.0))
        self.assertEqual(record["lowest_subject"], ("Science", 88.0))

    def test_evaluate_student_subject_failure_forces_fail_grade(self) -> None:
        record = evaluate_student(
            "S002",
            "Bob",
            {"Math": 95, "Science": 90, "English": 35},
        )
        self.assertEqual(record["average"], 73.33)
        self.assertEqual(record["grade"], "F")
        self.assertEqual(record["status"], "FAIL")
        self.assertEqual(record["failed_subjects"], ["English"])

    def test_evaluate_student_invalid_marks_raises(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_student("S003", "Eve", {"Math": 105})
        with self.assertRaises(ValueError):
            evaluate_student("S003", "Eve", {"Math": -5})
        with self.assertRaises(ValueError):
            evaluate_student("S003", "Eve", {})

    def test_add_update_and_delete_student(self) -> None:
        students = []
        _, updated = add_or_update_student(students, "S1", "John", {"Math": 70, "Science": 80})
        self.assertFalse(updated)
        self.assertEqual(len(students), 1)

        record, updated = add_or_update_student(students, "s1", "John Doe", {"Math": 90, "Science": 90})
        self.assertTrue(updated)
        self.assertEqual(len(students), 1)
        self.assertEqual(record["name"], "John Doe")
        self.assertEqual(record["grade"], "A+")

        self.assertTrue(delete_student(students, "S1"))
        self.assertFalse(delete_student(students, "S1"))
        self.assertEqual(students, [])

    def test_ranking_handles_ties(self) -> None:
        students = [
            evaluate_student("S1", "Zara", {"Math": 80, "Science": 80}),
            evaluate_student("S2", "Aarav", {"Math": 90, "Science": 90}),
            evaluate_student("S3", "Maya", {"Math": 80, "Science": 80}),
            evaluate_student("S4", "Liam", {"Math": 60, "Science": 60}),
        ]
        ranked = rank_students(students)
        self.assertEqual([(s["name"], s["rank"]) for s in ranked], [
            ("Aarav", 1),
            ("Maya", 2),
            ("Zara", 2),
            ("Liam", 4),
        ])

    def test_search_filter_and_class_summary(self) -> None:
        students = get_sample_students()
        self.assertEqual(len(find_students(students, "aarav")), 1)
        self.assertEqual(len(find_students(students, "S105")), 1)
        self.assertEqual(len(filter_students(students, status="PASS")), 5)
        self.assertEqual(len(filter_students(students, status="FAIL")), 1)
        self.assertEqual(len(filter_students(students, grade="A+")), 2)

        summary = calculate_class_summary(students)
        self.assertEqual(summary["total_students"], 6)
        self.assertEqual(summary["passed_count"], 5)
        self.assertEqual(summary["failed_count"], 1)
        self.assertEqual(summary["toppers"][0]["id"], "S101")
        self.assertIn("Mathematics", summary["subject_analytics"])

    def test_json_persistence_and_csv_export(self) -> None:
        students = get_sample_students()
        with tempfile.TemporaryDirectory() as tmp_dir:
            json_path = Path(tmp_dir) / "students.json"
            csv_path = Path(tmp_dir) / "report.csv"

            save_students_json(students, json_path)
            loaded = load_students_json(json_path)
            self.assertEqual(len(loaded), len(students))
            self.assertEqual(loaded[0]["total"], students[0]["total"])

            export_report_csv(students, csv_path)
            with csv_path.open("r", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            self.assertEqual(len(rows), len(students) + 1)
            self.assertEqual(rows[0][0], "Rank")
            self.assertEqual(rows[1][1], "S101")


if __name__ == "__main__":
    unittest.main()
