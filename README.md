# Online Learning Platform Data Analyzer

HCL Placement Training – Capstone Project 3 (Python, JSON, Pandas, Requests, regex, logging, unittest).

Reads course, learner and enrolment data from JSON (optionally enriched from a public demo API),
cleans and validates it, and reports course popularity, completion rates and rankings.

## Features
- Parses **courses, learners, enrolments** from one JSON file (`data/learning_data.json`)
- **Regex validation** of email, course ID (`C101`) and learner ID (`L001`); date, progress (0–100) and rating (1–5) checks
- Handles missing/inconsistent values: bad records are **rejected, logged** (`output/processing.log`) and the run continues
- Whole-file problems (missing file, invalid JSON, empty dataset) give a clear error instead of a crash
- `filter()` + `lambda` for course filtering, `map()` for completion flags, **Pandas `groupby`** for stats
- Course ranking by enrolments, completion rate, average progress and rating; category summary
- Saves cleaned data and summaries to **CSV and JSON**
- Enhancements done: **charts**, **month-wise enrolment trend**, **menu to select a course**
- Optional **API source** (`--api`): fetches demo users from JSONPlaceholder using `requests`

## Setup (VS Code)
1. Open this folder in VS Code (`File > Open Folder`) and install the Python extension if prompted.
2. In a terminal:
   ```
   python -m venv .venv
   .venv\Scripts\activate        (Windows)      source .venv/bin/activate   (macOS/Linux)
   pip install -r requirements.txt
   ```
3. `Ctrl+Shift+P` > *Python: Select Interpreter* > `.venv`.

## Run
| Task | Command |
|---|---|
| Interactive menu | `python main.py` (or F5 > *Learning: interactive menu*) |
| Report + save all outputs | `python main.py --report` |
| Different input file | `python main.py --data data/empty_data.json --report` |
| Add learners from API (internet needed) | `python main.py --api --report` |
| Unit tests | `python -m unittest discover -s tests -v` (or VS Code Testing panel) |
| Regenerate sample data | `python scripts/generate_sample_data.py` |

Menu: 1 reload · 2 overall report · 3 course ranking · 4 course details · 5 filter courses · 6 monthly trend · 7 charts · 8 save outputs · 0 exit.
If the API is unreachable the program says so and continues with the file data.

## Layout
```
main.py                  entry point (menu + --report)
src/learning/            validation, loader, analysis, report, charts, api_client, logger
data/                    learning_data.json (with bad records), invalid_data.json, empty_data.json
tests/                   31 unittest cases
scripts/generate_sample_data.py
output/                  cleaned_*.csv, course_summary.csv, monthly_enrolments.csv, summary.json,
                         analytics_report.txt, charts (.png), processing.log
```

## Assignment test cases covered
| Case | Handled in | Result |
|---|---|---|
| Invalid JSON | `loader.read_json` | `Cannot load data: ... not valid JSON` (use `data/invalid_data.json`) |
| Missing course ID | `validation.course_id` | enrolment rejected + logged |
| Duplicate enrolment | `loader.clean_dataset` | second (learner, course) pair rejected |
| Progress < 0 or > 100 | `validation.progress` | rejected (-5 and 140 in sample) |
| Empty dataset | `loader.load_dataset` | `dataset is empty` (use `data/empty_data.json`) |
| Extra | invalid/missing email, unknown course/learner, bad date, duplicate course ID, course with no enrolments, month with no enrolments | tested in `tests/` |

## Sample results (`data/learning_data.json`)
74 valid enrolments, 25 learners, 7 courses; 10 invalid records rejected.
Most popular: Python Fundamentals. Best completion rate: Machine Learning Intro (70%).
April 2025 has no enrolments and is shown as 0 in the trend.
Full output: `output/analytics_report.txt`.

## Submission checklist
- [x] Python source code – `src/learning/`, `main.py`
- [x] Input JSON and cleaned output files – `data/`, `output/cleaned_*.csv`, `output/summary.json`
- [x] README and API source details – this file (JSONPlaceholder, `src/learning/api_client.py`)
- [x] Unit-test output and log file – `tests/`, `output/processing.log`
- [x] Sample analytics report – `output/analytics_report.txt`
- [ ] Screenshots – capture the menu and report screens when you run it in VS Code

## Viva notes
- Validators raise `ValidationError`; the loader catches it per record, so one bad row never stops the run.
- An ID is only registered as "known" after the whole learner record passes validation, so enrolments of
  rejected learners are rejected too.
- `course_stats` starts from the course list (left join), so courses with no enrolments still appear with 0.
- The API call is isolated in `api_client.py` and wrapped in `ApiError`; `map_users` is a pure function so it can be unit-tested without internet.
