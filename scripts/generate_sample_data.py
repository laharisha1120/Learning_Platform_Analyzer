"""Generate sample datasets in data/ (deterministic), including deliberately bad records."""
import json
import random
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
random.seed(7)

courses = [
    {"course_id": "C101", "title": "Python Fundamentals", "category": "programming", "level": "beginner", "instructor": "A. Rao"},
    {"course_id": "C102", "title": "Data Analysis with Pandas", "category": "Data Science", "level": "intermediate", "instructor": "S. Iyer"},
    {"course_id": "C103", "title": "PySpark Essentials", "category": "Data Science", "level": "intermediate", "instructor": "S. Iyer"},
    {"course_id": "C104", "title": "SQL for Beginners", "category": "Databases", "level": "beginner", "instructor": "M. Khan"},
    {"course_id": "C105", "title": "Web Development Basics", "category": "Programming", "level": "beginner", "instructor": "P. Nair"},
    {"course_id": "C106", "title": "Machine Learning Intro", "category": "Data Science", "level": "advanced", "instructor": "R. Das"},
    {"course_id": "C107", "title": "Cloud Computing 101", "category": "Cloud", "level": "beginner", "instructor": "T. Singh"},   # no enrolments
    {"course_id": "C101", "title": "Python Fundamentals (copy)", "category": "Programming", "level": "beginner", "instructor": "A. Rao"},  # duplicate id
]
first = ["Aarav", "Diya", "Kabir", "Isha", "Rohan", "Meera", "Vikram", "Ananya", "Arjun", "Sneha",
         "Karan", "Priya", "Neel", "Tara", "Dev", "Riya", "Sahil", "Nisha", "Om", "Pooja",
         "Yash", "Kavya", "Raj", "Lata", "Zoya"]
learners = [{"learner_id": f"L{i:03d}", "name": f"{n} Learner", "email": f"{n.lower()}{i}@example.com"}
            for i, n in enumerate(first, start=1)]
learners += [
    {"learner_id": "L026", "name": "Bad Email", "email": "not-an-email"},          # invalid email
    {"learner_id": "L027", "name": "No Email", "email": ""},                       # missing email
]

enrolments, used = [], set()
weights = {"C101": 10, "C102": 7, "C103": 5, "C104": 6, "C105": 4, "C106": 3}
for _ in range(95):
    lid = f"L{random.randint(1, 25):03d}"
    cid = random.choices(list(weights), weights=list(weights.values()))[0]
    if (lid, cid) in used:
        continue
    used.add((lid, cid))
    month = random.choice([1, 2, 3, 5, 6, 7])         # April deliberately empty
    progress = random.choice([100, 100, 100, 75, 50, 25, 10, 0, 90, 60])
    rating = random.choice([3, 4, 4, 5, 5, None]) if progress >= 50 else random.choice([None, None, 2, 3])
    enrolments.append({"enrolment_id": f"E{len(enrolments)+1:04d}", "learner_id": lid, "course_id": cid,
                       "enrol_date": date(2025, month, random.randint(1, 28)).isoformat(),
                       "progress": progress, "rating": rating})

first_ok = enrolments[0]


def free_pair(cid):
    """A learner not yet enrolled in cid, so each bad row below fails for exactly one reason."""
    return next(f"L{i:03d}" for i in range(1, 26) if (f"L{i:03d}", cid) not in used)


enrolments += [
    {"learner_id": first_ok["learner_id"], "course_id": first_ok["course_id"], "enrol_date": "2025-02-02", "progress": 40, "rating": None},  # duplicate enrolment
    {"learner_id": "L003", "course_id": "", "enrol_date": "2025-02-03", "progress": 30, "rating": None},       # missing course id
    {"learner_id": "L004", "course_id": "C999", "enrol_date": "2025-02-03", "progress": 30, "rating": None},   # unknown course
    {"learner_id": free_pair("C104"), "course_id": "C104", "enrol_date": "2025-03-03", "progress": 140, "rating": None},  # progress > 100
    {"learner_id": free_pair("C105"), "course_id": "C105", "enrol_date": "2025-03-04", "progress": -5, "rating": None},   # progress < 0
    {"learner_id": free_pair("C106"), "course_id": "C106", "enrol_date": "31/02/2025", "progress": 20, "rating": None},   # bad date
    {"learner_id": "L026", "course_id": "C101", "enrol_date": "2025-03-05", "progress": 20, "rating": None},   # learner was rejected
]
(DATA / "learning_data.json").write_text(json.dumps(
    {"courses": courses, "learners": learners, "enrolments": enrolments}, indent=2), encoding="utf-8")
(DATA / "invalid_data.json").write_text('{"courses": [ {"course_id": "C101", "title": "Broken"', encoding="utf-8")
(DATA / "empty_data.json").write_text('{"courses": [], "learners": [], "enrolments": []}', encoding="utf-8")
print(f"Wrote {len(courses)} courses, {len(learners)} learners, {len(enrolments)} enrolments (+ invalid/empty samples)")
