
import unittest
from unittest.mock import patch

from app import app


class AskTests(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def ask(self, body):
        return self.client.post("/ask", json=body)

    def test_empty_question(self):
        self.assertEqual(
            self.ask({"question": "  "}).status_code, 400
        )

    def test_question_is_not_text(self):
        self.assertEqual(
            self.ask({"question": 123}).status_code, 400
        )

    def test_body_is_not_an_object(self):
        self.assertEqual(
            self.ask(["hello"]).status_code, 400
        )

    @patch("app.semantic_search", return_value=[])
    def test_no_documents(self, _):
        self.assertEqual(
            self.ask({"question": "hi"}).json["sources"], []
        )

    @patch("app.semantic_search")
    def test_low_score_uses_fallback(self, search):
        search.return_value = [
            {"filename": "a.txt", "text": "x", "score": 0.2}
        ]
        self.assertIn(
            "couldn't find",
            self.ask({"question": "hi"}).json["answer"]
        )

    @patch("app.semantic_search")
    def test_good_match_returns_source(self, search):
        search.return_value = [
            {"filename": "a.txt", "text": "x", "score": 0.9}
        ]
        self.assertEqual(
            self.ask({"question": "hi"}).json["sources"], ["a.txt"]
        )

    @patch("app.semantic_search", side_effect=RuntimeError("boom"))
    def test_search_failure(self, _):
        self.assertEqual(
            self.ask({"question": "hi"}).status_code, 500
        )


if __name__ == "__main__":
    unittest.main()
