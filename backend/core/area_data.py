import csv
import json
from functools import lru_cache
from pathlib import Path


AREA_CSV_PATH = Path(__file__).resolve().parent / "data" / "suburb.csv"
REQUIRED_FIELDS = (
    "name",
    "short_name",
    "sa2_code",
    "region",
    "centroid_lat",
    "centroid_lon",
    "area_sqkm",
    "km_from_cbd",
    "boundary_geojson",
)
SUPPORTED_GEOMETRY_TYPES = {"Polygon", "MultiPolygon"}


class AreaDataError(ValueError):
    pass


def _require_value(row, field_name, row_number):
    value = row.get(field_name, "")

    if value is None:
        raise AreaDataError(f"Missing {field_name} in suburb.csv row {row_number}.")

    if value.strip() == "":
        raise AreaDataError(f"Missing {field_name} in suburb.csv row {row_number}.")

    return value.strip()


def _parse_float(row, field_name, row_number):
    value = _require_value(row, field_name, row_number)

    try:
        return float(value)
    except ValueError as exc:
        raise AreaDataError(
            f"Invalid numeric {field_name} in suburb.csv row {row_number}."
        ) from exc


def _parse_geometry(row, row_number):
    value = _require_value(row, "boundary_geojson", row_number)

    try:
        geometry = json.loads(value)
    except json.JSONDecodeError as exc:
        raise AreaDataError(
            f"Invalid boundary_geojson in suburb.csv row {row_number}."
        ) from exc

    geometry_type = geometry.get("type") if isinstance(geometry, dict) else None

    if geometry_type not in SUPPORTED_GEOMETRY_TYPES:
        message = (
            f"Unsupported geometry type {geometry_type!r} "
            f"in suburb.csv row {row_number}."
        )
        raise AreaDataError(message)

    if "coordinates" not in geometry:
        raise AreaDataError(
            f"Missing geometry coordinates in suburb.csv row {row_number}."
        )

    return geometry


@lru_cache(maxsize=1)
def get_area_records():
    with AREA_CSV_PATH.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = set(reader.fieldnames or [])
        missing_fields = set(REQUIRED_FIELDS) - fieldnames

        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise AreaDataError(f"Missing required suburb.csv columns: {missing}.")

        records = []
        seen_sa2_codes = set()

        for area_id, row in enumerate(reader, start=1):
            row_number = area_id + 1
            sa2_code = _require_value(row, "sa2_code", row_number)

            if sa2_code in seen_sa2_codes:
                raise AreaDataError(f"Duplicate sa2_code {sa2_code!r} in suburb.csv.")

            seen_sa2_codes.add(sa2_code)
            records.append(
                {
                    "area_id": area_id,
                    "asgs_code": sa2_code,
                    "sa2_code": sa2_code,
                    "name": _require_value(row, "name", row_number),
                    "short_name": _require_value(row, "short_name", row_number),
                    "region": _require_value(row, "region", row_number),
                    "centroid_lat": _parse_float(row, "centroid_lat", row_number),
                    "centroid_lon": _parse_float(row, "centroid_lon", row_number),
                    "area_sqkm": _parse_float(row, "area_sqkm", row_number),
                    "km_from_cbd": _parse_float(row, "km_from_cbd", row_number),
                    "geometry": _parse_geometry(row, row_number),
                }
            )

    return tuple(records)
