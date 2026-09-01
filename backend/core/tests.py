from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .area_data import get_area_records
from .liveability_service import calculate_area_liveability, calculate_weighted_average


VALID_WEIGHTS = {
    "population": 3,
    "housing": 3,
    "climate": 3,
}


class HomeApiTests(APITestCase):
    def test_home_endpoint_returns_success_response(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertIn("data", response.data)

    def test_home_endpoint_returns_all_top_level_fields(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            list(response.data["data"]),
            [
                "project_name",
                "data_label",
                "start_year",
                "end_year",
                "hero",
                "dimensions",
                "tutorial",
                "discovery_cards",
            ],
        )
        self.assertEqual(response.data["data"]["end_year"], 2052)

    def test_home_endpoint_returns_dimensions_in_order(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.data["data"]["dimensions"],
            [
                {
                    "key": "population",
                    "label": "Population & growth",
                },
                {
                    "key": "housing",
                    "label": "Housing",
                },
                {
                    "key": "climate",
                    "label": "Climate & environment",
                },
            ],
        )

    def test_home_endpoint_returns_tutorial_steps_in_order(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.data["data"]["tutorial"]["steps"],
            [
                "Adjust requirements",
                "Choose a year",
                "Select an area",
            ],
        )

    def test_home_endpoint_media_url_is_empty_string(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.data["data"]["tutorial"]["media_url"], "")

    def test_home_endpoint_returns_discovery_cards_in_order(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.data["data"]["discovery_cards"],
            [
                {
                    "order": 1,
                    "title": "Find areas that fit you",
                    "description": (
                        "Set your requirements to explore Melbourne areas "
                        "that match your priorities."
                    ),
                },
                {
                    "order": 2,
                    "title": "Understand each area",
                    "description": (
                        "Compare population, housing and climate conditions "
                        "across Melbourne."
                    ),
                },
                {
                    "order": 3,
                    "title": "Look ahead to 2050",
                    "description": (
                        "Explore how Melbourne’s liveability conditions are "
                        "projected to change toward 2050."
                    ),
                },
            ],
        )

    def test_home_endpoint_rejects_non_get_method(self):
        response = self.client.post(reverse("home"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_repeated_home_get_requests_do_not_mutate_content(self):
        first_response = self.client.get(reverse("home"))
        first_response.data["data"]["dimensions"][0]["label"] = "Changed"
        first_response.data["data"]["tutorial"]["steps"].append("Changed")

        second_response = self.client.get(reverse("home"))

        self.assertEqual(
            second_response.data["data"]["dimensions"][0]["label"],
            "Population & growth",
        )
        self.assertEqual(
            second_response.data["data"]["tutorial"]["steps"],
            [
                "Adjust requirements",
                "Choose a year",
                "Select an area",
            ],
        )


class LiveabilityApiTests(APITestCase):
    def test_areas_endpoint_returns_feature_collection(self):
        response = self.client.get(reverse("liveability-areas"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"]["type"], "FeatureCollection")

    def test_areas_endpoint_returns_all_csv_features(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]

        self.assertEqual(len(features), 361)
        self.assertEqual(len(features), len(get_area_records()))

    def test_areas_endpoint_first_feature_matches_csv_contract(self):
        response = self.client.get(reverse("liveability-areas"))
        feature = response.data["data"]["features"][0]
        properties = feature["properties"]

        self.assertEqual(feature["id"], "206011106")
        self.assertEqual(properties["sa2_code"], "206011106")
        self.assertEqual(properties["asgs_code"], "206011106")
        self.assertEqual(properties["name"], "Brunswick East")

    def test_areas_endpoint_flinders_feature_matches_csv_contract(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]
        feature = next(
            feature
            for feature in features
            if feature["properties"]["sa2_code"] == "214021378"
        )

        self.assertEqual(feature["properties"]["name"], "Flinders")
        self.assertEqual(feature["geometry"]["type"], "MultiPolygon")

    def test_areas_endpoint_returns_unique_sa2_codes(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]
        sa2_codes = [
            feature["properties"]["sa2_code"]
            for feature in features
        ]

        self.assertEqual(len(sa2_codes), 361)
        self.assertEqual(len(set(sa2_codes)), 361)
        self.assertTrue(all(sa2_codes))

    def test_areas_endpoint_keeps_asgs_code_as_sa2_alias(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]

        for feature in features:
            with self.subTest(feature_id=feature["id"]):
                properties = feature["properties"]
                self.assertEqual(properties["asgs_code"], properties["sa2_code"])

    def test_areas_endpoint_preserves_csv_metadata(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]
        records = get_area_records()

        for feature, record in zip(features, records):
            with self.subTest(sa2_code=record["sa2_code"]):
                properties = feature["properties"]
                self.assertEqual(feature["id"], record["sa2_code"])
                self.assertEqual(properties["area_id"], record["area_id"])
                self.assertEqual(properties["asgs_code"], record["sa2_code"])
                self.assertEqual(properties["sa2_code"], record["sa2_code"])
                self.assertEqual(properties["name"], record["name"])
                self.assertEqual(properties["short_name"], record["short_name"])
                self.assertEqual(properties["region"], record["region"])

    def test_areas_endpoint_returns_numeric_csv_values_as_numbers(self):
        response = self.client.get(reverse("liveability-areas"))
        properties = response.data["data"]["features"][0]["properties"]

        for field_name in [
            "centroid_lat",
            "centroid_lon",
            "area_sqkm",
            "km_from_cbd",
        ]:
            with self.subTest(field_name=field_name):
                self.assertIsInstance(properties[field_name], float)

    def test_areas_endpoint_preserves_supplied_geojson_geometry(self):
        response = self.client.get(reverse("liveability-areas"))
        first_feature = response.data["data"]["features"][0]
        first_record = get_area_records()[0]

        self.assertEqual(first_feature["geometry"], first_record["geometry"])

    def test_areas_endpoint_accepts_polygon_and_multipolygon_geometries(self):
        response = self.client.get(reverse("liveability-areas"))
        geometry_types = {
            feature["geometry"]["type"]
            for feature in response.data["data"]["features"]
        }

        self.assertEqual(geometry_types, {"Polygon", "MultiPolygon"})

    def test_areas_endpoint_rejects_non_get_method(self):
        response = self.client.post(reverse("liveability-areas"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertFalse(response.data["success"])
        self.assertEqual(
            response.data["error"]["status"],
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_config_endpoint_success(self):
        response = self.client.get(reverse("liveability-config"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        data = response.data["data"]
        self.assertEqual(data["current_year"], 2026)
        self.assertEqual(
            data["supported_years"],
            [2026, 2027, 2032, 2037, 2042, 2047, 2052],
        )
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
                "year": 2037,
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        data = response.data["data"]
        self.assertEqual(data["year"], 2037)
        self.assertEqual(data["weights"], VALID_WEIGHTS)
        self.assertTrue(data["is_mock"])
        self.assertEqual(len(data["areas"]), 361)

        area = data["areas"][0]
        self.assertEqual(area["asgs_code"], area["sa2_code"])
        self.assertEqual(area["factor_scores"], {
            "population": 50,
            "housing": 50,
            "climate": 50,
        })
        self.assertEqual(area["weights"], VALID_WEIGHTS)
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
                "year": 2037,
                "weights": weights,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["weights"], weights)
        self.assertEqual(response.data["data"]["areas"][0]["liveability_score"], 50.0)

    def test_calculation_returns_sa2_code(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2037,
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        area = response.data["data"]["areas"][0]
        self.assertIn("sa2_code", area)
        self.assertEqual(area["sa2_code"], get_area_records()[0]["sa2_code"])
        self.assertEqual(area["asgs_code"], area["sa2_code"])

    def test_areas_and_calculation_return_same_sa2_codes(self):
        areas_response = self.client.get(reverse("liveability-areas"))
        calculation_response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2037,
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        area_sa2_codes = {
            feature["properties"]["sa2_code"]
            for feature in areas_response.data["data"]["features"]
        }
        calculation_sa2_codes = {
            area["sa2_code"]
            for area in calculation_response.data["data"]["areas"]
        }

        self.assertEqual(area_sa2_codes, calculation_sa2_codes)

    def test_each_confirmed_year_is_accepted(self):
        for year in [2026, 2027, 2032, 2037, 2042, 2047, 2052]:
            with self.subTest(year=year):
                response = self.client.post(
                    reverse("liveability-calculate"),
                    {
                        "year": year,
                        "weights": VALID_WEIGHTS,
                    },
                    format="json",
                )

                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual(response.data["data"]["year"], year)

    def test_missing_year(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {"weights": VALID_WEIGHTS},
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("year", response.data["error"]["details"])

    def test_unsupported_year(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2028,
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("year", response.data["error"]["details"])

    def test_previously_supported_year_is_rejected(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2035,
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("year", response.data["error"]["details"])

    def test_missing_weights(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {"year": 2037},
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("weights", response.data["error"]["details"])

    def test_missing_one_required_factor(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "year": 2037,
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
                "year": 2037,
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
                "year": 2037,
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
                "year": 2037,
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
                "year": 2037,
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
                "year": 2037,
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
            [2037, VALID_WEIGHTS],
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
                areas = calculate_area_liveability(2052, weights)

                for area in areas:
                    self.assertEqual(area["factor_scores"], {
                        "population": 50,
                        "housing": 50,
                        "climate": 50,
                    })
                    self.assertEqual(area["liveability_score"], 50.0)
