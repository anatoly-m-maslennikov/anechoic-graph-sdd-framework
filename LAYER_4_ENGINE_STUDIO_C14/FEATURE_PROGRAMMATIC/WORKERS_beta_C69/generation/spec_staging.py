"""Publish and read the same ordered Spec generation for Model and Structure."""

from functools import partial
import json
import os
from pathlib import PurePosixPath
from uuid import uuid4

from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import (
    read_spec_page,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_WRITE.kernel_write__pub import (
    stage_spec_batch,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

_PART = 256 * 1024
_BATCH = 4 * 1024 * 1024


def _database_endpoint(database):
    if (
        not isinstance(database, dict)
        or set(database) != {"socket", "instance_id"}
        or not all(
            isinstance(value, str) and value for value in database.values()
        )
    ):
        raise ValueError("Invalid Spec database")
    return database["socket"], database["instance_id"]


def _spec_basis(binding, database):
    return read_spec_page(
        *_database_endpoint(database),
        binding["manifest_sha256"],
        None,
        timeout=runtime_timeout("work"),
    )


def _parts(rows):
    for position, row in enumerate(rows):
        encoded = json.dumps(
            row, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        )
        for part, start in enumerate(range(0, len(encoded), _PART)):
            end = start + _PART
            yield [position, part, end >= len(encoded), encoded[start:end]]


def _upload(write, generation, basis, rows):
    write(generation, "begin", basis=basis, count=len(rows))
    batch, size = [], 1024
    for part in _parts(rows):
        weight = len(json.dumps(part, ensure_ascii=False).encode("utf-8")) + 2
        if len(batch) == 256 or size + weight > _BATCH:
            write(generation, "append", parts=batch)
            batch, size = [], 1024
        batch.append(part)
        size += weight
    if batch:
        write(generation, "append", parts=batch)
    write(generation, "seal")


def _rows(read, generation, count):
    rows = []
    fragments, offset = [], 0
    while len(rows) < count:
        page = read(generation, len(rows), offset)
        if "rows" in page:
            encoded = page["rows"]
            if fragments or not encoded or len(rows) + len(encoded) > count:
                raise ValueError("Incomplete committed Spec capture")
            rows.extend(map(json.loads, encoded))
        else:
            part = page["part"]
            if not part:
                raise ValueError("Incomplete committed Spec row")
            fragments.append(part)
            offset += len(part)
            if not page["more"]:
                rows.append(json.loads("".join(fragments)))
                fragments, offset = [], 0
    if count == 0 and read(generation) != {"rows": []}:
        raise ValueError("Invalid empty Spec capture")
    return rows


def _stage_spec_rows(binding, inputs, database):
    if inputs.get("structure_issues"):
        raise ValueError(
            "Structure source ingestion failed: "
            + str(inputs["structure_issues"])
        )
    captured = inputs["spec_rows"]
    generation = uuid4().hex
    endpoint = _database_endpoint(database)
    timeout = runtime_timeout("work")
    manifest = binding["manifest_sha256"]
    read = partial(read_spec_page, *endpoint, manifest, timeout=timeout)
    write = partial(
        stage_spec_batch,
        *endpoint,
        manifest,
        write_grant=os.environ.get("ANECHOIC_BETA_SPEC_WRITE_GRANT"),
        timeout=timeout,
    )
    _upload(write, generation, inputs["spec_basis"], captured)
    rows = _rows(read, generation, len(captured))
    by_path = {row["source_path"]: row for row in rows}
    control = PurePosixPath(binding["control_root"])
    model_rows = []
    for old in inputs["rows"]:
        row = by_path[(control / old["source_path"]).as_posix()]
        model_rows.append(
            {
                key: old[key] if key == "source_path" else row[key]
                for key in ("source_path", "exact_ref", "metadata", "body")
            }
        )
    return {
        **inputs,
        "rows": model_rows,
        "spec_rows": rows,
        "snapshot_id": generation,
    }
