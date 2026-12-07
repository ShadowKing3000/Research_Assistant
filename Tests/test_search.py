import unittest

from src.research_assistant.models import Paper
from src.research_assistant.search import search_papers


class SearchPapersTests(unittest.TestCase):
    def setUp(self):
        self.papers = [
            Paper(
                paper_title="Reinforcement Learning for Robotic Manipulation",
                domain="Robotics",
                methods=["Reinforcement learning"],
            ),
            Paper(
                paper_title="Language Models for Scientific Writing",
                domain="Natural language processing",
                methods=["Transformer"],
            ),
        ]

    def test_search_finds_a_matching_paper(self):
        results = search_papers(self.papers, "robot")

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0].paper_title,
            "Reinforcement Learning for Robotic Manipulation",
        )

    def test_search_returns_no_results_when_nothing_matches(self):
        results = search_papers(self.papers, "ocean")

        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()