"""dedupe_postings: one copy per link, and the order kept."""
import unittest

import internship_searcher


def posting(link, title="Data Intern"):
    return {"title": title, "company": "Acme", "link": link}


class DedupePostingsTests(unittest.TestCase):
    def test_two_identical_links_keep_the_first(self):
        kept = internship_searcher.dedupe_postings([
            posting("https://internshala.com/internship/1", "First"),
            posting("https://internshala.com/internship/1", "Second"),
        ])
        self.assertEqual([item["title"] for item in kept], ["First"])

    def test_a_query_string_does_not_make_a_new_posting(self):
        kept = internship_searcher.dedupe_postings([
            posting("https://internshala.com/internship/2"),
            posting("https://internshala.com/internship/2?utm_source=feed"),
        ])
        self.assertEqual(len(kept), 1)

    def test_a_trailing_slash_and_a_www_prefix_are_the_same_link(self):
        kept = internship_searcher.dedupe_postings([
            posting("https://www.internshala.com/internship/3/"),
            posting("http://internshala.com/internship/3"),
        ])
        self.assertEqual(len(kept), 1)

    def test_a_fragment_is_ignored(self):
        kept = internship_searcher.dedupe_postings([
            posting("https://example.com/job/4#apply"),
            posting("https://example.com/job/4"),
        ])
        self.assertEqual(len(kept), 1)

    def test_different_links_are_all_kept(self):
        kept = internship_searcher.dedupe_postings([
            posting("https://example.com/job/5"),
            posting("https://example.com/job/6"),
        ])
        self.assertEqual(len(kept), 2)

    def test_postings_without_a_link_are_kept(self):
        kept = internship_searcher.dedupe_postings([
            posting(""),
            posting(None),
            {"title": "No link at all"},
        ])
        self.assertEqual(len(kept), 3)

    def test_a_live_posting_is_matched_on_its_url(self):
        kept = internship_searcher.dedupe_postings([
            {"title": "One", "url": "https://internshala.com/internship/detail/9"},
            {"title": "Two", "url": "https://internshala.com/internship/detail/9?ref=feed"},
        ])
        self.assertEqual([item["title"] for item in kept], ["One"])

    def test_an_empty_list_stays_empty(self):
        self.assertEqual(internship_searcher.dedupe_postings([]), [])

    def test_none_is_accepted(self):
        self.assertEqual(internship_searcher.dedupe_postings(None), [])

    def test_the_order_of_the_kept_postings_does_not_change(self):
        kept = internship_searcher.dedupe_postings([
            posting("https://example.com/job/7", "Seven"),
            posting("https://example.com/job/8", "Eight"),
            posting("https://example.com/job/7", "Seven again"),
        ])
        self.assertEqual([item["title"] for item in kept], ["Seven", "Eight"])


if __name__ == "__main__":
    unittest.main()
