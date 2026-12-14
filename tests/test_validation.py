import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from learning import validation as v


class ValidationTests(unittest.TestCase):
    def test_valid_email(self):
        self.assertEqual(v.email(" Aarav.K@Example.com "), "aarav.k@example.com")

    def test_invalid_emails(self):
        for bad in ["not-an-email", "a@b", "@x.com", "a b@x.com", ""]:
            with self.assertRaises(v.ValidationError, msg=bad):
                v.email(bad)

    def test_course_id(self):
        self.assertEqual(v.course_id("c101"), "C101")
        for bad in ["", None, "101", "C1", "CC101"]:
            with self.assertRaises(v.ValidationError, msg=str(bad)):
                v.course_id(bad)

    def test_learner_id(self):
        self.assertEqual(v.learner_id("l007"), "L007")
        with self.assertRaises(v.ValidationError):
            v.learner_id("X7")

    def test_progress_bounds(self):
        self.assertEqual(v.progress(0), 0)
        self.assertEqual(v.progress("100"), 100)
        for bad in [-1, 100.5, 140, "abc", ""]:
            with self.assertRaises(v.ValidationError, msg=str(bad)):
                v.progress(bad)

    def test_rating_optional(self):
        self.assertIsNone(v.rating(None))
        self.assertEqual(v.rating("4"), 4)
        with self.assertRaises(v.ValidationError):
            v.rating(6)

    def test_date(self):
        self.assertEqual(v.date("2025-02-28"), "2025-02-28")
        with self.assertRaises(v.ValidationError):
            v.date("2025-02-30")


if __name__ == "__main__":
    unittest.main()
