import sys, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from learning import analysis, api_client, loader

DATA = {
    "courses": [
        {"course_id": "C101", "title": "Py", "category": "Programming", "level": "Beginner"},
        {"course_id": "C102", "title": "Pandas", "category": "Data Science", "level": "Intermediate"},
        {"course_id": "C103", "title": "Empty", "category": "Programming", "level": "Advanced"},
    ],
    "learners": [{"learner_id": f"L00{i}", "name": f"N{i}", "email": f"n{i}@x.com"} for i in (1, 2, 3)],
    "enrolments": [
        {"learner_id": "L001", "course_id": "C101", "enrol_date": "2025-01-05", "progress": 100, "rating": 5},
        {"learner_id": "L002", "course_id": "C101", "enrol_date": "2025-01-20", "progress": 50, "rating": 3},
        {"learner_id": "L003", "course_id": "C101", "enrol_date": "2025-03-02", "progress": 100},
        {"learner_id": "L001", "course_id": "C102", "enrol_date": "2025-03-10", "progress": 20},
    ],
}


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.clean = loader.clean_dataset(DATA)
        self.courses, self.learners, self.enrol = analysis.to_frames(self.clean)
        self.stats = analysis.course_stats(self.courses, self.enrol).set_index("course_id")

    def test_enrolments_and_completion(self):
        self.assertEqual(self.stats.loc["C101", "enrolments"], 3)
        self.assertEqual(self.stats.loc["C101", "completed"], 2)
        self.assertEqual(self.stats.loc["C101", "completion_rate"], 66.7)

    def test_average_rating_ignores_missing(self):
        self.assertEqual(self.stats.loc["C101", "avg_rating"], 4.0)

    def test_course_without_enrolments_included(self):
        self.assertEqual(self.stats.loc["C103", "enrolments"], 0)
        self.assertEqual(self.stats.loc["C103", "completion_rate"], 0.0)

    def test_ranking_order(self):
        ranked = analysis.course_stats(self.courses, self.enrol)
        self.assertEqual(list(ranked["course_id"]), ["C101", "C102", "C103"])

    def test_completion_rate_zero_division(self):
        self.assertEqual(analysis.completion_rate(0, 0), 0.0)

    def test_filter_courses_lambda(self):
        self.assertEqual(len(analysis.filter_courses(self.clean.courses, category="programming")), 2)
        self.assertEqual(len(analysis.filter_courses(self.clean.courses, "programming", "advanced")), 1)
        self.assertEqual(len(analysis.filter_courses(self.clean.courses)), 3)

    def test_monthly_trend_fills_gap(self):
        m = analysis.monthly_enrolments(self.enrol)
        self.assertEqual(list(m["month"]), ["2025-01", "2025-02", "2025-03"])
        self.assertEqual(list(m["enrolments"]), [2, 0, 2])

    def test_overall(self):
        o = analysis.overall(self.courses, self.learners, self.enrol)
        self.assertEqual((o["enrolments"], o["completed"], o["completion_rate"]), (4, 2, 50.0))

    def test_course_detail(self):
        info, members = analysis.course_detail("c101", self.courses, self.learners, self.enrol)
        self.assertEqual(info["title"], "Py")
        self.assertEqual(len(members), 3)
        self.assertEqual(analysis.course_detail("C999", self.courses, self.learners, self.enrol), (None, None))

    def test_no_enrolments(self):
        clean = loader.clean_dataset({**DATA, "enrolments": []})
        courses, learners, enrol = analysis.to_frames(clean)
        o = analysis.overall(courses, learners, enrol)
        self.assertEqual((o["enrolments"], o["completion_rate"], o["avg_rating"]), (0, 0.0, None))
        self.assertTrue(analysis.monthly_enrolments(enrol).empty)


class ApiTests(unittest.TestCase):
    def test_map_users(self):
        out = api_client.map_users([{"id": 3, "name": "X", "email": "x@y.com"}, {"name": "no id"}])
        self.assertEqual(out, [{"learner_id": "L003", "name": "X", "email": "x@y.com"}])

    def test_network_failure_is_wrapped(self):
        import requests
        with mock.patch("requests.get", side_effect=requests.ConnectionError("offline")):
            with self.assertRaises(api_client.ApiError):
                api_client.fetch_learners()


if __name__ == "__main__":
    unittest.main()
