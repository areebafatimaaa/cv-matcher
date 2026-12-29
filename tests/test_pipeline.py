import unittest

from chunk import split_into_chunks
from evaluate import compare
from judge import Verdict
from redact import keep_sections, mask
from score import calculate_score, final_status, is_verified


class RedactionTests(unittest.TestCase):
    def test_contact_details_are_masked(self):
        line = "jane@example.com | +852 9123 4567 | github.com/janedoe"
        self.assertEqual(mask(line), "[EMAIL] | [PHONE] | [LINK]")

    def test_dates_and_grades_survive(self):
        line = "August 2025 - June 2029, 2025-2029, GPA 3.88/4.30, SAT 760"
        self.assertEqual(mask(line), line)

    def test_header_and_references_are_dropped(self):
        text = "Jane Doe\nEducation\nFake Uni\nReferences\nFake Referee"
        self.assertEqual(keep_sections(text), "Education\nFake Uni")


class ChunkingTests(unittest.TestCase):
    def test_wrapped_line_is_joined_and_title_is_kept(self):
        text = (
            "Experience\n"
            "   Fake Co - Intern              Hong Kong\n"
            "       •  Built a dashboard for the sales\n"
            "         team in React           Jul 2026\n"
        )
        expected = {
            "section": "Experience",
            "entry": "Fake Co - Intern",
            "text": "Built a dashboard for the sales team in React",
        }
        self.assertEqual(split_into_chunks(text), [expected])

    def test_each_skills_line_is_its_own_chunk(self):
        text = "Additional Information\n   Tools:  Git, Linux\n   (WSL)\n   Interests:  reading"
        texts = [chunk["text"] for chunk in split_into_chunks(text)]
        self.assertEqual(texts, ["Tools: Git, Linux (WSL)", "Interests: reading"])


class VerificationTests(unittest.TestCase):
    chunks = [{"text": "learnedSQLon the job", "entry": "Fake Uni - BSc"}]

    def test_real_quote_passes_despite_missing_spaces(self):
        self.assertTrue(is_verified("learned SQL on the job", self.chunks))

    def test_invented_and_empty_quotes_fail(self):
        self.assertFalse(is_verified("Led a team of ten", self.chunks))
        self.assertFalse(is_verified("  ", self.chunks))

    def test_invented_quote_counts_as_missing(self):
        verdict = Verdict(status="met", evidence="demonstrated", quote="Led a team")
        self.assertEqual(final_status(verdict, self.chunks), ("missing", True))


class ScoreTests(unittest.TestCase):
    def test_weighted_score(self):
        results = [
            ("must_have", "met"),
            ("must_have", "partial"),
            ("nice_to_have", "missing"),
        ]
        self.assertEqual(calculate_score(results), 60)


class EvaluationTests(unittest.TestCase):
    def test_counts_direction_of_disagreements(self):
        pairs = [("met", "met"), ("missing", "partial"), ("met", "missing")]
        expected = {"agree": 1, "too generous": 1, "too strict": 1}
        self.assertEqual(compare(pairs), expected)


if __name__ == "__main__":
    unittest.main()
