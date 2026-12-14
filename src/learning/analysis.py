"""Course analytics using functions, lambda/map/filter and Pandas groupby."""
import pandas as pd


def to_frames(clean):
    return (pd.DataFrame(clean.courses, columns=["course_id", "title", "category", "level", "instructor"]),
            pd.DataFrame(clean.learners, columns=["learner_id", "name", "email"]),
            pd.DataFrame(clean.enrolments, columns=["learner_id", "course_id", "enrol_date", "progress", "rating"]))


def filter_courses(courses: list, category=None, level=None) -> list:
    """Filter course dicts with filter()+lambda. Case-insensitive; None means 'any'."""
    result = courses
    if category:
        result = list(filter(lambda c: c["category"].lower() == category.lower(), result))
    if level:
        result = list(filter(lambda c: c["level"].lower() == level.lower(), result))
    return result


def is_completed(progress: float) -> bool:
    return progress >= 100


def completion_rate(completed: int, enrolled: int) -> float:
    """Percentage completed; 0 when nobody is enrolled."""
    return round(100 * completed / enrolled, 1) if enrolled else 0.0


def course_stats(courses_df, enrol_df) -> pd.DataFrame:
    """One row per course (including courses with no enrolments), ranked by enrolments."""
    e = enrol_df.copy()
    e["completed"] = list(map(is_completed, e["progress"]))
    g = (e.groupby("course_id")
          .agg(enrolments=("learner_id", "count"), completed=("completed", "sum"),
               avg_progress=("progress", "mean"), avg_rating=("rating", "mean"))
          .reset_index())
    out = courses_df.merge(g, on="course_id", how="left")
    out[["enrolments", "completed"]] = out[["enrolments", "completed"]].fillna(0).astype(int)
    out["avg_progress"] = out["avg_progress"].fillna(0).round(1)
    out["avg_rating"] = out["avg_rating"].round(2)
    out["completion_rate"] = [completion_rate(c, n) for c, n in zip(out["completed"], out["enrolments"])]
    out = out.sort_values(["enrolments", "completion_rate"], ascending=False).reset_index(drop=True)
    out.insert(0, "rank", range(1, len(out) + 1))
    return out[["rank", "course_id", "title", "category", "enrolments", "completed",
                "completion_rate", "avg_progress", "avg_rating"]]


def category_stats(courses_df, enrol_df) -> pd.DataFrame:
    stats = course_stats(courses_df, enrol_df)
    g = stats.groupby("category", as_index=False).agg(enrolments=("enrolments", "sum"), completed=("completed", "sum"))
    g["completion_rate"] = [completion_rate(c, n) for c, n in zip(g["completed"], g["enrolments"])]
    return g.sort_values("enrolments", ascending=False).reset_index(drop=True)


def monthly_enrolments(enrol_df) -> pd.DataFrame:
    """Enrolments per month, with empty months in between shown as 0."""
    if enrol_df.empty:
        return pd.DataFrame(columns=["month", "enrolments"])
    months = pd.to_datetime(enrol_df["enrol_date"]).dt.to_period("M")
    counts = months.value_counts().sort_index()
    full = pd.period_range(counts.index.min(), counts.index.max(), freq="M")
    counts = counts.reindex(full, fill_value=0)
    return pd.DataFrame({"month": full.astype(str), "enrolments": counts.values})


def learner_summary(learners_df, enrol_df) -> pd.DataFrame:
    g = (enrol_df.groupby("learner_id")
         .agg(courses=("course_id", "count"), avg_progress=("progress", "mean")).reset_index())
    out = learners_df.merge(g, on="learner_id", how="left")
    out["courses"] = out["courses"].fillna(0).astype(int)
    out["avg_progress"] = out["avg_progress"].fillna(0).round(1)
    return out


def course_detail(course_id: str, courses_df, learners_df, enrol_df):
    """Return (course_row_dict, learners_in_course_df) or (None, None) if unknown."""
    row = courses_df[courses_df["course_id"] == course_id.strip().upper()]
    if row.empty:
        return None, None
    members = (enrol_df[enrol_df["course_id"] == row.iloc[0]["course_id"]]
               .merge(learners_df[["learner_id", "name"]], on="learner_id", how="left")
               [["learner_id", "name", "enrol_date", "progress", "rating"]])
    return row.iloc[0].to_dict(), members.sort_values("progress", ascending=False).reset_index(drop=True)


def overall(courses_df, learners_df, enrol_df) -> dict:
    n = len(enrol_df)
    done = int(sum(map(is_completed, enrol_df["progress"]))) if n else 0
    return {"courses": len(courses_df), "learners": len(learners_df), "enrolments": n,
            "completed": done, "completion_rate": completion_rate(done, n),
            "avg_progress": round(float(enrol_df["progress"].mean()), 1) if n else 0.0,
            "avg_rating": round(float(enrol_df["rating"].mean()), 2) if n and enrol_df["rating"].notna().any() else None}
