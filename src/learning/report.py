"""Command-line analytics report and file outputs."""
import json
from datetime import date
from pathlib import Path

from . import analysis


def build_report(clean) -> str:
    courses, learners, enrol = analysis.to_frames(clean)
    o = analysis.overall(courses, learners, enrol)
    L = ["=" * 66, "  ONLINE LEARNING PLATFORM - COURSE ANALYTICS REPORT",
         f"  Generated: {date.today()}", "=" * 66, "", "OVERALL",
         f"  Courses        : {o['courses']}", f"  Learners       : {o['learners']}",
         f"  Enrolments     : {o['enrolments']}",
         f"  Completed      : {o['completed']}  ({o['completion_rate']}%)",
         f"  Avg progress   : {o['avg_progress']}%",
         f"  Avg rating     : {o['avg_rating'] if o['avg_rating'] is not None else 'n/a'}", ""]
    if enrol.empty:
        return "\n".join(L + ["No valid enrolments to analyse.", ""])
    L += ["COURSE RANKING (by enrolments)", analysis.course_stats(courses, enrol).to_string(index=False, na_rep="-"), "",
          "CATEGORY SUMMARY", analysis.category_stats(courses, enrol).to_string(index=False), "",
          "MONTHLY ENROLMENT TREND", analysis.monthly_enrolments(enrol).to_string(index=False), "",
          f"DATA QUALITY: {len(clean.rejected)} invalid record(s) rejected (details in output/processing.log)"]
    for section, idx, reason, _ in clean.rejected:
        L.append(f"  - {section}[{idx}]: {reason}")
    return "\n".join(L + [""])


def save_outputs(clean, out_dir) -> list:
    """Write cleaned data and summaries as CSV/JSON. Returns the file names written."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    courses, learners, enrol = analysis.to_frames(clean)
    stats = analysis.course_stats(courses, enrol)
    files = {
        "cleaned_courses.csv": courses, "cleaned_learners.csv": learners, "cleaned_enrolments.csv": enrol,
        "course_summary.csv": stats, "monthly_enrolments.csv": analysis.monthly_enrolments(enrol),
    }
    for name, df in files.items():
        df.to_csv(out_dir / name, index=False)
    summary = {"overall": analysis.overall(courses, learners, enrol),
               "course_ranking": stats.to_dict(orient="records"),
               "rejected_records": len(clean.rejected)}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    (out_dir / "analytics_report.txt").write_text(build_report(clean), encoding="utf-8")
    return [*files, "summary.json", "analytics_report.txt"]
