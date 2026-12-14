"""Field validators using regular expressions. Each returns a cleaned value or raises ValidationError."""
import re
from datetime import datetime

COURSE_ID_RE = re.compile(r"^C\d{3}$")
LEARNER_ID_RE = re.compile(r"^L\d{3,}$")
EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


class ValidationError(ValueError):
    """Raised for a malformed record."""


def _text(value) -> str:
    return "" if value is None else str(value).strip()


def course_id(value) -> str:
    cid = _text(value).upper()
    if not cid:
        raise ValidationError("missing course_id")
    if not COURSE_ID_RE.match(cid):
        raise ValidationError(f"invalid course_id '{cid}' (expected like C101)")
    return cid


def learner_id(value) -> str:
    lid = _text(value).upper()
    if not lid:
        raise ValidationError("missing learner_id")
    if not LEARNER_ID_RE.match(lid):
        raise ValidationError(f"invalid learner_id '{lid}' (expected like L001)")
    return lid


def email(value) -> str:
    mail = _text(value).lower()
    if not mail:
        raise ValidationError("missing email")
    if not EMAIL_RE.match(mail):
        raise ValidationError(f"invalid email '{mail}'")
    return mail


def progress(value) -> float:
    text = _text(value)
    if not text:
        raise ValidationError("missing progress")
    try:
        pct = float(text)
    except ValueError:
        raise ValidationError(f"progress '{text}' is not a number")
    if not 0 <= pct <= 100:
        raise ValidationError(f"progress must be between 0 and 100, got {pct}")
    return pct


def rating(value):
    """Optional 1-5 rating; blank/None means 'no feedback'."""
    text = _text(value)
    if not text:
        return None
    try:
        r = float(text)
    except ValueError:
        raise ValidationError(f"rating '{text}' is not a number")
    if not 1 <= r <= 5:
        raise ValidationError(f"rating must be between 1 and 5, got {r}")
    return r


def date(value) -> str:
    text = _text(value)
    if not text:
        raise ValidationError("missing date")
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValidationError(f"invalid date '{text}' (expected YYYY-MM-DD)")
