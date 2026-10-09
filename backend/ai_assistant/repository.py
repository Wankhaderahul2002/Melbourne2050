"""Read-only query plans from the October 5, 2026 iteration 3 database reference.

Area profiles use the verified v_suburb_positions view. Authored metadata uses
the documented Iteration 3 base tables; unverified detail views are not guessed.
Execution uses Django's existing connection for authorised read queries.
"""

from collections.abc import Callable, Mapping, Sequence
import re


class DatabaseExecutionPending(NotImplementedError):
    """Legacy compatibility exception; the Django executor no longer raises it."""


class DataAccessError(RuntimeError):
    """A repository adapter failed; the message never exposes SQL or credentials."""


class DataIntegrityError(RuntimeError):
    """Returned data violates the documented database contract."""


def execute_read(sql: str, parameters: tuple) -> list[dict]:
    """Execute a single bound read statement via Django's existing connection.

    SQL must be a repository-owned template, with user values passed separately.
    This conservative statement check is not a parser for arbitrary untrusted SQL.
    Callers needing snapshot isolation can wrap a full request in an appropriately
    configured Django transaction.
    """
    if (not isinstance(sql, str)
            or not re.match(r"^\s*(SELECT|SHOW|DESCRIBE|DESC)\s+", sql, re.IGNORECASE)
            or any(marker in sql for marker in (";", "--", "#", "/*"))
            or re.search(r"\bINTO\b|\bFOR\s+UPDATE\b", sql, re.IGNORECASE)):
        raise ValueError("The assistant repository permits a single read-only SELECT, SHOW, DESCRIBE or DESC statement only.")
    from django.db import connection, DatabaseError

    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, parameters)
            columns = [column[0] for column in cursor.description]
            if len(columns) != len(set(columns)):
                raise DataIntegrityError("Query returned duplicate column names.")
            return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]
    except DatabaseError:
        raise DataAccessError("Unable to read assistant project data.") from None


