import unittest

from resume_parser import heuristic_analysis


class HeuristicSkillScanTests(unittest.TestCase):
    def test_skills_are_found_in_any_case(self):
        result = heuristic_analysis("PYTHON and Docker", [])
        self.assertIn("python", result["skills"])
        self.assertIn("docker", result["skills"])

    def test_fallback_fields_are_empty_and_marked(self):
        result = heuristic_analysis("nothing useful here", [])
        self.assertEqual(result["source"], "fallback")
        self.assertEqual(result["projects"], [])
        self.assertEqual(result["summary"], "")


if __name__ == "__main__":
    unittest.main()
