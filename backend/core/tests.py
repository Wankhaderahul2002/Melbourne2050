from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .liveability_constants import DEFAULT_WEIGHTS
from .liveability_service import calculate_area_liveability, calculate_weighted_average


class LiveabilityApiTests(APITestCase):
    def test_config_endpoint_success(self):
        response = self.client.get(reverse("liveability-config"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        data = response.data["data"]
        self.assertEqual(data["current_year"], 2026)
        self.assertEqual(data["supported_years"], [2026, 2030, 2035, 2040, 2045, 2050])
        self.assertTrue(data["is_mock"])
        self.assertEqual(
            [factor["key"] for factor in data["factors"]],
            ["population", "housing", "climate"],
        )

        for factor in data["factors"]:
            self.assertEqual(factor["weight"]["min"], 1)
            self.assertEqual(factor["weight"]["max"], 5)
            self.assertEqual(factor["weight"]["default"], 3)

    def test_calculation_success_with_default_weights(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": DEFAULT_WEIGHTS,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        data = response.data["data"]
        self.assertEqual(data["year"], 2035)
        self.assertEqual(data["weights"], DEFAULT_WEIGHTS)
        self.assertTrue(data["is_mock"])
        self.assertGreater(len(data["areas"]), 0)

        area = data["areas"][0]
        self.assertEqual(area["factor_scores"], {
            "population": 50,
            "housing": 50,
            "climate": 50,
        })
        self.assertEqual(area["weights"], DEFAULT_WEIGHTS)
        self.assertEqual(area["liveability_score"], 50.0)

    def test_calculation_success_with_different_valid_weights(self):
        weights = {
            "population": 3,
            "housing": 4,
            "climate": 2,
        }

        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2040,
                "weights": weights,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["weights"], weights)
        self.assertEqual(response.data["data"]["areas"][0]["liveability_score"], 50.0)

    def test_missing_year(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {"weights": DEFAULT_WEIGHTS},
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("year", response.data["error"]["details"])

    def test_unsupported_year(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2027,
                "weights": DEFAULT_WEIGHTS,
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("year", response.data["error"]["details"])

    def test_missing_weights(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {"year": 2035},
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("weights", response.data["error"]["details"])

    def test_missing_one_required_factor(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": {
                    "population": 3,
                    "housing": 4,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("climate", response.data["error"]["details"]["weights"])

    def test_extra_factor(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": {
                    "population": 3,
                    "housing": 4,
                    "climate": 2,
                    "transport": 5,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("transport", response.data["error"]["details"]["weights"])

    def test_weight_below_one(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": {
                    "population": 0,
                    "housing": 4,
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("population", response.data["error"]["details"]["weights"])

    def test_weight_above_five(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": {
                    "population": 3,
                    "housing": 6,
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("housing", response.data["error"]["details"]["weights"])

    def test_non_integer_weight(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": {
                    "population": 3,
                    "housing": "4",
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("housing", response.data["error"]["details"]["weights"])

    def test_boolean_weight(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": {
                    "population": True,
                    "housing": 4,
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("population", response.data["error"]["details"]["weights"])

    def test_malformed_request_shape(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            [2035, DEFAULT_WEIGHTS],
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("non_field_errors", response.data["error"]["details"])

    def assert_validation_error(self, response):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error"]["status"], status.HTTP_400_BAD_REQUEST)


class LiveabilityServiceTests(APITestCase):
    def test_dummy_weighted_average_function(self):
        score = calculate_weighted_average(
            {
                "population": 10,
                "housing": 20,
                "climate": 30,
            },
            {
                "population": 1,
                "housing": 1,
                "climate": 2,
            },
        )

        self.assertEqual(score, 22.5)

    def test_all_50_mock_scores_produce_50_for_valid_weight_combinations(self):
        weight_combinations = [
            {"population": 1, "housing": 1, "climate": 1},
            {"population": 5, "housing": 1, "climate": 1},
            {"population": 1, "housing": 5, "climate": 1},
            {"population": 1, "housing": 1, "climate": 5},
            {"population": 3, "housing": 4, "climate": 2},
            {"population": 5, "housing": 5, "climate": 5},
        ]

        for weights in weight_combinations:
            with self.subTest(weights=weights):
                areas = calculate_area_liveability(2050, weights)

                for area in areas:
                    self.assertEqual(area["factor_scores"], {
                        "population": 50,
                        "housing": 50,
                        "climate": 50,
                    })
                    self.assertEqual(area["liveability_score"], 50.0)
