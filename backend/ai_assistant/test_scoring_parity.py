"""Regression tests for the Iteration 3 single-source scoring contract."""

import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from . import service
from .model_context import select_tools


def reply(text="ok"):
    return SimpleNamespace(id="interaction-1", steps=[], output_text=text)


class PersonalisedScoringBoundaryTests(unittest.TestCase):
    def test_personalised_requests_never_receive_recommendation_calculator(self):
        for message in (
            "Where should I live?",
            "Recommend three areas with transport priority 5",
            "Why is Box Hill in my Top 5?",
            "Compare my Top 5 recommendations",
            "Explain my personalised liveability score and rank",
        ):
            with self.subTest(message=message):
                names = {tool["name"] for tool in select_tools(message, {})}
                self.assertNotIn("recommend_areas", names)

    def test_neutral_data_changes_do_not_replace_frontend_score_or_rank(self):
        context = {"results": {"areas": [{
            "area_name": "Box Hill",
            "liveability_score": 74,
            "rank": 8,
            "factor_matches": {"housing": 42},
        }]}}
        client = Mock()
        client.interactions.create.return_value = reply(
            "The supplied score is 74 and rank is 8."
        )
        with patch.object(service, "execute_function") as execute:
            result, _ = service.chat(
                "Explain my personalised score and rank",
                {"frontend_context": context},
                client,
            )
        execute.assert_not_called()
        self.assertEqual(result["data"], None)
        submitted = client.interactions.create.call_args.kwargs["input"]
        encoded = submitted[submitted.index("{"):]
        self.assertEqual(json.loads(encoded), context)


if __name__ == "__main__":
    unittest.main()
