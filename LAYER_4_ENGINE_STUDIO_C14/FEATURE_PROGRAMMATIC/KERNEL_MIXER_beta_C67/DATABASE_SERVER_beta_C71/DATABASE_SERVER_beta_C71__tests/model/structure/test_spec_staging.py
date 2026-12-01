"""Exercise ordered Spec staging over the real private database socket."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ..._database_fixture import BINDING, PIN, _generation, _query, _server

_PROJECT = {**BINDING, "manifest_sha256": PIN}
_ZERO = {"basis": None, "generation": None}
_GRANT = "test-spec-grant"
_FIRST = "1" * 32
_SECOND = "2" * 32
_ROW = {
    "source_path": "control/z.md",
    "exact_ref": "AN-S-1@1",
    "metadata": {"nested": [1, None, "ю"]},
    "body": "text\n",
    "sha256": "b" * 64,
}


def _write(client, operation, generation=_FIRST, *, grant=_GRANT, **fields):
    return client.post(
        "/database/write",
        headers={} if grant is None else {"Authorization": f"Bearer {grant}"},
        json={
            **_PROJECT,
            "generation": generation,
            "operation": operation,
            **fields,
        },
    )


def _read(client, generation=None, **fields):
    return client.post(
        "/database/read",
        json={
            **_PROJECT,
            "spec_generation": generation,
            "position": 0,
            "offset": 0,
            **fields,
        },
    )


def _result(response):
    assert response.status_code == 200, response.text
    return response.json()["result"]


def _publish(client, rows):
    _result(_write(client, "begin", basis=_ZERO, count=len(rows)))
    _result(
        _write(
            client,
            "append",
            parts=[
                [index, 0, True, json.dumps(row)]
                for index, row in enumerate(rows)
            ],
        )
    )
    _result(_write(client, "seal"))


class SpecStagingTest(unittest.TestCase):
    def test_private_bootstrap_order_and_durable_project_isolation(self):
        earlier = {**_ROW, "source_path": "control/a.md"}
        rows = [_ROW, earlier]
        with TemporaryDirectory() as directory:
            path = Path(directory).resolve() / "project.duckdb"
            with (
                _server(path, spec_grant=_GRANT) as client,
                _server(spec_grant=_GRANT) as other,
            ):
                assert _result(_read(client)) == _ZERO
                assert _query(client, "SELECT 1").status_code == 409
                _publish(client, rows)
                assert _query(client, "SELECT 1").status_code == 409
                assert _result(_read(other)) == _ZERO
                assert _read(other, _FIRST).status_code == 409
                assert (
                    _read(client, _FIRST, instance_id="other").status_code
                    == 403
                )
                assert (
                    _write(other, "seal", manifest_sha256="c" * 64).status_code
                    == 403
                )
                _result(client.put("/generation", json=_generation()))
                assert (
                    _query(
                        client, "SELECT * FROM temp.main.spec_parts"
                    ).status_code
                    == 400
                )
            with _server(path, spec_grant=_GRANT) as client:
                page = _result(_read(client, _FIRST))["rows"]
                assert [json.loads(row) for row in page] == rows
                staged = _result(
                    _query(
                        client,
                        "SELECT source_path, sha256 FROM stg.spec_rows ORDER BY position",
                    )
                )
                assert staged["rows"] == [
                    [row["source_path"], row["sha256"]] for row in rows
                ]

    def test_interrupted_stale_and_invalid_publications_keep_committed_rows(
        self,
    ):
        with _server(spec_grant=_GRANT) as client:
            assert (
                _write(
                    client, "begin", basis=_ZERO, count=1, grant=None
                ).status_code
                == 403
            )
            assert (
                _write(
                    client, "begin", basis=_ZERO, count=1, grant="foreign"
                ).status_code
                == 403
            )
            _publish(client, [_ROW])
            basis = _result(_read(client))
            _result(_write(client, "begin", _SECOND, basis=basis, count=1))
            assert _read(client, _SECOND).status_code == 409
            assert _write(client, "seal", _SECOND).status_code == 400
            invalid = {**_ROW, "source_path": "folder/../other.md"}
            _result(
                _write(
                    client,
                    "append",
                    _SECOND,
                    parts=[[0, 0, True, json.dumps(invalid)]],
                )
            )
            assert _write(client, "seal", _SECOND).status_code == 400
            assert (
                json.loads(_result(_read(client, _FIRST))["rows"][0]) == _ROW
            )
            _result(client.put("/generation", json=_generation()))
            assert _write(client, "seal", _SECOND).status_code == 409
            assert (
                _write(
                    client, "begin", _SECOND, basis=basis, count=0
                ).status_code
                == 409
            )
            _result(
                _write(
                    client,
                    "begin",
                    _SECOND,
                    basis=_result(_read(client)),
                    count=0,
                )
            )
            _result(_write(client, "seal", _SECOND))
            assert _read(client, _FIRST).status_code == 409
            assert _result(_read(client, _SECOND)) == {"rows": []}

    def test_bounded_batches_and_large_row_pages(self):
        with _server(spec_grant=_GRANT) as client:
            _result(_write(client, "begin", basis=_ZERO, count=1))
            assert (
                _write(
                    client, "append", parts=[[0, 0, False, "x"]] * 257
                ).status_code
                == 400
            )
            assert (
                _write(
                    client,
                    "append",
                    parts=[[0, 0, False, "x" * (4 * 1024 * 1024)]],
                ).status_code
                == 400
            )
            row = {**_ROW, "body": "Я世 🐈\n" * 70_000}
            payload = json.dumps(row, ensure_ascii=False)
            end = 256 * 1024
            _result(
                _write(client, "append", parts=[[0, 0, False, payload[:end]]])
            )
            assert _write(client, "seal").status_code == 400
            _result(
                _write(client, "append", parts=[[0, 1, True, payload[end:]]])
            )
            _result(_write(client, "seal"))
            first = _result(_read(client, _FIRST))
            assert first["more"]
            second = _result(_read(client, _FIRST, offset=len(first["part"])))
            assert not second["more"]
            assert json.loads(first["part"] + second["part"]) == row
