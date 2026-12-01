"""Publish an ordered Project Spec capture before managed Model admission."""

import re
from secrets import compare_digest

import duckdb
from starlette.responses import JSONResponse

_LIMIT = 4 * 1024 * 1024
_PAGE = 256 * 1024
_TOKEN = re.compile(r"[0-9a-f]{32}")
_PAYLOAD = {
    "begin": {"basis", "count"},
    "append": {"parts"},
    "seal": set(),
}
_BINDING = {"instance_id", "manifest_sha256", "operation", "generation"}


def initialize(db):
    db.execute("""
        CREATE SCHEMA IF NOT EXISTS stg;
        CREATE TABLE IF NOT EXISTS stg.spec_generation (
            slot VARCHAR PRIMARY KEY, generation VARCHAR NOT NULL,
            basis VARCHAR, row_count BIGINT NOT NULL,
            coverage VARCHAR NOT NULL CHECK (coverage = 'full')
        );
        CREATE TABLE IF NOT EXISTS stg.spec_rows (
            position BIGINT PRIMARY KEY,
            source_path VARCHAR NOT NULL CHECK (
                source_path <> '' AND NOT starts_with(source_path, '/')
                AND NOT regexp_matches(source_path, '(^|/)([.]{1,2}|)(/|$)')
                AND NOT ends_with(source_path, '/')
                AND NOT contains(source_path, chr(92))
            ),
            exact_ref VARCHAR NOT NULL CHECK (exact_ref <> ''),
            metadata JSON NOT NULL CHECK (json_type(metadata) = 'OBJECT'),
            body VARCHAR NOT NULL,
            sha256 VARCHAR NOT NULL CHECK (
                regexp_full_match(sha256, '[0-9a-f]{64}')
            )
        );
        CREATE OR REPLACE VIEW stg.spec_encoded AS
            SELECT position, CAST(to_json(struct_pack(
                source_path := source_path, exact_ref := exact_ref,
                metadata := metadata, body := body, sha256 := sha256
            )) AS VARCHAR) AS payload FROM stg.spec_rows;
    """)


def _status(db):
    admitted = db.execute("SELECT id FROM ops_generation").fetchone()
    committed = db.execute(
        "SELECT generation FROM stg.spec_generation WHERE slot = 'committed'"
    ).fetchone()
    return {
        "basis": admitted[0] if admitted else None,
        "generation": committed[0] if committed else None,
    }


def _begin(db, data):
    basis = data["basis"]
    count = data["count"]
    if (
        not isinstance(basis, dict)
        or basis.keys() != {"basis", "generation"}
        or type(count) is not int
        or not 0 <= count <= 2**31 - 1
    ):
        raise ValueError("Invalid Spec capture basis or row count")
    if basis != _status(db):
        raise StaleSpec("Spec capture basis changed")
    if data["generation"] == basis["generation"]:
        raise StaleSpec("Spec generation is already committed")
    db.execute("DELETE FROM spec_parts")
    db.execute("DELETE FROM spec_pending")
    db.execute(
        "INSERT INTO spec_pending VALUES (?, ?, ?)",
        [data["generation"], basis["basis"], count],
    )


def _append(db, parts, count):
    if not isinstance(parts, list) or not 1 <= len(parts) <= 256:
        raise ValueError("Invalid Spec batch size")
    for item in parts:
        if (
            not isinstance(item, list)
            or len(item) != 4
            or type(item[0]) is not int
            or not 0 <= item[0] < count
            or type(item[1]) is not int
            or not 0 <= item[1] <= 2**31 - 1
            or type(item[2]) is not bool
            or not isinstance(item[3], str)
            or not 1 <= len(item[3]) <= _PAGE
        ):
            raise ValueError("Invalid Spec row part")
    db.executemany("INSERT INTO spec_parts VALUES (?, ?, ?, ?)", parts)


def _seal(db, generation, basis, count):
    rows, complete = db.execute("""
        SELECT count(*), coalesce(bool_and(coalesce(complete, false)), true) FROM (
            SELECT min(part) = 0 AND max(part) + 1 = count(*)
                AND count(*) FILTER (WHERE last) = 1
                AND max(part) FILTER (WHERE last) = max(part) AS complete
            FROM spec_parts GROUP BY position
        )
    """).fetchone()
    if rows != count or not complete:
        raise ValueError("Incomplete Spec capture")
    db.execute("DELETE FROM stg.spec_rows")
    db.execute("""
        INSERT INTO stg.spec_rows
        SELECT position, row.source_path, row.exact_ref, row.metadata,
               row.body, row.sha256
        FROM (
            SELECT position, from_json_strict(
                CASE WHEN json_type(source, '$.source_path') = 'VARCHAR'
                       AND json_type(source, '$.exact_ref') = 'VARCHAR'
                       AND json_type(source, '$.metadata') = 'OBJECT'
                       AND json_type(source, '$.body') = 'VARCHAR'
                       AND json_type(source, '$.sha256') = 'VARCHAR'
                       AND len(json_keys(source)) = 5
                     THEN source ELSE error('Invalid Spec row fields') END,
                '{"source_path":"VARCHAR","exact_ref":"VARCHAR",
                  "metadata":"JSON","body":"VARCHAR","sha256":"VARCHAR"}'
            ) AS row
            FROM (
                SELECT position, string_agg(payload, '' ORDER BY part)::JSON
                    AS source
                FROM spec_parts GROUP BY position
            )
        )
    """)
    db.execute(
        "INSERT OR REPLACE INTO stg.spec_generation VALUES "
        "('committed', ?, ?, ?, 'full')",
        [generation, basis, count],
    )
    db.execute("DELETE FROM spec_parts")
    db.execute("DELETE FROM spec_pending")


