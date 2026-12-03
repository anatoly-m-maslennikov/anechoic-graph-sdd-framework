"""C115 opt-in publication admission and replay of real Current carrier wire."""

import hashlib
import json
import os
import unittest
from copy import deepcopy
from uuid import uuid4


from c115_test_contract import (
    ATOM,
    REBUILD,
    REBUILD_BASIS,
    REBUILD_CREDENTIALS,
    WORKBENCH_TOKEN,
    event,
    scope,
)
from c115_startup_cases import (
    run_runtime_binding_and_route_separation,
    run_cold_activation_rolls_back_and_retries,
    run_full_reconciliation_and_selected_checkpoint_restart,
    run_archive_uses_committed_pending_scope,
    run_selected_requires_observed_header_mode,
)
from c115_rebuild_cases import (
    run_rebuild_grants_scope_rollback_and_result_remap,
    run_graph_rebuild_keeps_atoms_structure_and_unrelated_results,
)
from c115_atom_cases import (
    run_selected_workbench_grant_denials,
    run_current_delta_stale_commit_rollback_and_scope,
    run_native_profile_required_facts_and_query_log_remap,
)
from c115_content_cases import (
    run_strict_declared_content_without_audit_credentials,
)
from c115_observation_cases import (
    run_current_header_audit_and_observation,
)
from c115_workbench_assertions import WorkbenchAssertionSupport
from c115_fixture_support import FixtureSupport
from c115_workbench_receipts import (
    check_frozen_receipts,
    check_workbench_receipts,
)


