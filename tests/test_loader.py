import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from learning import loader

BASE = {
    "courses": [{"course_id": "C101", "title": "Py", "category": "programming", "level": "beginner"}],
    "learners": [{"learner_id": "L001", "name": "A", "email": "a@x.com"}],
    "enrolments": [{"learner_id": "L001", "course_id": "C101", "enrol_date": "2025-01-01", "progress": 50}],
}


def clone(**over):
    d = json.loads(json.dumps(BASE))
    d.update(over)
    return d


class CleanTests(unittest.TestCase):
    def test_good_data_kept(self):
        c = loader.clean_dataset(BASE)
        self.assertEqual((len(c.courses), len(c.learners), len(c.enrolments), len(c.rejected)), (1, 1, 1, 0))
        self.assertEqual(c.courses[0]["category"], "Programming")     # normalised

    def test_duplicate_enrolment(self):
        e = BASE["enrolments"][0]
        c = loader.clean_dataset(clone(enrolments=[e, dict(e, progress=80)]))
        self.assertEqual(len(c.enrolments), 1)
        self.assertIn("duplicate enrolment", c.rejected[0][2])

    def test_missing_course_id(self):
        c = loader.clean_dataset(clone(enrolments=[dict(BASE["enrolments"][0], course_id="")]))
        self.assertEqual(len(c.enrolments), 0)
        self.assertIn("missing course_id", c.rejected[0][2])

    def test_progress_out_of_range(self):
        bad = [dict(BASE["enrolments"][0], progress=p) for p in (-5, 101)]
        c = loader.clean_dataset(clone(enrolments=bad))
        self.assertEqual((len(c.enrolments), len(c.rejected)), (0, 2))

    def test_unknown_learner_and_course(self):
        e = BASE["enrolments"][0]
        c = loader.clean_dataset(clone(enrolments=[dict(e, learner_id="L099"), dict(e, course_id="C999")]))
        self.assertEqual(len(c.rejected), 2)

    def test_invalid_email_learner_rejected(self):
        c = loader.clean_dataset(clone(learners=[{"learner_id": "L001", "name": "A", "email": "oops"}]))
        self.assertEqual(len(c.learners), 0)
        self.assertEqual(len(c.enrolments), 0)        # its enrolment is rejected too

    def test_extra_learners_merged(self):
        c = loader.clean_dataset(BASE, extra_learners=[{"learner_id": "L002", "name": "B", "email": "b@x.com"}])
        self.assertEqual(len(c.learners), 2)


class FileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def write(self, name, text):
        p = self.tmp / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_invalid_json(self):
        with self.assertRaisesRegex(loader.DatasetError, "not valid JSON"):
            loader.load_dataset(self.write("bad.json", '{"courses": ['))

    def test_missing_file(self):
        with self.assertRaisesRegex(loader.DatasetError, "file not found"):
            loader.load_dataset(self.tmp / "nope.json")

    def test_empty_dataset(self):
        with self.assertRaisesRegex(loader.DatasetError, "empty"):
            loader.load_dataset(self.write("e.json", '{"courses": [], "learners": [], "enrolments": []}'))

    def test_wrong_root_type(self):
        with self.assertRaises(loader.DatasetError):
            loader.load_dataset(self.write("list.json", "[1, 2, 3]"))

    def test_load_valid_file(self):
        c = loader.load_dataset(self.write("ok.json", json.dumps(BASE)))
        self.assertEqual(len(c.enrolments), 1)


if __name__ == "__main__":
    unittest.main()
