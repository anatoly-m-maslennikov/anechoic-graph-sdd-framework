"""Replay the sealed real Project capture through typed C115 ingress."""

import hashlib
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from uuid import uuid4

from test_process import request


@unittest.skipUnless(
    os.environ.get("C115_FROZEN_ANECHOIC"), "no frozen Anechoic capture"
)
class FrozenAnechoic(unittest.TestCase):
    def test_exact_foreground_and_full(self):
        sealed = Path(os.environ["C115_FROZEN_ANECHOIC"])
        recapture = Path(os.environ["C115_FROZEN_ANECHOIC_RUNTIME"])
        ledgers = {}
        for directory, name in (
            (sealed, "sha256.txt"),
            (sealed, "catalog.sha256"),
            (recapture, "sha256.txt"),
        ):
            for line in (directory / name).read_text().splitlines():
                digest, filename = line.split("  ")
                path = directory / filename
                with path.open("rb") as stream:
                    self.assertEqual(
                        hashlib.file_digest(stream, "sha256").hexdigest(),
                        digest,
                        path,
                    )
                ledgers[path] = digest
        binding = json.loads((sealed / "runtime-binding.json").read_bytes())
        submission = json.loads(
            (sealed / "startup-submission.json").read_bytes()
        )
        for filename, size, parts, count, parents in (
            ("foreground.jsonl", 65_669_261, 1003, 5777, 1978),
            ("full.jsonl", 445_019_828, 6791, 56322, 2401),
        ):
            for directory in (sealed, recapture):
                with self.subTest(filename=filename, directory=directory.name):
                    capture = directory / filename
                    matches_pin = directory == recapture
                    expected_size = size - 11 if matches_pin else size
                    self.replay(
                        binding,
                        submission,
                        capture,
                        ledgers[capture],
                        expected_size,
                        parts,
                        count,
                        parents,
                        matches_pin=matches_pin,
                    )

    def replay(
        self,
        binding,
        submission,
        capture,
        digest,
        size,
        parts,
        count,
        parents,
        *,
        matches_pin=True,
    ):
        instance = binding["selection"]["instance_id"]
        tokens = {
            name: os.urandom(32).hex()
            for name in (
                "startup_publication",
                "atom_publication",
                "atom_basis",
                "run",
            )
        }
        route = "/database/startup-publication"
        with tempfile.TemporaryDirectory(
            dir="/private/tmp", prefix="c115-f-"
        ) as tmp:
            directory = Path(tmp)
            socket = directory / "s"
            grant = directory / "grant"
            grant.touch(mode=0o600)
            grant.write_text(
                json.dumps(
                    {
                        "instance_id": instance,
                        "grants": [
                            {
                                "component": "C45",
                                "token": token,
                                "operations": [name],
                            }
                            for name, token in tokens.items()
                        ],
                        "publication": {**binding, "socket": str(socket)},
                    }
                )
            )

            def call(path, token, payload, expected=200):
                status, reply = request(
                    socket,
                    path,
                    {"instance_id": instance, **payload},
                    tokens[token],
                    caller="C45",
                    timeout=300 if path.endswith("/commit") else 10,
                )
                self.assertEqual(status, expected, (path, reply))
                return reply.get("result", reply.get("error"))

            with subprocess.Popen(
                [
                    os.environ["DB_KERNEL_BETA_BINARY"],
                    "--fixture-publication",
                    str(directory / "db"),
                    str(socket),
                    instance,
                    str(grant),
                    os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    "--await-startup",
                ]
            ) as process:
                try:
                    for _ in range(200):
                        if socket.exists() or process.poll() is not None:
                            break
                        time.sleep(0.02)
                    self.assertTrue(socket.exists())
                    self.assertEqual(capture.stat().st_size, size)
                    generation = str(uuid4())
                    with capture.open("rb") as stream:
                        ordinal = -1
                        chunks = iter(lambda: stream.read(65_536), b"")
                        submitted = hashlib.sha256()
                        byte_count = 0
                        for ordinal, data in enumerate(chunks):
                            submitted.update(data)
                            byte_count += len(data)
                            call(
                                route + "/stage",
                                "startup_publication",
                                {
                                    "generation": generation,
                                    "ordinal": ordinal,
                                    "payload": list(data),
                                },
                            )
                    self.assertEqual(ordinal + 1, parts)
                    self.assertEqual(byte_count, size)
                    self.assertEqual(submitted.hexdigest(), digest)
                    call(
                        route + "/seal",
                        "startup_publication",
                        {
                            "generation": generation,
                            "part_count": parts,
                            "byte_count": byte_count,
                            "stream_sha256": submitted.hexdigest(),
                            "submission": submission,
                        },
                    )
                    receipt = call(
                        route + "/commit",
                        "startup_publication",
                        {"generation": generation},
                        expected=200 if matches_pin else 400,
                    )
                    if not matches_pin:
                        self.assertEqual(
                            receipt["message"],
                            "Atom capture differs from admitted Status domains",
                        )
                        call(
                            route + "/discard",
                            "startup_publication",
                            {"generation": generation},
                            expected=409,
                        )
                        print(
                            json.dumps(
                                {
                                    "capture": str(capture),
                                    "sha256": digest,
                                    "receipt": receipt,
                                }
                            ),
                            flush=True,
                        )
                        return
                    self.assertTrue(receipt["accepted"])
                    self.check_current_headers(capture, digest, call)
                    references = {}
                    containment = {}
                    with capture.open("rb") as wire:
                        for line in wire:
                            if line.startswith(b'["atoms"'):
                                _, atom = json.loads(line)
                                references[atom["ref"]] = (
                                    atom["_exact_ref"],
                                    atom["status_group"],
                                )
                            elif line.startswith(b'["containment"'):
                                _, edge = json.loads(line)
                                containment[edge["source_ref"]] = (
                                    edge["target_kind"],
                                    edge["target_ref"],
                                )

                    def ordered_hash(rows):
                        text = "\n".join(
                            "\t".join((ref, *rows[ref]))
                            for ref in sorted(rows)
                        )
                        return hashlib.sha256(text.encode()).hexdigest()

                    sql = """SELECT
                        (SELECT count(*) FROM atoms),
                        (SELECT count(*) FROM native_references),
                        (SELECT count(*) FROM relations WHERE relation_type='IS_CONTAINED_BY' AND NOT derived),
                        (SELECT count(*) FROM relations WHERE relation_type='CONTAINS' AND derived),
                        (SELECT count(*) FROM relations WHERE relation_type='IS_CONTAINED_BY' AND target_kind='Atom'),
                        (SELECT sha256(string_agg(concat_ws(chr(9), reference, exact_ref, status_group), chr(10)
                                       ORDER BY reference)) FROM native_references),
                        (SELECT sha256(string_agg(concat_ws(chr(9), source_ref, target_kind, target_ref), chr(10)
                                       ORDER BY source_ref))
                         FROM relations WHERE relation_type='IS_CONTAINED_BY' AND NOT derived)
                    """
                    reply = call(
                        "/database",
                        "run",
                        {
                            "operation": "run",
                            "args": [sql],
                            "kwargs": {"result_delivery": "inline"},
                        },
                    )
                    self.assertEqual(
                        reply["rows"],
                        [
                            [
                                count,
                                count,
                                count,
                                count,
                                parents,
                                ordered_hash(references),
                                ordered_hash(containment),
                            ]
                        ],
                    )
                    print(
                        json.dumps(
                            {
                                "capture": capture.name,
                                "sha256": submitted.hexdigest(),
                                "receipt": receipt,
                                "rows": reply["rows"],
                            }
                        ),
                        flush=True,
                    )
                finally:
                    process.terminate()
                    process.wait(timeout=10)

    def check_current_headers(self, capture, digest, call):
        path = os.environ.get("C115_FROZEN_HEADER_ORACLE")
        if not path:
            return
        packet = json.loads(Path(path).read_bytes())
        self.assertEqual(
            packet["commit"], "34ff806b0b7b3192f61b24f72f7474e5d22b3c19"
        )
        self.assertEqual(packet["schema_mode"]["effective"], 2)
        current = packet["captures"][capture.name]
        self.assertEqual(current["sha256"], digest)

        def query(sql):
            return call(
                "/database",
                "run",
                {
                    "operation": "run",
                    "args": [sql],
                    "kwargs": {"result_delivery": "inline"},
                },
            )["rows"]

        schema = query(
            "SELECT column_name,data_type FROM information_schema.columns WHERE table_schema='main' "
            "AND table_name='atoms' AND column_name LIKE 'header.%' AND column_name<>'header.relations' "
            "ORDER BY ordinal_position"
        )
        self.assertEqual(
            schema,
            [
                [
                    name,
                    "TIMESTAMP WITH TIME ZONE"
                    if kind == "TIMESTAMPTZ"
                    else kind,
                ]
                for name, kind in current["header_schema"]
            ],
        )
        columns = []
        for name, kind in current["header_schema"]:
            field = '"' + name.replace('"', '""') + '"'
            if kind in ("TIMESTAMP", "TIMESTAMPTZ"):
                text = f"replace({field}::VARCHAR, ' ', 'T')"
                field = (
                    text
                    if kind == "TIMESTAMP"
                    else f"regexp_replace({text}, '[+]00$', '+00:00')"
                )
            columns.append(field)
        values = ", ".join(["reference", *columns])
        sql = (
            "SELECT sha256(string_agg(json_array("
            + values
            + ")::VARCHAR, chr(10) ORDER BY reference)) FROM main.atoms"
        )
        receipt = query(sql)
        self.assertEqual(receipt, [[current["header_values_sha256"]]])
        print(
            json.dumps(
                {
                    "capture": capture.name,
                    "current_header_columns": len(schema),
                    "current_header_values_sha256": receipt[0][0],
                }
            ),
            flush=True,
        )
