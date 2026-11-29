"""Interactive CLI entry point for the Student Grade Analyzer."""

from pathlib import Path
from typing import Any

from analyzer import (
    DEFAULT_PASS_MARK,
    DEFAULT_SUBJECTS,
    MAX_MARK,
    MIN_MARK,
    add_or_update_student,
    calculate_class_summary,
    delete_student,
    export_report_csv,
    filter_students,
    find_students,
    get_sample_students,
    load_students_json,
    rank_students,
    save_students_json,
)

DEFAULT_DATA_FILE = Path("data/students.json")
DEFAULT_CSV_FILE = Path("exports/grade_report.csv")


def prompt_non_empty(prompt_text: str) -> str:
    """Prompt the user until a non-empty string is entered."""
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("  [!] Input cannot be empty. Please try again.")


def prompt_mark(subject: str) -> float:
    """Prompt the user for a valid numeric mark between 0 and 100."""
    while True:
        raw = input(f"  Enter marks for {subject} ({int(MIN_MARK)}-{int(MAX_MARK)}): ").strip()
        try:
            score = float(raw)
        except ValueError:
            print("  [!] Please enter a valid number.")
            continue

        if MIN_MARK <= score <= MAX_MARK:
            return round(score, 2)
        print(f"  [!] Marks must be between {int(MIN_MARK)} and {int(MAX_MARK)}.")


def configure_subjects(current_subjects: list[str]) -> list[str]:
    """Allow the user to customize the list of subjects for new student entries."""
    print(f"\nCurrent subjects: {', '.join(current_subjects)}")
    raw = input("Enter comma-separated subject names (or press Enter to keep current): ").strip()
    if not raw:
        return current_subjects

    custom = [item.strip() for item in raw.split(",") if item.strip()]
    if not custom:
        print("  [!] No valid subjects entered; keeping current list.")
        return current_subjects

    # Preserve order while removing case-insensitive duplicates.
    unique_subjects: list[str] = []
    seen: set[str] = set()
    for subject in custom:
        key = subject.lower()
        if key not in seen:
            seen.add(key)
            unique_subjects.append(subject)

    print(f"  [OK] Subjects updated to: {', '.join(unique_subjects)}")
    return unique_subjects


def print_student_report_card(student: dict[str, Any]) -> None:
    """Display a detailed individual report card."""
    print("\n" + "=" * 56)
    print(f"REPORT CARD | ID: {student['id']} | Name: {student['name']}")
    print("=" * 56)
    print(f"{'Subject':<25} {'Marks':>10} {'Result':>15}")
    print("-" * 56)
    for subject, score in student["marks"].items():
        subj_status = "PASS" if score >= DEFAULT_PASS_MARK else "FAIL"
        print(f"{subject:<25} {score:>10.2f} {subj_status:>15}")
    print("-" * 56)
    print(f"Total Marks    : {student['total']:.2f} / {student['max_total']:.2f}")
    print(f"Average (%)    : {student['average']:.2f}%")
    print(f"Grade          : {student['grade']} ({student['remark']})")
    print(f"Overall Status : {student['status']}")
    high_subj, high_score = student["highest_subject"]
    low_subj, low_score = student["lowest_subject"]
    print(f"Strongest      : {high_subj} ({high_score:.2f})")
    print(f"Needs Focus    : {low_subj} ({low_score:.2f})")
    if student["failed_subjects"]:
        print(f"Failed Subjects: {', '.join(student['failed_subjects'])}")
    print("=" * 56)


def print_students_table(students: list[dict[str, Any]], title: str = "STUDENT PERFORMANCE REPORT") -> None:
    """Display a formatted leaderboard/performance table for a list of students."""
    if not students:
        print("\n  [i] No student records to display.")
        return

    ranked = rank_students(students)
    print("\n" + "=" * 86)
    print(f"{title:^86}")
    print("=" * 86)
    print(
        f"{'Rank':<6} {'ID':<8} {'Name':<22} {'Total':>10} "
        f"{'Average':>10} {'Grade':>7} {'Status':>8}  {'Remark'}"
    )
    print("-" * 86)
    for student in ranked:
        total_str = f"{student['total']:.0f}/{student['max_total']:.0f}"
        print(
            f"#{student['rank']:<5} {student['id']:<8} {student['name'][:21]:<22} "
            f"{total_str:>10} {student['average']:>9.2f}% {student['grade']:>7} "
            f"{student['status']:>8}  {student['remark']}"
        )
    print("=" * 86)


def print_class_analytics(students: list[dict[str, Any]]) -> None:
    """Display class-wide statistics, grade distribution chart, and subject analytics."""
    if not students:
        print("\n  [i] Add or load students first to view class analytics.")
        return

    summary = calculate_class_summary(students)
    print("\n" + "=" * 72)
    print(f"{'CLASS ANALYTICS & INSIGHTS':^72}")
    print("=" * 72)
    print(f"Total Students   : {summary['total_students']}")
    print(f"Passed / Failed  : {summary['passed_count']} Passed / {summary['failed_count']} Failed")
    print(f"Pass Rate        : {summary['pass_rate']:.2f}%")
    print(f"Class Average    : {summary['class_average']:.2f}%")
    toppers_str = ", ".join(f"{s['name']} ({s['average']:.2f}%)" for s in summary["toppers"])
    lowest_str = ", ".join(f"{s['name']} ({s['average']:.2f}%)" for s in summary["lowest_scorers"])
    print(f"Class Topper(s)  : {toppers_str}")
    print(f"Lowest Scorer(s) : {lowest_str}")

    print("\nGrade Distribution:")
    for grade, count in summary["grade_distribution"].items():
        bar = "#" * (count * 3)
        print(f"  {grade:<3} | {count:>2}  {bar}")

    print("\nSubject-Wise Breakdown:")
    print(f"  {'Subject':<22} {'Avg':>8} {'High':>8} {'Low':>8} {'Pass %':>9}")
    print("  " + "-" * 59)
    for subject, stats in summary["subject_analytics"].items():
        print(
            f"  {subject[:21]:<22} {stats['average']:>8.2f} {stats['highest']:>8.2f} "
            f"{stats['lowest']:>8.2f} {stats['pass_rate']:>8.2f}%"
        )
    print("=" * 72)


