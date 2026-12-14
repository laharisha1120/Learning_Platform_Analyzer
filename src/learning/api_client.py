"""Optional: fetch demo learners from a public API (needs the 'requests' package and internet).

Uses JSONPlaceholder (https://jsonplaceholder.typicode.com/users) as a demo source.
Users are mapped to learner records: id 1 -> L001, name, email.
"""
from .logger import get_logger

log = get_logger()
API_URL = "https://jsonplaceholder.typicode.com/users"


class ApiError(Exception):
    pass


def map_users(users: list) -> list:
    """Convert API user objects into learner dicts (pure function, easy to test)."""
    return [{"learner_id": f"L{int(u['id']):03d}", "name": u.get("name", ""), "email": u.get("email", "")}
            for u in users if "id" in u]


def fetch_learners(url: str = API_URL, timeout: int = 10) -> list:
    try:
        import requests
    except ImportError:
        raise ApiError("the 'requests' package is not installed (pip install requests)")
    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        learners = map_users(resp.json())
    except requests.RequestException as exc:
        log.error("API call failed: %s", exc)
        raise ApiError(f"API request failed: {exc}")
    except ValueError as exc:
        raise ApiError(f"API returned invalid JSON: {exc}")
    log.info("fetched %d learners from %s", len(learners), url)
    return learners
