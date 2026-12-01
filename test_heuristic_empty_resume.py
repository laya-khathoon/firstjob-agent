import unittest

from resume_parser import heuristic_analysis


class HeuristicEmptyResumeTests(unittest.TestCase):
    def test_empty_text_gives_no_skills_and_beginner(self):
        result = heuristic_analysis("", None)
        self.assertEqual(result["skills"], [])
        self.assertEqual(result["search_keywords"], [])
        self.assertEqual(result["level"], "beginner")

    def test_none_role_areas_is_the_same_as_empty(self):
        text = "python sql"
        self.assertEqual(heuristic_analysis(text, None), heuristic_analysis(text, []))


if __name__ == "__main__":
    unittest.main()
