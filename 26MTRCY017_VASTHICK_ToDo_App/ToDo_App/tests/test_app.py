import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import create_app


class TodoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.client = create_app(os.path.join(self.tmp.name, "t.db")).test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, title="Write report", priority="High", due=""):
        return self.client.post("/add", data={"title": title, "priority": priority, "due": due})

    def page(self, query=""):
        return self.client.get("/" + query).get_data(as_text=True)

    def test_add(self):
        self.assertEqual(self.add().status_code, 302)
        self.assertIn("Write report", self.page())

    def test_empty_title_rejected(self):
        self.assertEqual(self.add(title="   ").status_code, 400)

    def test_bad_date_rejected(self):
        self.assertEqual(self.add(due="tomorrow").status_code, 400)

    def test_toggle_and_filter(self):
        self.add()
        self.client.post("/toggle/1")
        self.assertIn("Write report", self.page("?show=done"))
        self.assertNotIn("Write report", self.page("?show=pending"))

    def test_edit(self):
        self.add()
        self.client.post("/edit/1", data={"title": "Record demo", "priority": "Low", "due": ""})
        self.assertIn("Record demo", self.page())

    def test_delete(self):
        self.add()
        self.client.post("/delete/1")
        self.assertIn("No tasks here.", self.page())

    def test_missing_task(self):
        self.assertEqual(self.client.post("/delete/99").status_code, 404)


if __name__ == "__main__":
    unittest.main()
