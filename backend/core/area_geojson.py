from copy import deepcopy

from .area_data import get_area_records


def _build_area_feature(area_record):
    return {
        "type": "Feature",
        "id": area_record["sa2_code"],
        "properties": {
            "area_id": area_record["area_id"],
            "asgs_code": area_record["asgs_code"],
            "sa2_code": area_record["sa2_code"],
            "name": area_record["name"],
            "short_name": area_record["short_name"],
            "region": area_record["region"],
            "centroid_lat": area_record["centroid_lat"],
            "centroid_lon": area_record["centroid_lon"],
            "area_sqkm": area_record["area_sqkm"],
            "km_from_cbd": area_record["km_from_cbd"],
        },
        "geometry": area_record["geometry"],
    }


def get_area_feature_collection():
    return {
        "type": "FeatureCollection",
        "features": [
            deepcopy(_build_area_feature(area_record))
            for area_record in get_area_records()
        ],
    }
