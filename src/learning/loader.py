"""Read the JSON dataset, validate and clean every record."""
import json
from dataclasses import dataclass, field
from pathlib import Path

from . import validation as v
from .logger import get_logger

log = get_logger()


class DatasetError(Exception):
    """The dataset as a whole is unusable (missing file, invalid JSON, empty...)."""


@dataclass
class CleanData:
    courses: list = field(default_factory=list)
    learners: list = field(default_factory=list)
    enrolments: list = field(default_factory=list)
    rejected: list = field(default_factory=list)   # (section, index, reason, record)


def read_json(path) -> dict:
    path = Path(path)
    try:
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        raise DatasetError(f"file not found: {path}")
    except json.JSONDecodeError as exc:
        log.error("%s is not valid JSON: %s", path.name, exc)
        raise DatasetError(f"{path.name} is not valid JSON ({exc.msg} at line {exc.lineno})")
    if not isinstance(data, dict):
        raise DatasetError("JSON root must be an object with courses/learners/enrolments")
    return data


def clean_dataset(data: dict, extra_learners=None) -> CleanData:
    """Validate raw data. Bad records are rejected + logged; good ones are kept."""
    out = CleanData()

    def reject(section, idx, exc, raw):
        log.error("%s[%d] rejected: %s | %s", section, idx, exc, raw)
        out.rejected.append((section, idx, str(exc), raw))

    seen_courses = set()
    for i, raw in enumerate(data.get("courses") or [], start=1):
        try:
            cid = v.course_id(raw.get("course_id"))
            if cid in seen_courses:
                raise v.ValidationError(f"duplicate course_id '{cid}'")
            title = str(raw.get("title") or "").strip()
            if not title:
                raise v.ValidationError("missing course title")
            seen_courses.add(cid)
            out.courses.append({"course_id": cid, "title": title,
                                "category": str(raw.get("category") or "General").strip().title(),
                                "level": str(raw.get("level") or "").strip().title(),
                                "instructor": str(raw.get("instructor") or "").strip()})
        except (v.ValidationError, AttributeError) as exc:
            reject("courses", i, exc, raw)

    seen_learners = set()
    for i, raw in enumerate(list(data.get("learners") or []) + list(extra_learners or []), start=1):
        try:
            lid = v.learner_id(raw.get("learner_id"))
            if lid in seen_learners:
                raise v.ValidationError(f"duplicate learner_id '{lid}'")
            name = str(raw.get("name") or "").strip()
            if not name:
                raise v.ValidationError("missing learner name")
            mail = v.email(raw.get("email"))          # validate before registering the ID
            seen_learners.add(lid)
            out.learners.append({"learner_id": lid, "name": name, "email": mail})
        except (v.ValidationError, AttributeError) as exc:
            reject("learners", i, exc, raw)

    seen_pairs = set()
    for i, raw in enumerate(data.get("enrolments") or [], start=1):
        try:
            cid = v.course_id(raw.get("course_id"))
            lid = v.learner_id(raw.get("learner_id"))
            if cid not in seen_courses:
                raise v.ValidationError(f"unknown course_id '{cid}'")
            if lid not in seen_learners:
                raise v.ValidationError(f"unknown learner_id '{lid}'")
            if (lid, cid) in seen_pairs:
                raise v.ValidationError(f"duplicate enrolment {lid} in {cid}")
            row = {"learner_id": lid, "course_id": cid,
                   "enrol_date": v.date(raw.get("enrol_date")),
                   "progress": v.progress(raw.get("progress")),
                   "rating": v.rating(raw.get("rating"))}
            seen_pairs.add((lid, cid))
            out.enrolments.append(row)
        except (v.ValidationError, AttributeError) as exc:
            reject("enrolments", i, exc, raw)

    log.info("cleaned: %d courses, %d learners, %d enrolments, %d rejected",
             len(out.courses), len(out.learners), len(out.enrolments), len(out.rejected))
    return out


def load_dataset(path, extra_learners=None) -> CleanData:
    data = read_json(path)
    if not any(data.get(k) for k in ("courses", "learners", "enrolments")):
        log.error("%s contains no data", Path(path).name)
        raise DatasetError("dataset is empty (no courses, learners or enrolments)")
    return clean_dataset(data, extra_learners)
