"""Publish and read the same ordered Spec generation for Model and Structure."""

import json
from pathlib import PurePosixPath
from uuid import uuid4

import httpx2
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

_PART = 256 * 1024
_BATCH = 4 * 1024 * 1024
_HEADERS = {"Content-Type": "application/json"}


def _client(database):
    if (
        not isinstance(database, dict)
        or set(database) != {"socket", "instance_id"}
        or not all(
            isinstance(value, str) and value for value in database.values()
        )
    ):
        raise ValueError("Invalid Spec database")
    return httpx2.Client(
        transport=httpx2.HTTPTransport(uds=database["socket"]),
        base_url="http://private",
        timeout=runtime_timeout("work"),
        trust_env=False,
    )


def _binding(binding, database):
    return {
        "instance_id": database["instance_id"],
        "manifest_sha256": binding["manifest_sha256"],
    }


def _post(client, path, payload):
    body = json.dumps(
        payload, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )
    return _send(client, path, body)


def _send(client, path, body):
    try:
        response = client.post(
            path, content=body.encode("utf-8"), headers=_HEADERS
        )
        if response.status_code != 200:
            raise ValueError(response.json()["error"]["message"])
        return response.json()["result"]
    except (httpx2.HTTPError, KeyError) as error:
        raise ValueError("Spec database request failed") from error


def _read(client, project, generation=None, position=0, offset=0):
    return _post(
        client,
        "/database/read",
        {
            **project,
            "spec_generation": generation,
            "position": position,
            "offset": offset,
        },
    )


def _spec_basis(binding, database):
    with _client(database) as client:
        return _read(client, _binding(binding, database))


def _parts(rows):
    for position, row in enumerate(rows):
        encoded = json.dumps(
            row, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        )
        for part, start in enumerate(range(0, len(encoded), _PART)):
            end = start + _PART
            yield [position, part, end >= len(encoded), encoded[start:end]]


def _upload(client, project, generation, basis, rows):
    project = {**project, "generation": generation}
    path = "/database/write"
    _post(
        client,
        path,
        {**project, "operation": "begin", "basis": basis, "count": len(rows)},
    )
    prefix = (
        json.dumps({**project, "operation": "append"}, separators=(",", ":"))[
            :-1
        ]
        + ',"parts":['
    )
    suffix = "]}"
    overhead = len(prefix.encode()) + len(suffix)
    batch, size = [], overhead
    for part in _parts(rows):
        encoded = json.dumps(
            part, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        )
        weight = len(encoded.encode("utf-8")) + 1
        if len(batch) == 256 or size + weight > _BATCH:
            _send(client, path, prefix + ",".join(batch) + suffix)
            batch, size = [], overhead
        batch.append(encoded)
        size += weight
    if batch:
        _send(client, path, prefix + ",".join(batch) + suffix)
    _post(client, path, {**project, "operation": "seal"})


def _rows(client, project, generation, count):
    rows = []
    fragments, offset = [], 0
    while len(rows) < count:
        page = _read(client, project, generation, len(rows), offset)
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
    if count == 0 and _read(client, project, generation) != {"rows": []}:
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
    with _client(database) as client:
        project = _binding(binding, database)
        _upload(client, project, generation, inputs["spec_basis"], captured)
        rows = _rows(client, project, generation, len(captured))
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
