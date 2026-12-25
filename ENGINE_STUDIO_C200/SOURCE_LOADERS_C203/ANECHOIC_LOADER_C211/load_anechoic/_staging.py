"""C211 SQL lowering; keep in order with the checked AnechoicStageSql plan."""

import json

from ._types import IngestionIssue, StagedAtom


START_ATTEMPT = (
    "INSERT INTO anechoic_loader.stg_ops_load_attempts "
    "(attempt_id, status) VALUES (?, 'started');"
)
FAIL_ATTEMPT = (
    "WITH failed AS (UPDATE anechoic_loader.stg_ops_load_attempts SET status = 'failed' "
    "WHERE attempt_id = ? AND status = 'started' RETURNING attempt_id) "
    "SELECT CASE WHEN count(*) = 1 THEN true ELSE error('Invalid failed load attempt') END FROM failed;"
)


def stage_transaction(request, changes):
    attempt = request.attempt_id
    previous = request.previous_generation
    foreground = request.phase == "foreground"
    captures = {}
    issues = []
    for change, carrier in (
        (entry.change, entry.carrier) for entry in changes
    ):
        if change.kind == "renamed":
            captures[change.path] = {
                "filepath": change.path,
                "filename": None,
                "header": None,
                "content": None,
            }
        captures[carrier.filepath] = {
            "filepath": carrier.filepath,
            "filename": carrier.filename
            if isinstance(carrier, StagedAtom)
            else None,
            "header": carrier.header
            if isinstance(carrier, StagedAtom)
            else None,
            "content": carrier.content
            if isinstance(carrier, StagedAtom)
            else None,
        }
        if isinstance(carrier, IngestionIssue):
            issues.append(
                (
                    "INSERT INTO anechoic_loader.stg_ops_ingestion_issues_atoms "
                    "(attempt_id, filename, filepath, code, message) VALUES (?, ?, ?, ?, ?);",
                    [
                        attempt,
                        carrier.filename,
                        carrier.filepath,
                        carrier.code,
                        carrier.message,
                    ],
                )
            )
    serial = "(SELECT generation_no FROM anechoic_loader.stg_ops_load_attempts WHERE attempt_id = ?)"
    return [
        (
            "WITH staged AS (UPDATE anechoic_loader.stg_ops_load_attempts SET status = 'done', "
            "generation = ?, generation_no = (SELECT COALESCE(max(generation_no), 0) + 1 "
            "FROM anechoic_loader.stg_ops_load_attempts), retained = true "
            "WHERE attempt_id = ? AND status = 'started' AND "
            "((?::BOOLEAN AND ?::VARCHAR IS NULL) OR (NOT ?::BOOLEAN AND ?::VARCHAR = "
            "(SELECT generation FROM anechoic_loader.stg_ops_load_attempts "
            "WHERE status = 'done' ORDER BY generation_no DESC LIMIT 1))) RETURNING generation_no) "
            "SELECT CASE WHEN count(*) = 1 THEN true ELSE error('Invalid staged generation or predecessor') END FROM staged;",
            [
                request.generation,
                attempt,
                foreground,
                previous,
                foreground,
                previous,
            ],
        ),
        (
            "CREATE TEMP TABLE c211_capture AS SELECT filepath, filename, "
            "coalesce(header, 'null'::JSON) AS header, coalesce(content, 'null'::JSON) AS content FROM "
            "(SELECT unnest(carrier) FROM (SELECT unnest(json_transform_strict(?::JSON, "
            '\'[{"filepath":"VARCHAR","filename":"VARCHAR","header":"JSON","content":"JSON"}]\')) AS carrier));',
            [
                json.dumps(
                    list(captures.values()),
                    ensure_ascii=False,
                    allow_nan=False,
                    separators=(",", ":"),
                )
            ],
        ),
        (
            "UPDATE anechoic_loader.stg_atoms AS old SET valid_until = "
            + serial
            + " WHERE old.valid_until IS NULL AND (EXISTS "
            "(SELECT 1 FROM temp.main.c211_capture AS captured WHERE captured.filepath = old.filepath "
            "AND (captured.filename IS DISTINCT FROM old.filename OR captured.header IS DISTINCT FROM old.header "
            "OR captured.content IS DISTINCT FROM old.content)) OR "
            "(?::BOOLEAN AND NOT EXISTS (SELECT 1 FROM temp.main.c211_capture AS captured WHERE captured.filepath = old.filepath)));",
            [attempt, foreground],
        ),
        (
            "INSERT INTO anechoic_loader.stg_atoms (filepath, valid_from, filename, header, content) "
            "SELECT captured.filepath, "
            + serial
            + ", captured.filename, captured.header, captured.content "
            "FROM temp.main.c211_capture AS captured WHERE captured.filename IS NOT NULL AND NOT EXISTS ("
            "SELECT 1 FROM anechoic_loader.stg_atoms AS prior WHERE prior.filepath = captured.filepath AND prior.valid_until IS NULL);",
            [attempt],
        ),
        ("DROP TABLE temp.main.c211_capture;", []),
        *issues,
    ]