@unittest.skipUnless(
    os.environ.get("C115_TYPED_SPECIMEN"), "no typed publication specimen"
)
class TypedPublication(
    FixtureSupport, WorkbenchAssertionSupport, unittest.TestCase
):
    def test_selected_workbench_grant_denials(self):
        run_selected_workbench_grant_denials(self)

    def test_selected_workbench_receipts_and_effects(self):
        check_workbench_receipts(self)

    @unittest.skipUnless(
        os.environ.get("C115_CURRENT_WIRE"), "no frozen Workbench receipts"
    )
    def test_selected_frozen_run_page_check(self):
        check_frozen_receipts(self)

    def test_runtime_binding_and_route_separation(self):
        run_runtime_binding_and_route_separation(self)

    def test_cold_activation_rolls_back_and_retries(self):
        run_cold_activation_rolls_back_and_retries(self)

    def test_full_reconciliation_and_selected_checkpoint_restart(self):
        run_full_reconciliation_and_selected_checkpoint_restart(self)

    def test_current_delta_stale_commit_rollback_and_scope(self):
        run_current_delta_stale_commit_rollback_and_scope(self)

    def _assert_bad_delta_rejected(self, pins, selected_scope, basis):
        submission = self.atom_submission(basis, selected_scope)
        delta = self.inputs["delta.jsonl"]
        bad = delta.replace(
            b'"context": {"container": {"component": "C00"}}',
            b'"context": {"template": "epic", "container": {"component": "C00"}}',
            1,
        )
        self.assertNotEqual(bad, delta)
        generation = self.stage(ATOM, bad)
        self.seal(ATOM, generation, submission)
        failure = self.commit(ATOM, generation, expected=400)
        self.assertEqual(failure["scope"], [self.added])
        self.assertEqual(failure["generation"], generation)
        self.assertIn("direct Component containment", failure["message"])
        self.assertEqual(self.atom_basis(selected_scope), basis)
        self.assertEqual(self.lookup(pins, "AN-S-2"), [])
        return submission, delta

    def _assert_moved_atom_scope(self):
        old_directory, _ = self.added.rsplit("/", 1)
        new_directory = f"{self.control}/moved"
        moved = self.atom_basis(
            scope(
                event("move", old_directory, new_directory),
                directories=[new_directory],
            )
        )
        self.assertEqual(
            moved["capture"]["paths"], sorted([old_directory, new_directory])
        )
        self.assertEqual(moved["capture"]["prior"]["paths"], [self.added])
        self.assertEqual(
            self.atom_basis(scope(full=True))["capture"]["operation"],
            "capture",
        )

    def _assert_atom_scope_filtering(self):
        self.assertIsNone(
            self.atom_basis(scope(event("create", new_path="pkg/example.py")))[
                "capture"
            ]
        )
        generated = f"{self.control}/000_ANECHOIC_framework/AN-S-123.md"
        self.assertIsNone(
            self.atom_basis(scope(event("create", new_path=generated)))[
                "capture"
            ]
        )
        self.atom_basis(
            scope(event("create", new_path=f"{self.control}/../foreign")),
            expected=400,
        )
        self.atom_basis(
            scope(
                event("create", new_path=self.added),
                directories=[self.control],
            ),
            expected=400,
        )
        root_goal = "AN-S-9-SPEC-PROJECT_GOAL--goal.md"
        self.assertEqual(
            self.atom_basis(scope(event("create", new_path=root_goal)))[
                "capture"
            ]["paths"],
            [root_goal],
        )

    def test_archive_uses_committed_pending_scope(self):
        run_archive_uses_committed_pending_scope(self)

    def test_rebuild_grants_scope_rollback_and_result_remap(self):
        run_rebuild_grants_scope_rollback_and_result_remap(self)

    def _check_rebuild_admission(self, basis, call):
        self.assertEqual(
            basis("realization_graph", expected=400)["message"],
            "Realization Graph is disabled",
        )
        self.assertIn(
            "Unknown Workbench rebuild target",
            basis("unknown", expected=400)["message"],
        )
        for route, payload, token in (
            (
                REBUILD_BASIS,
                {"target": "all"},
                REBUILD_CREDENTIALS[REBUILD][2],
            ),
            (
                REBUILD + "/commit",
                {"generation": str(uuid4())},
                REBUILD_CREDENTIALS[REBUILD_BASIS][2],
            ),
            (REBUILD_BASIS, {"target": "all"}, WORKBENCH_TOKEN),
        ):
            self.assertEqual(
                call(route, payload, token=token, expected=403)["code"],
                "database_grant_denied",
            )
        call(
            REBUILD_BASIS,
            {"target": "all", "instance_id": "foreign"},
            expected=403,
        )
        call(REBUILD_BASIS, {"target": "all"}, caller="C111", expected=403)
        call(
            REBUILD + "/stage",
            {
                "generation": str(uuid4()),
                "instance_id": "foreign",
                "ordinal": 0,
                "payload": [10],
            },
            expected=403,
        )

    def test_graph_rebuild_keeps_atoms_structure_and_unrelated_results(self):
        run_graph_rebuild_keeps_atoms_structure_and_unrelated_results(self)

    def _graph_rebuild_config(self):
        config = self.workbench_config()
        config["publication"]["realization_options"] = {}
        config["grants"] += [
            {"component": caller, "token": token, "operations": [operation]}
            for caller, operation, token in REBUILD_CREDENTIALS.values()
        ]
        return config

    @unittest.skipUnless(
        os.environ.get("C115_ACCEPTANCE_ORACLE")
        and os.environ.get("C115_DECLARED_CONTENT_CONTROL"),
        "no pinned Current facts",
    )
    def test_current_header_audit_and_observation(self):
        run_current_header_audit_and_observation(self)

    def _check_retained_observations(self, observations, inline):
        for retained in observations:
            self.assertEqual(
                self.workbench("page", [retained["query_id"], 0], inline)[
                    "result"
                ]["rows"],
                retained["rows"],
            )

    def _check_observation_digests(self, current):
        for name, digest in current["capture_sha256"].items():
            self.assertEqual(
                hashlib.sha256(self.inputs[name]).hexdigest(), digest
            )

    @staticmethod
    def _observation_audit_roles(current):
        return sorted(
            role
            for role in current["audit"]
            if role != "atom_duplicate_revision_issues"
        )

    def _declared_observation_content(self, declarations, case, only=None):
        rows = declarations[case]
        if only is not None:
            rows = [row for row in rows if f"{row[0]}/{row[1]}" == only]
        return [
            ["declared_content_schema", declarations["schema"]],
            *[["declared_content_row", row] for row in rows],
        ]

    def _check_observation_rebuilds(
        self, current, call, run, publish, facts, inline
    ):
        for target, role, coverage, sql in (
            (
                "ops.change_log",
                "change_log",
                {"watcher": "snapshot"},
                "SELECT operation FROM ops.change_log ORDER BY observed_at",
            ),
            (
                "ops.live_runs",
                "live_runs",
                {"live": True},
                "SELECT * FROM ops.live_runs",
            ),
            (
                "ops.runtime_observations",
                "runtime_diagnostics",
                {"runtime": True},
                "SELECT * FROM ops.runtime_observations",
            ),
        ):
            basis = call(REBUILD_BASIS, {"target": target})
            data = [
                [role, row]
                for row in current["watcher" if role == "change_log" else role]
            ]
            old = run(sql)
            fresh = publish(
                REBUILD,
                {"basis": basis["basis"]},
                facts=facts(**coverage, rows=data),
            )
            value = run(sql)["rows"]
            expected = (
                [[row["operation"]] for row in current["watcher"]]
                if role == "change_log"
                else current[role]
            )
            self.assertEqual(value, expected)
            self.assertEqual(
                self.workbench(
                    "page",
                    [fresh["result_ids"][old["query_id"]], 0],
                    inline,
                )["result"]["rows"],
                value,
            )
            covered_empty = call(REBUILD_BASIS, {"target": target})
            publish(
                REBUILD,
                {"basis": covered_empty["basis"]},
                facts=facts(**coverage),
            )
            self.assertEqual(run(sql)["rows"], [])

    def _publish_observation(
        self,
        call,
        base,
        submission,
        source=b"",
        facts=None,
        *,
        stage_status=200,
        commit_status=200,
    ):
        prefix = b""
        if facts is not None:
            coverage, rows = facts
            frames = [
                ["publication_facts", coverage],
                *rows,
                ["publication_facts_end", None],
            ]
            prefix = b"".join(
                json.dumps(frame).encode() + b"\n" for frame in frames
            )
        payload = prefix + source
        generation = str(uuid4())
        parts = [payload[i : i + 613] for i in range(0, len(payload), 613)]
        for ordinal, part in enumerate(parts):
            call(
                base + "/stage",
                {
                    "generation": generation,
                    "ordinal": ordinal,
                    "payload": list(part),
                },
            )
        sealed = call(
            base + "/seal",
            {
                "generation": generation,
                "part_count": len(parts),
                "byte_count": len(payload),
                "stream_sha256": hashlib.sha256(payload).hexdigest(),
                "fact_prefix": facts is not None,
                "submission": submission,
            },
            stage_status,
        )
        if stage_status != 200:
            return sealed
        return call(
            base + "/commit", {"generation": generation}, commit_status
        )

    @unittest.skipUnless(
        os.environ.get("C115_DECLARED_CONTENT_CONTROL"),
        "no pinned Content oracle",
    )
    def test_strict_declared_content_without_audit_credentials(self):
        run_strict_declared_content_without_audit_credentials(self)

    def test_native_profile_required_facts_and_query_log_remap(self):
        run_native_profile_required_facts_and_query_log_remap(self)

    def _native_profile_config(self):
        config = self.workbench_config()
        config["grants"] += [
            {"component": c, "operations": [operation], "token": token}
            for c, operation, token in REBUILD_CREDENTIALS.values()
        ]
        invalid = deepcopy(config)
        invalid["grants"] += [
            {"component": "C45", "operations": [op], "token": letter * 32}
            for op, letter in (
                ("atom_audit_basis", "A"),
                ("atom_audit_publication", "B"),
            )
        ]
        self.start(config=invalid, profile="native", rejected=True)
        return config

    def test_selected_requires_observed_header_mode(self):
        run_selected_requires_observed_header_mode(self)
