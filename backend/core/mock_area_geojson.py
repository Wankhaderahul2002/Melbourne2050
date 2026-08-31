from copy import deepcopy

from .mock_liveability_data import MOCK_AREAS


MOCK_AREA_BOUNDARIES_BY_AREA_ID = {
    1: [
        [144.9775, -37.7605],
        [145.0127, -37.7605],
        [145.0127, -37.7927],
        [144.9775, -37.7927],
        [144.9775, -37.7605],
    ],
    2: [
        [144.8755, -37.7847],
        [144.9217, -37.7847],
        [144.9217, -37.8178],
        [144.8755, -37.8178],
        [144.8755, -37.7847],
    ],
    3: [
        [145.1830, -37.9667],
        [145.2380, -37.9667],
        [145.2380, -38.0140],
        [145.1830, -38.0140],
        [145.1830, -37.9667],
    ],
    4: [
        [144.6233, -37.8728],
        [144.7045, -37.8728],
        [144.7045, -37.9275],
        [144.6233, -37.9275],
        [144.6233, -37.8728],
    ],
}


def _build_area_feature(area):
    return {
        "type": "Feature",
        "id": area["area_id"],
        "properties": {
            "area_id": area["area_id"],
            "asgs_code": area["asgs_code"],
            "name": area["name"],
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [MOCK_AREA_BOUNDARIES_BY_AREA_ID[area["area_id"]]],
        },
    }


MOCK_AREA_FEATURE_COLLECTION = {
    "type": "FeatureCollection",
    "features": [_build_area_feature(area) for area in MOCK_AREAS],
}


def get_mock_area_feature_collection():
    return deepcopy(MOCK_AREA_FEATURE_COLLECTION)
