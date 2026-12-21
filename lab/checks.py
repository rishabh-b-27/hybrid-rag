from unittest import TestCase
from unittest.mock import patch
import json
from lab.local import LAB
from lab.archive import ask,retrieve

class Search(TestCase):
    def test_search(self):
        for key, q, expected in json.loads((LAB / "questions.json").read_text()):
            hits = retrieve(q)
            self.assertEqual(hits[0]["id"] if hits else None, expected, key)

    @patch(
        "lab.archive.generate", return_value={"text": "7|Revenue rose by a billion."}
    )
    def test_bad_citation(self, _):
        result = ask("Leadership handover")
        self.assertFalse(result["generated"])
        self.assertIn(result["sources"][0]["quote"], result["answer"])
        self.assertNotIn("billion", result["answer"])

