"""Skill detection matches whole words, not fragments inside other words."""
import unittest
from unittest import mock

import resume_parser
from resume_parser import find_skills, heuristic_analysis


class SkillBoundaryTests(unittest.TestCase):
    def test_excellent_does_not_earn_excel(self):
        self.assertNotIn("excel", find_skills("excellent communication and contact"))

    def test_javascript_does_not_also_earn_java(self):
        skills = find_skills("I write JavaScript every day")
        self.assertIn("javascript", skills)
        self.assertNotIn("java", skills)

    def test_mysql_does_not_also_earn_sql(self):
        skills = find_skills("MySQL and a bit of Postgres")
        self.assertIn("mysql", skills)
        self.assertNotIn("sql", skills)

    def test_a_lone_c_is_not_found_inside_ordinary_words(self):
        self.assertNotIn("c", find_skills("contact, education, certificate"))

    def test_symbols_and_dots_still_match(self):
        self.assertIn("c++", find_skills("C++ and C#"))
        self.assertIn("node", find_skills("Node.js services"))
        self.assertIn("scikit-learn", find_skills("scikit-learn pipelines"))

    def test_multi_word_skills_are_found(self):
        skills = find_skills("Machine learning, data analysis and prompt engineering")
        self.assertEqual(skills, ["machine learning", "data analysis", "prompt engineering"])

    def test_order_follows_the_known_skill_list(self):
        skills = find_skills("pandas, python, numpy")
        self.assertEqual(skills, ["python", "pandas", "numpy"])

    def test_the_level_guess_uses_the_corrected_count(self):
        result = heuristic_analysis("excellent communication, contact, certificate", [])
        self.assertEqual(result["skills"], [])
        self.assertEqual(result["level"], "beginner")

    def test_a_patched_skill_list_is_used_straight_away(self):
        with mock.patch.object(resume_parser, "KNOWN_SKILLS", ["cooking"]):
            self.assertEqual(find_skills("I enjoy cooking"), ["cooking"])


if __name__ == "__main__":
    unittest.main()
