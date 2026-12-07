import json
import unittest

from src.research_assistant.ollama_client import parse_analysis


class ParseAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.abstract = (
            "The robot was trained in simulation. "
            "It achieved a 75 percent success rate."
        )

    def test_parses_lists_and_keeps_verbatim_evidence(self):
        content = json.dumps(
            {
                "methodology": ["Simulation training"],
                "findings": ["75 percent success rate"],
                "limitations": [],
                "evidence": [
                    {
                        "label": "Result",
                        "excerpt": "It achieved a 75 percent success rate.",
                    }
                ],
            }
        )

        analysis = parse_analysis(content, self.abstract)

        self.assertEqual(analysis.methodology, ["Simulation training"])
        self.assertEqual(len(analysis.evidence), 1)
        self.assertEqual(analysis.evidence[0].source_location, "Abstract")

    def test_discards_evidence_not_found_in_the_source(self):
        content = json.dumps(
            {
                "methodology": [],
                "findings": [],
                "limitations": [],
                "evidence": [
                    {"label": "Unsupported", "excerpt": "Made-up evidence."}
                ],
            }
        )

        analysis = parse_analysis(content, self.abstract)

        self.assertEqual(analysis.evidence, [])


if __name__ == "__main__":
    unittest.main()