def handle_add_student(students: list[dict[str, Any]], subjects: list[str]) -> None:
    """Interactive flow to add or update a student record."""
    print("\n--- Add / Update Student ---")
    student_id = prompt_non_empty("Enter Student ID (e.g., S107): ")
    name = prompt_non_empty("Enter Student Name: ")
    marks: dict[str, float] = {}
    for subject in subjects:
        marks[subject] = prompt_mark(subject)

    record, updated = add_or_update_student(students, student_id, name, marks)
    action = "updated" if updated else "added"
    print(f"\n  [OK] Student '{record['name']}' ({record['id']}) {action} successfully.")
    print_student_report_card(record)


def handle_search_or_filter(students: list[dict[str, Any]]) -> None:
    """Interactive flow to search by ID/name or filter by status/grade."""
    if not students:
        print("\n  [i] No student records available.")
        return

    print("\n--- Search & Filter ---")
    print("1. Search by ID or Name")
    print("2. Filter Passed Students")
    print("3. Filter Failed / At-Risk Students")
    print("4. Filter by Grade (A+, A, B, C, D, E, F)")
    choice = input("Select option (1-4): ").strip()

    if choice == "1":
        query = prompt_non_empty("Enter ID or name to search: ")
        matches = find_students(students, query)
        if not matches:
            print("  [i] No matching student found.")
            return
        for student in matches:
            print_student_report_card(student)
    elif choice == "2":
        print_students_table(filter_students(students, status="PASS"), "PASSED STUDENTS")
    elif choice == "3":
        print_students_table(filter_students(students, status="FAIL"), "FAILED / AT-RISK STUDENTS")
    elif choice == "4":
        grade = prompt_non_empty("Enter grade to filter (e.g., A+, B, F): ")
        print_students_table(filter_students(students, grade=grade), f"STUDENTS WITH GRADE {grade.upper()}")
    else:
        print("  [!] Invalid option.")


def print_menu() -> None:
    """Print the main application menu."""
    menu = "\n".join(
        [
            "",
            "================ STUDENT GRADE ANALYZER ================",
            "1. Add or Update Student Marks",
            "2. View All Students & Leaderboard",
            "3. View Individual Report Card / Search & Filter",
            "4. View Class Analytics & Subject Breakdown",
            "5. Delete a Student Record",
            "6. Configure Subjects",
            "7. Load Sample Dataset (6 Students)",
            "8. Save Records to JSON",
            "9. Load Records from JSON",
            "10. Export Performance Report to CSV",
            "0. Exit",
            "========================================================",
        ]
    )
    print(menu, flush=True)


def main() -> None:
    """Run the interactive Student Grade Analyzer CLI loop."""
    students: list[dict[str, Any]] = []
    subjects: list[str] = list(DEFAULT_SUBJECTS)

    print("Welcome to the Student Grade Analyzer (Codomax Week 1)!")
    print("Tip: Choose option 7 to load sample data immediately, or option 1 to enter marks.")

    while True:
        print_menu()
        choice = input("Enter your choice (0-10): ").strip()

        if choice == "1":
            handle_add_student(students, subjects)
        elif choice == "2":
            print_students_table(students)
        elif choice == "3":
            handle_search_or_filter(students)
        elif choice == "4":
            print_class_analytics(students)
        elif choice == "5":
            if not students:
                print("\n  [i] No student records to delete.")
                continue
            target_id = prompt_non_empty("Enter Student ID to delete: ")
            if delete_student(students, target_id):
                print(f"  [OK] Student '{target_id}' deleted.")
            else:
                print(f"  [!] Student '{target_id}' not found.")
        elif choice == "6":
            subjects = configure_subjects(subjects)
        elif choice == "7":
            students = get_sample_students()
            print(f"\n  [OK] Loaded {len(students)} sample student records.")
        elif choice == "8":
            if not students:
                print("\n  [i] Nothing to save; add or load students first.")
                continue
            path = save_students_json(students, DEFAULT_DATA_FILE)
            print(f"\n  [OK] Saved {len(students)} records to '{path}'.")
        elif choice == "9":
            if not DEFAULT_DATA_FILE.exists():
                print(f"\n  [!] File '{DEFAULT_DATA_FILE}' does not exist yet.")
                continue
            try:
                students = load_students_json(DEFAULT_DATA_FILE)
                print(f"\n  [OK] Loaded {len(students)} records from '{DEFAULT_DATA_FILE}'.")
            except (ValueError, KeyError, OSError) as exc:
                print(f"\n  [!] Failed to load JSON: {exc}")
        elif choice == "10":
            if not students:
                print("\n  [i] Nothing to export; add or load students first.")
                continue
            path = export_report_csv(students, DEFAULT_CSV_FILE)
            print(f"\n  [OK] Exported ranked CSV report to '{path}'.")
        elif choice == "0":
            print("\nGoodbye! Keep learning and building.")
            break
        else:
            print("\n  [!] Invalid choice. Please enter a number between 0 and 10.")


if __name__ == "__main__":
    main()
