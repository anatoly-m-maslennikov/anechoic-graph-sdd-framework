"""Pin C217's actual table and view definitions to the native write receipt."""

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

CATALOG = """
SELECT
  (SELECT sql FROM duckdb_tables()
   WHERE database_name = current_database() AND schema_name = 'atom_processor' AND table_name = 'mrt_atoms') AS atoms,
  (SELECT sql FROM duckdb_views()
   WHERE database_name = current_database() AND schema_name = 'atom_processor' AND view_name = 'mrt_current_hashes') AS hashes
"""
GUARD = (
    """
WITH installed AS (
"""
    + CATALOG
    + """
)
SELECT CASE WHEN atoms IS NOT DISTINCT FROM ?::VARCHAR AND hashes IS NOT DISTINCT FROM ?::VARCHAR
  THEN true ELSE error('Installed Atom table or hash view differs from the confirmed publication') END
FROM installed
"""
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class PublishedLayout:
    definition: str
    table_sql: str
    view_sql: str


def layout_guard(layout: PublishedLayout | None):
    return GUARD, [layout.table_sql, layout.view_sql] if layout else [
        None,
        None,
    ]


def observed_layout(definition: str, result) -> PublishedLayout:
    if not isinstance(result, dict):
        raise TypeError("Missing C217 installed-layout result")
    ((table, view),) = result.get("rows", ())
    if not all(
        isinstance(value, str) and value.strip()
        for value in (definition, table, view)
    ):
        raise ValueError("Missing C217 table or dependent view definition")
    return PublishedLayout(definition, table, view)
