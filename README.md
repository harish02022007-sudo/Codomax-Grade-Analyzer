# Student Grade Analyzer (Python)

A clean, modular Python application built for **Codomax Internship — Week 1 (Task 1)** to analyze student marks, compute academic performance, and generate actionable individual and class-wide reports.

## Key Objectives Covered

- Uses Python **variables, data types, conditionals, loops, functions, lists, and dictionaries** for input, validation, processing, and reporting.
- Calculates **total marks**, **average / percentage**, **letter grades (`A+` to `F`)**, and **pass/fail status** (including subject-level minimum pass checks).
- Displays structured **individual report cards** and **class performance reports**.

## Extra Features Implemented

- **Class Leaderboard & Tie-Aware Ranking**: Ranks students by average marks with competition ranking (`1, 2, 2, 4`).
- **Class Analytics & ASCII Grade Distribution**: Displays class average, pass rate, class topper(s), lowest scorer(s), and a visual grade distribution bar chart.
- **Subject-Wise Insights**: Computes average, highest, lowest, and pass percentage for every subject to spot strong and challenging subjects.
- **Search & Filter**: Search students by ID or name, or filter by `PASS`/`FAIL` status or specific letter grade.
- **Customizable Subjects**: Configure custom subject lists dynamically from the menu.
- **Sample Dataset**: One-click loading of 6 sample students so you can test every feature immediately.
- **JSON Persistence & CSV Export**: Save/reload student records in `data/students.json` and export ranked reports to `exports/grade_report.csv`.
- **Unit Tests**: Includes automated `unittest` coverage for core calculation, ranking, analytics, and file I/O logic.

## Grading Criteria

| Average (%) | Grade | Remark |
| :--- | :---: | :--- |
| 90 – 100 | `A+` | Outstanding |
| 80 – 89.99 | `A` | Excellent |
| 70 – 79.99 | `B` | Very Good |
| 60 – 69.99 | `C` | Good |
| 50 – 59.99 | `D` | Satisfactory |
| 40 – 49.99 | `E` | Pass |
| Below 40 (or `< 40` in any subject) | `F` | Fail |

## Project Structure

```text
Student Grade Analyzer/
├── analyzer.py             # Core calculation, analytics, ranking, and JSON/CSV functions
├── main.py                 # Interactive CLI menu and formatted report views
├── tests/
│   └── test_analyzer.py    # Unit tests using Python's built-in unittest module
├── .gitignore
└── README.md
```

## How to Run

No external packages are required (uses Python 3.11+ standard library).

1. **Run the interactive application:**
   ```bash
   python main.py
   ```
2. **Run the unit tests:**
   ```bash
   python -m unittest discover -s tests -v
   ```
