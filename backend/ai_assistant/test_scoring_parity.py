"""Execute the unchanged frontend calculator with Node to verify backend parity."""

import json
from pathlib import Path
import random
import shutil
import subprocess
import unittest

from .data_service import DataService, weighted_position_score
from . import functions
from . import test_function_framework as framework_tests


def frontend(expression: str, payload):
    source = Path(__file__).resolve().parents[2] / "frontend/src/utils/liveabilityScore.js"
    script = f"import * as scoring from {json.dumps(source.as_uri())};" + """
        let input = '';
        for await (const chunk of process.stdin) input += chunk;
        const payload = JSON.parse(input);
    """ + f"console.log(JSON.stringify({expression}));"
    result = subprocess.run(["node", "--input-type=module", "-e", script],
                            input=json.dumps(payload), text=True, capture_output=True, check=True, timeout=20)
    return json.loads(result.stdout)


@unittest.skipUnless(shutil.which("node"), "Node is required only for frontend parity tests")
class FrontendParityTests(unittest.TestCase):
    def test_scores_match_frontend_for_rounding_weights_missing_and_exclusions(self):
        cases = [
            [{"a": 0, "b": 1}, {"a": 1, "b": 1}, ["a", "b"]],
            [{"a": 50, "b": 51}, {"a": 1, "b": 1}, ["a", "b"]],
            [{"a": 0.49999999999999994}, {"a": 1}, ["a"]],
            [{"a": 80, "b": None}, {"a": 3, "b": 5}, ["a", "b"]],
            [{"a": 80, "b": None}, {"a": 3, "b": 5}, ["a"]],
            [{"a": 20}, {}, ["a"]], [{}, {}, []],
            [{"a": 20}, {"a": 0}, ["a"]], [{"a": 20}, {"a": 6}, ["a"]],
            [{"a": 20}, {"a": 0.5}, ["a"]],
            [{"a": 0, "b": 100}, {"a": 5, "b": 3}, ["a", "b"]],
        ]
        rng = random.Random(2050)
        for _ in range(150):
            names = ["a", "b", "c"]
            cases.append([{key: rng.random() * 100 for key in names},
                          {key: rng.choice([1, 1.5, 2, 3, 4, 5]) for key in names}, names])
        expected = frontend("payload.map(x => scoring.calculateLiveabilityScore(...x))", cases)
        self.assertEqual([weighted_position_score(*case) for case in cases], expected)

    def test_full_recommendation_ranking_matches_frontend(self):
        fixture = framework_tests.QueryIntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        repository = fixture.repository
        service = DataService(repository)
        for weights, excluded in (({"housing": 2.5, "healthcare": 1}, []),
                                  ({"housing": 2, "healthcare": 1}, ["housing"]),
                                  ({"transport": 1}, [])):
            factors = [key for key in weights if key not in excluded]
            profiles = service.profiles([2026], service.areas, factors)
            areas = [{"sa2_code": row["sa2_code"], "km_from_cbd": repository.frontend_distances()[row["sa2_code"]],
                      "factor_scores": {key: detail["position"] for key, detail in row["factors"].items()}}
                     for row in profiles]
            expected = frontend("scoring.rankLiveabilityAreas(scoring.applyLiveabilityScores(payload.areas, payload.weights, payload.factors)).map(x => [x.sa2_code, x.liveability_score])",
                                {"areas": areas, "weights": weights, "factors": factors})
            result = functions.recommend_areas(2026, weights, excluded)
            self.assertEqual([[row["sa2_code"], row["recommendation_score"]] for row in result["recommendations"]], expected)


if __name__ == "__main__":
    unittest.main()
