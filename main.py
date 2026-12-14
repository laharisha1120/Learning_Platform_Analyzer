"""Online Learning Platform Data Analyzer - entry point.

Usage:
    python main.py                           interactive menu
    python main.py --report                  print report and write all outputs, no menu
    python main.py --data data/empty_data.json --report     try another input file
    python main.py --api --report            also fetch demo learners from a public API (needs 'requests')
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from learning import analysis, api_client, charts, loader, report  # noqa: E402
from learning.logger import get_logger                               # noqa: E402

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "output"
DEFAULT_DATA = ROOT / "data" / "learning_data.json"
log = get_logger()


def load(path, use_api=False):
    """Load + clean. Returns CleanData or None (error already printed)."""
    extra = None
    if use_api:
        try:
            extra = api_client.fetch_learners()
            print(f"Fetched {len(extra)} learners from the API.")
        except api_client.ApiError as exc:
            print(f"API unavailable, continuing with file data only: {exc}")
    try:
        clean = loader.load_dataset(path, extra)
    except loader.DatasetError as exc:
        print(f"Cannot load data: {exc}")
        return None
    print(f"Loaded {len(clean.courses)} courses, {len(clean.learners)} learners, "
          f"{len(clean.enrolments)} enrolments ({len(clean.rejected)} invalid records rejected).")
    return clean


def write_all(clean):
    charts.use_headless_backend()
    files = report.save_outputs(clean, OUT_DIR)
    courses, _, enrol = analysis.to_frames(clean)
    if not enrol.empty:
        charts.enrolment_chart(analysis.course_stats(courses, enrol), OUT_DIR / "course_enrolments.png")
        charts.trend_chart(analysis.monthly_enrolments(enrol), OUT_DIR / "enrolment_trend.png")
        files += ["course_enrolments.png", "enrolment_trend.png"]
    return files


MENU = """
===== Online Learning Analytics =====
 1. Reload data
 2. Overall report
 3. Course ranking
 4. Course details (choose a course)
 5. Filter courses by category / level
 6. Monthly enrolment trend
 7. Show charts
 8. Save cleaned data + summaries to output/
 0. Exit
"""


def menu(clean, path):
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            return
        if choice == "1":
            clean = load(path) or clean
            continue
        courses, learners, enrol = analysis.to_frames(clean)
        if choice == "2":
            print(report.build_report(clean))
        elif choice == "3":
            print(analysis.course_stats(courses, enrol).to_string(index=False, na_rep="-"))
        elif choice == "4":
            print(courses[["course_id", "title"]].to_string(index=False))
            info, members = analysis.course_detail(input("Course ID: "), courses, learners, enrol)
            if info is None:
                print("Unknown course ID.")
            else:
                print(f"\n{info['course_id']} - {info['title']} ({info['category']}, {info['level']}) by {info['instructor']}")
                print(members.to_string(index=False) if not members.empty else "No learners enrolled yet.")
        elif choice == "5":
            found = analysis.filter_courses(clean.courses, input("Category (blank = any): ").strip() or None,
                                            input("Level (blank = any): ").strip() or None)
            for c in found:
                print(f"  {c['course_id']}  {c['title']}  [{c['category']} / {c['level']}]")
            if not found:
                print("No courses match.")
        elif choice == "6":
            print(analysis.monthly_enrolments(enrol).to_string(index=False))
        elif choice == "7":
            if enrol.empty:
                print("No enrolment data to chart.")
            else:
                OUT_DIR.mkdir(exist_ok=True)
                charts.enrolment_chart(analysis.course_stats(courses, enrol), OUT_DIR / "course_enrolments.png", show=True)
                charts.trend_chart(analysis.monthly_enrolments(enrol), OUT_DIR / "enrolment_trend.png", show=True)
        elif choice == "8":
            print("Saved:", ", ".join(write_all(clean)))
        else:
            print("Invalid option, try again.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Online Learning Platform Data Analyzer")
    p.add_argument("--data", default=str(DEFAULT_DATA), help="path to the input JSON file")
    p.add_argument("--report", action="store_true", help="non-interactive: print report and save outputs")
    p.add_argument("--api", action="store_true", help="also fetch demo learners from a public API")
    args = p.parse_args(argv)

    OUT_DIR.mkdir(exist_ok=True)
    clean = load(args.data, args.api)
    if clean is None:
        sys.exit(1)
    if args.report:
        print(report.build_report(clean))
        print("Saved to output/:", ", ".join(write_all(clean)))
    else:
        menu(clean, args.data)


if __name__ == "__main__":
    main()