class Repository:
    """Isolate SQL behind an injectable executor for offline contract tests."""

    def __init__(self, executor: Callable[[str, tuple], list[dict]] | None = None) -> None:
        self.executor = executor

    def _read(self, sql: str, parameters: Sequence = ()) -> list[dict]:
        try:
            rows = (self.executor or execute_read)(sql, tuple(parameters))
        except (DatabaseExecutionPending, DataAccessError, DataIntegrityError):
            raise
        except Exception:
            raise DataAccessError("Unable to read assistant project data.") from None
        if not isinstance(rows, list) or any(not isinstance(row, Mapping) for row in rows):
            raise DataIntegrityError("The repository must return a list of named-column rows.")
        return [dict(row) for row in rows]

    def years(self) -> list[dict]:
        return self._read("""
            SELECT year, is_projection, display_order
            FROM timeline_year ORDER BY display_order, year
        """)

    def area_position_candidates(self, identifier: str) -> list[dict]:
        """Return name/code candidates without duplicating identities across years.

        Match literal substrings, never wildcard patterns or fuzzy guesses.
        The shared resolver applies exact-match priority to these candidates.
        """
        return self._read("""
            SELECT DISTINCT suburb_id, sa2_code, suburb_name, short_name
            FROM v_suburb_positions
            WHERE sa2_code = %s
               OR INSTR(LOWER(TRIM(suburb_name)), LOWER(%s)) > 0
               OR INSTR(LOWER(TRIM(short_name)), LOWER(%s)) > 0
            ORDER BY sa2_code
        """, (identifier, identifier, identifier))

    def area_position(self, sa2_code: str, year: int) -> list[dict]:
        """Fetch the resolved SA2/year using only verified iteration 3 view columns."""
        return self._read("""
            SELECT suburb_id, sa2_code, suburb_name, short_name, lga_name, region,
                   centroid_lat, centroid_lon, year, population_pos, housing_pos,
                   housing_rent, environment_pos, green_space_pos, education_pos,
                   healthcare_pos, transport_pos, factors_available, factors_missing,
                   any_extrapolated, any_estimated
            FROM v_suburb_positions
            WHERE sa2_code = %s AND year = %s
            LIMIT 2
        """, (sa2_code, year))

    def areas(self) -> list[dict]:
        return self._read("""
            SELECT DISTINCT suburb_id, sa2_code, suburb_name AS name, short_name,
                   lga_name, NULL AS region_code, region AS region_name
            FROM v_suburb_positions ORDER BY sa2_code
        """)

    def position_profiles(self, years: list[int], sa2_codes: list[str]) -> list[dict]:
        """One batch across requested areas/years using only verified view columns."""
        if not years or not sa2_codes:
            return []
        return self._read("""
            SELECT suburb_id, sa2_code, suburb_name, short_name, lga_name, region,
                   centroid_lat, centroid_lon, year, population_pos, housing_pos,
                   housing_rent, environment_pos, green_space_pos, education_pos,
                   healthcare_pos, transport_pos, factors_available, factors_missing,
                   any_extrapolated, any_estimated
            FROM v_suburb_positions
            WHERE year IN (""" + ", ".join(["%s"] * len(years)) + ") AND sa2_code IN ("
            + ", ".join(["%s"] * len(sa2_codes)) + ") ORDER BY sa2_code, year", [*years, *sa2_codes])

    def factors(self) -> list[dict]:
        return self._read("""
            SELECT f.factor_id, f.code, f.label, f.description, f.is_active,
                   f.display_order,
                   EXISTS(SELECT 1 FROM factor_option o
                          WHERE o.factor_id = f.factor_id) AS has_options,
                   pm.metric_code, pm.unit, pm.position_meaning,
                   pm.baseline_mode, pm.baseline_year, pm.rationale
            FROM factor f
            LEFT JOIN position_method pm ON pm.factor_id = f.factor_id
            ORDER BY f.display_order, f.code
        """)

    def positions(
        self, years: list[int], suburb_ids: list[int] | None = None,
        factors: list[str] | None = None,
    ) -> list[dict]:
        """One row per suburb/factor/year; no MAX that could hide duplicate facts."""
        if not years or suburb_ids == [] or factors == []:
            return []
        clauses = ["p.year IN (" + ", ".join(["%s"] * len(years)) + ")"]
        parameters = list(years)
        if suburb_ids is not None:
            clauses.append("p.suburb_id IN (" + ", ".join(["%s"] * len(suburb_ids)) + ")")
            parameters.extend(suburb_ids)
        if factors is not None:
            clauses.append("f.code IN (" + ", ".join(["%s"] * len(factors)) + ")")
            parameters.extend(factors)
        return self._read("""
            SELECT p.suburb_id, f.code AS factor_code, p.year, p.position,
                   p.raw_value, p.availability, p.quality_flag, p.is_extrapolated
            FROM suburb_position p JOIN factor f ON f.factor_id = p.factor_id
            WHERE """ + " AND ".join(clauses) + " ORDER BY p.suburb_id, p.year, f.code",
            parameters,
        )

    def options(self) -> list[dict]:
        return self._read("""
            SELECT f.code AS factor_code, o.code, o.label,
                   o.target_position, o.match_type, o.display_order
            FROM factor_option o JOIN factor f ON f.factor_id = o.factor_id
            ORDER BY f.display_order, o.display_order, o.code
        """)

    def availability(self) -> list[dict]:
        """Count stored statuses without mistaking absent rows for observations."""
        return self._read("""
            SELECT p.year, f.code AS factor_code, p.availability, COUNT(*) AS area_count
            FROM suburb_position p JOIN factor f ON f.factor_id = p.factor_id
            GROUP BY p.year, f.code, p.availability
            ORDER BY p.year, f.code, p.availability
        """)

    def default_preferences(self) -> list[dict]:
        """Expose authored defaults as metadata, never silently choose them for a user."""
        return self._read("""
            SELECT ps.preference_set_id, ps.label, f.code AS factor_code,
                   pw.weight_value, pw.user_value, o.code AS option_code
            FROM preference_set ps
            LEFT JOIN preference_weight pw ON pw.preference_set_id = ps.preference_set_id
            LEFT JOIN factor f ON f.factor_id = pw.factor_id
            LEFT JOIN factor_option o ON o.option_id = pw.option_id
            WHERE ps.is_default = %s
            ORDER BY ps.preference_set_id, f.display_order
        """, (True,))

    def frontend_distances(self) -> dict[str, float]:
        """Reuse the same authored CBD distances served to the active frontend."""
        try:
            from core.area_data import get_area_records
            return {row["sa2_code"]: row["km_from_cbd"] for row in get_area_records()}
        except (ImportError, OSError, ValueError):
            raise DataAccessError("Frontend area metadata is unavailable for recommendation ranking.") from None

    def view_columns(self) -> list[dict]:
        """Inspect documented views on EC2 before choosing verified column mappings."""
        return self._read("""
            SELECT TABLE_NAME AS view_name, COLUMN_NAME AS column_name,
                   DATA_TYPE AS data_type, ORDINAL_POSITION AS ordinal_position
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME IN (%s, %s, %s, %s)
            ORDER BY TABLE_NAME, ORDINAL_POSITION
        """, ("v_suburb_positions", "v_position_detail", "v_preference_config", "v_metric_detail"))