class StaleSpec(ValueError):
    pass


def _write(db, data):
    operation, generation = data["operation"], data["generation"]
    db.execute("BEGIN TRANSACTION")
    try:
        if operation == "begin":
            _begin(db, data)
        else:
            pending = db.execute(
                "SELECT generation, basis, row_count FROM spec_pending"
            ).fetchone()
            if (
                pending is None
                or pending[0] != generation
                or pending[1] != _status(db)["basis"]
            ):
                raise StaleSpec("Spec upload is unavailable or stale")
            if operation == "append":
                _append(db, data["parts"], pending[2])
            else:
                _seal(db, *pending)
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise


def write_route(db, instance_id, manifest, grant, lock, read_object, error):
    staging = db.cursor()
    staging.execute("""
        CREATE TEMP TABLE spec_pending (
            generation VARCHAR, basis VARCHAR, row_count BIGINT
        );
        CREATE TEMP TABLE spec_parts (
            position BIGINT NOT NULL, part BIGINT NOT NULL,
            last BOOLEAN NOT NULL, payload VARCHAR NOT NULL,
            PRIMARY KEY (position, part)
        );
    """)

    async def write(request):
        headers = request.headers.getlist("authorization")
        if (
            not grant
            or len(headers) != 1
            or not compare_digest(
                headers[0].encode(), f"Bearer {grant}".encode()
            )
        ):
            return error("write_denied", "Spec staging grant denied", 403)
        try:
            data = await read_object(
                request,
                _LIMIT,
                *(_BINDING | keys for keys in _PAYLOAD.values()),
            )
            if (
                data["instance_id"] != instance_id
                or data["manifest_sha256"] != manifest
            ):
                return error(
                    "foreign_instance", "Project binding does not match", 403
                )
            operation = data["operation"]
            if (
                not isinstance(operation, str)
                or operation not in _PAYLOAD
                or data.keys() != _BINDING | _PAYLOAD[operation]
                or not isinstance(data["generation"], str)
                or _TOKEN.fullmatch(data["generation"]) is None
            ):
                raise ValueError("Invalid Spec staging request")
            with lock:
                _write(staging, data)
            return JSONResponse({"result": {"generation": data["generation"]}})
        except StaleSpec as exc:
            return error("stale_spec_generation", str(exc), 409)
        except (ValueError, TypeError, duckdb.Error) as exc:
            return error("invalid_spec_staging", str(exc), 400)

    return write


def _page(db, position, offset):
    if offset == 0:
        rows = db.execute(
            """
            SELECT payload FROM (
                SELECT payload, sum(length(payload)) OVER (ORDER BY position) AS size
                FROM (
                    SELECT position, payload FROM stg.spec_encoded
                    JOIN (
                        SELECT position FROM (
                            SELECT position, sum(
                                length(body) + length(metadata::VARCHAR)
                                + length(source_path) + length(exact_ref)
                                + length(sha256)
                            ) OVER (ORDER BY position) AS total
                            FROM (
                                SELECT * FROM stg.spec_rows
                                WHERE position >= ? ORDER BY position LIMIT 128
                            )
                        ) WHERE total <= ?
                    ) USING (position)
                )
            ) WHERE size <= ? ORDER BY size
        """,
            [position, _PAGE, _PAGE],
        ).fetchall()
        if rows:
            return {"rows": [row[0] for row in rows]}
    row = db.execute(
        """
        SELECT substr(payload, ? + 1, ?), length(payload)
        FROM stg.spec_encoded WHERE position = ?
    """,
        [offset, _PAGE, position],
    ).fetchone()
    if row is None:
        return {"rows": []}
    if offset >= row[1]:
        raise ValueError("Invalid Spec row offset")
    return {"part": row[0], "more": offset + len(row[0]) < row[1]}


def reader(db, manifest, error):
    def read(data):
        if data["manifest_sha256"] != manifest:
            return error(
                "foreign_instance", "Project binding does not match", 403
            )
        generation, position, offset = (
            data["spec_generation"],
            data["position"],
            data["offset"],
        )
        if any(
            type(value) is not int or not 0 <= value <= 2**31 - 1
            for value in (position, offset)
        ):
            raise ValueError("Invalid Spec cursor")
        status = _status(db)
        if generation is None and position == offset == 0:
            return JSONResponse({"result": status})
        if generation is None or generation != status["generation"]:
            return error(
                "stale_spec_generation",
                "Spec generation is unavailable or stale",
                409,
            )
        return JSONResponse({"result": _page(db, position, offset)})

    return read
