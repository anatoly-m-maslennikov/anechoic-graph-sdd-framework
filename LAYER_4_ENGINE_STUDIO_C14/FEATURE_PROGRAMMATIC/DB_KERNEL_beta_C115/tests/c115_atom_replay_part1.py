"""Support frozen Atom publication replay."""

import hashlib
import json
import tempfile
import time
from pathlib import Path


class AtomReplayPart1:
    def digest(self, path):
        self.local_path = path
        with self.local_path.open("rb") as self.local_handle:
            return hashlib.file_digest(self.local_handle, "sha256").hexdigest()

    def pinned(self, name):
        self.local_name = name
        self.local_path = self.packet / self.local_name
        self.test.assertEqual(
            self.digest(self.local_path),
            self.hashes[Path(self.local_name).as_posix()],
        )
        return self.local_path

    def verify_staged(self, generation, submission, stream):
        self.local_generation = generation
        self.local_submission = submission
        self.local_stream = stream
        for loop_local_sql, loop_local_rows in (
            (
                f"SELECT submission FROM ops.capture_uploads WHERE generation = '{self.local_generation}'::UUID",
                [[self.local_submission]],
            ),
            (
                f"SELECT decode(payload) FROM stg.capture_parts WHERE generation = '{self.local_generation}'::UUID ORDER BY ordinal",
                [[self.local_stream.decode("utf-8")]],
            ),
        ):
            self.local_sql = loop_local_sql
            self.local_rows = loop_local_rows
            self.test.assertEqual(
                self.request(
                    self.sock,
                    "/database/read",
                    {"instance_id": self.instance, "sql": self.local_sql},
                ),
                (200, {"result": {"rows": self.local_rows}}),
            )

    def compare_snapshot(self, label):
        self.local_label = label
        self.local_checkpoint = f"{self.local_label}/project.duckdb"
        self.local_outcomes = f"{self.local_label}/outcomes.json"
        self.pinned(self.local_checkpoint)
        self.compared_files.update(
            (self.local_checkpoint, self.local_outcomes)
        )
        self.local_records = json.loads(
            self.pinned(self.local_outcomes).read_text()
        )
        self.local_matched = []
        for loop_local_key, loop_local_reference in self.local_records.items():
            self.local_key = loop_local_key
            self.local_reference = loop_local_reference
            self.local_observed = self.request(
                self.sock,
                "/database/read",
                {
                    "instance_id": self.instance,
                    "sql": self.local_reference["sql"],
                },
            )
            self.test.assertEqual(
                self.local_observed,
                (200, {"result": {"rows": self.local_reference["rows"]}}),
                f"{self.local_label} {self.local_key}",
            )
            self.local_matched.append(self.local_key)
        self.local_expected = sorted(
            (
                [src, target]
                for src, label, target in self.local_records["relations"][
                    "rows"
                ]
                if label == "REFERENCES"
            )
        )
        self.local_graph = 'SELECT source, target FROM GRAPH_TABLE(anechoic\n                    MATCH (a:Reference)-[e:"REFERENCES"]->(b:Reference)\n                    COLUMNS (a.ref AS source, b.ref AS target)) ORDER BY source, target'
        self.test.assertEqual(
            self.request(
                self.sock,
                "/database/read",
                {"instance_id": self.instance, "sql": self.local_graph},
            ),
            (200, {"result": {"rows": self.local_expected}}),
            self.local_label,
        )
        return self.local_matched

    def run(self):
        self._load_packet()
        self._load_manifest()
        with tempfile.TemporaryDirectory(
            prefix="c115-atom-", dir="/private/tmp"
        ) as self.tmp:
            self._launch()
            try:
                self._await_and_publish_startup()
                self._, self.retained = self.request(
                    self.sock,
                    "/database",
                    {
                        "instance_id": self.instance,
                        "operation": "run",
                        "args": [
                            "SELECT reference FROM atoms ORDER BY reference"
                        ],
                        "kwargs": {
                            "page_size": 1,
                            "result_delivery": "inline",
                        },
                    },
                )
                self.test.assertEqual(
                    self.retained["result"]["rows"],
                    [[self.initial_atoms[0][0]]],
                )
                self.result_id = self.retained["result"]["query_id"]
                for loop_position, loop_case in enumerate(self.cases):
                    self.position = loop_position
                    self.case = loop_case
                    with self.test.subTest(case=self.case["case"]):
                        self._load_case()
                        self._publish_case()
            finally:
                self.process.terminate()
                self.process.wait(timeout=5)
        self._report()

    def _read_startup_wire(self):
        self.name = self.startup["pre_state"]
        self.pre = json.loads(self.pinned(self.name).read_text())
        self.test.assertFalse(self.pre["prepared_store_initialized"])
        self.test.assertTrue(self.pre["capture_is_none"])
        self.compared_files.add(self.name)
        for loop_key in ("submission", "stream"):
            self.key = loop_key
            self.test.assertEqual(
                self.hashes[self.startup[self.key]],
                self.startup[f"{self.key}_sha256"],
            )
        for loop_key in (
            "wire",
            "request_body",
            "response_body",
            "submission",
            "stream",
        ):
            self.key = loop_key
            self.pinned(self.startup[self.key])
            self.compared_files.add(self.startup[self.key])
        self.reference = json.loads(
            self.pinned(self.startup["wire"]).read_text()
        )
        self.request_body = self.pinned(
            self.startup["request_body"]
        ).read_bytes()
        self.response_body = self.pinned(
            self.startup["response_body"]
        ).read_bytes()
        self.test.assertEqual(
            self.reference["request_json"], json.loads(self.request_body)
        )
        self.test.assertEqual(
            self.reference["response_json"], json.loads(self.response_body)
        )
        self.test.assertEqual(
            self.reference["request_json"],
            {"generation": self.startup["generation"]},
        )
        self.test.assertEqual(self.reference["route"], self.startup["route"])

    def _publish_startup(self):
        self.read_request = {"instance_id": self.instance, "sql": "SELECT 1"}
        self.test.assertEqual(
            self.request(self.sock, "/database/read", self.read_request)[0],
            503,
        )
        self.test.assertEqual(
            self.raw_request(
                self.sock, self.startup["route"], self.request_body
            )[0],
            403,
        )
        self.missing = {"generation": "00000000-0000-0000-0000-000000000000"}
        self.test.assertEqual(
            self.request(
                self.sock, self.startup["route"], self.missing, self.secret
            )[0],
            400,
        )
        self.test.assertEqual(
            self.request(self.sock, "/database/read", self.read_request)[0],
            503,
        )
        self.before = time.perf_counter_ns()
        self.reply = self.raw_request(
            self.sock, self.startup["route"], self.request_body, self.secret
        )
        self.elapsed = time.perf_counter_ns() - self.before
        self.test.assertEqual(
            self.reply, (self.reference["status"], self.response_body)
        )
        self.test.assertEqual(
            self.hashes[f"{self.startup['after']}/project.duckdb"],
            self.startup["after_database_sha256"],
        )
        self.verify_staged(
            self.startup["generation"],
            self.pinned(self.startup["submission"])
            .read_text()
            .removesuffix("\n"),
            self.pinned(self.startup["stream"]).read_bytes(),
        )
        self.expected_scopes = next(
            frame[1]
            for frame in map(
                json.loads,
                self.pinned(self.startup["stream"]).read_text().splitlines(),
            )
            if isinstance(frame, list) and frame[0] == "deferred_archives"
        )
        for loop_sql, loop_rows in (
            (
                "SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis",
                [[1, 0]],
            ),
            (
                "SELECT model_path, digest, generation_digest FROM ops.c115_model_pin",
                [self.manifest["model_pin"]],
            ),
            (
                "SELECT capture_mode, deferred FROM ops.source_generations WHERE scope='atoms'",
                [["foreground", self.expected_scopes]],
            ),
        ):
            self.sql = loop_sql
            self.rows = loop_rows
            self.test.assertEqual(
                self.request(
                    self.sock,
                    "/database/read",
                    {"instance_id": self.instance, "sql": self.sql},
                ),
                (200, {"result": {"rows": self.rows}}),
            )
        self.matched = self.compare_snapshot(self.startup["after"])
        self.source_graph = json.loads(
            self.pinned(self.startup["stream"]).read_bytes().splitlines()[-1]
        )["result"]

    def _check_startup_graph(self):
        for loop_table, loop_expected in (
            (
                "import_nodes",
                [row + [None] for row in self.source_graph["facts"][0]],
            ),
            ("module_imports", self.source_graph["facts"][1]),
            ("import_edges", self.source_graph["facts"][2]),
        ):
            self.table = loop_table
            self.expected = loop_expected
            self.status, self.observed = self.request(
                self.sock,
                "/database/read",
                {
                    "instance_id": self.instance,
                    "sql": f"SELECT * FROM {self.table}",
                },
            )
            self.test.assertEqual(self.status, 200)
            self.test.assertCountEqual(
                self.observed["result"]["rows"], self.expected
            )
        self.test.assertEqual(
            self.request(
                self.sock,
                self.startup["route"],
                self.reference["request_json"],
                self.secret,
            )[0],
            400,
        )
        self.startup_observation = {
            "status": self.reply[0],
            "body": json.loads(self.reply[1]),
            "elapsed_ns": self.elapsed,
            "after_queries": self.matched,
            "graph_fact_tables": [
                "import_nodes",
                "module_imports",
                "import_edges",
            ],
        }

    def _load_case(self):
        self.before = self.compare_snapshot(self.case["before"])
        for loop_label in ("before", "after"):
            self.label = loop_label
            self.checkpoint = self.case[f"{self.label}_database"]
            self.test.assertEqual(
                self.checkpoint["path"],
                f"{self.case[self.label]}/project.duckdb",
            )
            self.test.assertEqual(
                self.hashes[self.checkpoint["path"]], self.checkpoint["sha256"]
            )
        self.artifacts = {}
        for loop_key in (
            "wire",
            "submission",
            "stream",
            "request_body",
            "response_body",
        ):
            self.key = loop_key
            self.name = self.case[self.key]
            self.test.assertEqual(
                self.hashes[self.name], self.case[f"{self.key}_sha256"]
            )
            self.artifacts[self.key] = self.pinned(self.name).read_bytes()
            self.compared_files.add(self.name)
        self.reference = json.loads(self.artifacts["wire"])
        self.submission = (
            self.artifacts["submission"].decode("utf-8").removesuffix("\n")
        )
        self.stream = self.artifacts["stream"]
        self.generation = self.case["generation"]
        self.test.assertEqual(
            self.reference["request_json"], {"generation": self.generation}
        )
        self.test.assertEqual(
            self.reference["request_json"],
            json.loads(self.artifacts["request_body"]),
        )

    def _await_and_publish_startup(self):
        for loop__ in range(2000):
            self._ = loop__
            if self.sock.exists():
                break
            self.test.assertIsNone(
                self.process.poll(), "Atom replay exited before readiness"
            )
            time.sleep(0.005)
        else:
            self.test.fail("Atom replay did not become ready")
        self.startup_ns = time.perf_counter_ns() - self.launched
        if self.startup:
            self._read_startup_wire()
            self._publish_startup()
            self._check_startup_graph()
