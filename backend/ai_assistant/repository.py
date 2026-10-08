"""Read-only query plans from the October 5, 2026 iteration 3 database reference.

get_area_scores uses the verified v_suburb_positions view. Other queries retain
their documented base columns until their view mappings are verified separately.
Execution uses Django's existing connection only when AI_ASSISTANT_DB_ENABLED is
enabled on EC2. Implementation prepared; requires EC2/RDS integration testing.
"""

from collections.abc import Callable, Mapping, Sequence


class DatabaseExecutionPending(NotImplementedError):
    """The deliberately disabled database execution boundary was reached."""


class DataAccessError(RuntimeError):
    """A repository adapter failed; the message never exposes SQL or credentials."""


class DataIntegrityError(RuntimeError):
    """Returned data violates the documented database contract."""


def execute_read(sql: str, parameters: tuple) -> list[dict]:
    """Execute a bound SELECT via Django; disabled by default, including locally.

    Implementation prepared; requires EC2/RDS integration testing. No independent
    connection or credentials. Callers needing snapshot isolation can wrap a full
    request in an appropriately configured Django transaction on EC2.
    """
    pending = "AI assistant database execution is disabled pending authorised EC2/RDS access."
    try:
        from django.conf import settings
    except ImportError:
        raise DatabaseExecutionPending(pending) from None
    if not settings.configured or not getattr(settings, "AI_ASSISTANT_DB_ENABLED", False):
        raise DatabaseExecutionPending(pending)
    if not sql.lstrip().upper().startswith("SELECT ") or ";" in sql:
        raise ValueError("The assistant repository permits a single SELECT statement only.")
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

        Match literal names, never LIKE patterns or fuzzy guesses. The service
        chooses code/full-name matches before unambiguous short names.
        """
        return self._read("""
            SELECT DISTINCT suburb_id, sa2_code, suburb_name, short_name
            FROM v_suburb_positions
            WHERE sa2_code = %s
               OR LOWER(TRIM(suburb_name)) = LOWER(%s)
               OR LOWER(TRIM(short_name)) = LOWER(%s)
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
            SELECT s.suburb_id, s.sa2_code, s.name, s.short_name, s.lga_name,
                   r.code AS region_code, r.name AS region_name
            FROM suburb s JOIN region r ON r.region_id = s.region_id
            ORDER BY s.sa2_code
        """)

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

    def view_columns(self) -> list[dict]:
        """Inspect documented views on EC2 before choosing verified column mappings."""
        return self._read("""
            SELECT TABLE_NAME AS view_name, COLUMN_NAME AS column_name,
                   DATA_TYPE AS data_type, ORDINAL_POSITION AS ordinal_position
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME IN (%s, %s, %s, %s)
            ORDER BY TABLE_NAME, ORDINAL_POSITION
        """, ("v_suburb_positions", "v_position_detail", "v_preference_config", "v_metric_detail"))
