"""Header audit and observation cases for C115 fixtures."""

import hashlib
import json
import os
from pathlib import Path

from test_process import request
from c115_test_contract import (
    ATOM,
    CREDENTIALS,
    REBUILD,
    REBUILD_BASIS,
    REBUILD_CREDENTIALS,
    STARTUP,
    WORKBENCH_TOKEN,
    event,
    scope,
)


def run_current_header_audit_and_observation(self):
    current = json.loads(
        Path(os.environ["C115_ACCEPTANCE_ORACLE"]).read_bytes()
    )
    self.assertEqual(
        current["source_commit"],
        "34ff806b0b7b3192f61b24f72f7474e5d22b3c19",
    )
    self.assertEqual(current["schema_mode"]["effective"], 2)
    self._check_observation_digests(current)
    config = self.workbench_config()
    grants = {
        **REBUILD_CREDENTIALS,
        "/database/atom-audit-basis": (
            "C45",
            "atom_audit_basis",
            "A" * 32,
        ),
        "/database/atom-audit-publication": (
            "C45",
            "atom_audit_publication",
            "B" * 32,
        ),
    }
    config["grants"] += [
        {"component": c, "token": t, "operations": [operation]}
        for c, operation, t in grants.values()
    ]
    self.start(config=config, profile="declared")

    def call(path, values, status=200, credential=None):
        base = (
            path
            if path in grants or path in CREDENTIALS
            else path.rsplit("/", 1)[0]
        )
        token = credential or (grants | CREDENTIALS)[base][2]
        code, payload = request(
            self.socket,
            path,
            {"instance_id": self.instance, **values},
            token,
            caller="C45",
        )
        self.assertEqual(code, status, (path, payload))
        return payload.get("result", payload.get("error"))

    def publish(
        base,
        submission,
        source=b"",
        facts=None,
        *,
        stage_status=200,
        commit_status=200,
    ):
        return self._publish_observation(
            call,
            base,
            submission,
            source,
            facts,
            stage_status=stage_status,
            commit_status=commit_status,
        )

    def facts(
        *,
        watcher=None,
        live=False,
        runtime=False,
        audit=(),
        rows=(),
        content=None,
    ):
        return {
            "watcher": watcher,
            "live_runs": live,
            "runtime_diagnostics": runtime,
            "audit_roles": list(audit),
            "declared_content": content is not None,
        }, [*(content or []), *rows]

    declarations = json.loads(
        Path(os.environ["C115_DECLARED_CONTENT_CONTROL"]).read_bytes()
    )["native"]

    def content(case, only=None):
        return self._declared_observation_content(declarations, case, only)

    inline = {"result_delivery": "inline"}

    def run(sql):
        reply = self.workbench("run", [sql], inline)
        self.assertIn("result", reply, (sql, reply))
        return reply["result"]

    def check_atoms(case):
        reported = run(
            "SELECT column_name,data_type FROM information_schema.columns WHERE table_schema='main' "
            "AND table_name='atoms' AND column_name LIKE 'header.%' AND column_name<>'header.relations' ORDER BY ordinal_position"
        )
        self.assertEqual(reported["rows"], current[case]["schema"])
        selected = run(
            "SELECT to_json(a)::VARCHAR FROM main.atoms a ORDER BY reference"
        )
        self.assertEqual(
            [json.loads(row[0]) for row in selected["rows"]],
            current[case]["rows"],
        )

    startup = {"capture": self.header, "catalog": self.catalog}
    publish(STARTUP, startup, self.inputs["stream.jsonl"], commit_status=400)
    publish(
        STARTUP,
        startup,
        self.inputs["stream.jsonl"],
        facts(watcher="snapshot", content=content("startup")),
    )
    check_atoms("startup")
    old_atom = run(
        'SELECT count(*) FROM atoms WHERE "content.summary" IS NOT NULL'
    )["query_id"]
    independent = run("SELECT 99")["query_id"]

    audit_base = "/database/atom-audit-basis"
    audit_pub = "/database/atom-audit-publication"
    call(
        audit_base,
        {"mode": "full"},
        status=403,
        credential=WORKBENCH_TOKEN,
    )
    full = call(audit_base, {"mode": "full", "limit": 1})
    self.assertEqual(len(full["rows"]), 1)
    audit_roles = self._observation_audit_roles(current)
    receipt = publish(
        audit_pub, {"basis": full["basis"]}, facts=facts(audit=audit_roles)
    )
    self.assertFalse(receipt["pending"])
    older_seed = call(audit_base, {"mode": "full"})

    area = scope(event("create", new_path=self.added))
    atom = self.atom_basis(area)
    watch = next(
        row for row in current["watcher"] if row["operation"] == "create"
    )
    publish(
        ATOM,
        self.atom_submission(atom, area),
        self.inputs["delta.jsonl"],
        facts(
            watcher="delta",
            rows=[["change_log", watch]],
            content=content("full", only=self.added),
        ),
    )
    check_atoms("delta")
    self.assertEqual(
        self.workbench("page", [old_atom, 0], inline)["result"]["rows"],
        [[2]],
    )
    self.assertEqual(
        self.workbench("page", [independent, 0], inline)["result"]["rows"],
        [[99]],
    )
    self.assertEqual(
        run("SELECT operation,new_path FROM ops.change_log")["rows"],
        [["create", self.added]],
    )

    lagged = publish(
        audit_pub,
        {"basis": older_seed["basis"]},
        facts=facts(audit=audit_roles),
    )
    self.assertTrue(lagged["pending"])
    pending = call(audit_base, {"mode": "delta"})
    self.assertEqual(pending["basis"]["coverage"], [self.added])
    self.assertEqual(len(pending["rows"]), 1)
    full = call(audit_base, {"mode": "full"})
    issue_rows = [
        [role, row] for role in audit_roles for row in current["audit"][role]
    ]
    publish(
        audit_pub,
        {"basis": full["basis"]},
        facts=facts(audit=audit_roles, rows=issue_rows),
    )
    publish(
        audit_pub,
        {"basis": pending["basis"]},
        facts=facts(audit=audit_roles),
        stage_status=409,
    )

    def read_audit(role):
        return sorted(run(f"SELECT * FROM main.{role}")["rows"], key=repr)

    for role in audit_roles:
        self.assertEqual(
            read_audit(role), sorted(current["audit"][role], key=repr)
        )
    self.assertEqual(
        run("SELECT count(*) FROM mrt.issues_atoms")["rows"], [[0]]
    )

    self._check_observation_rebuilds(
        current, call, run, publish, facts, inline
    )

    self.assertEqual(
        self.workbench("page", [independent, 0], inline)["result"]["rows"],
        [[99]],
    )

    full_source = (
        Path(os.environ["C115_ACCEPTANCE_ORACLE"])
        .with_name("current-full-refresh.jsonl")
        .read_bytes()
    )
    self.assertEqual(
        hashlib.sha256(full_source).hexdigest(),
        current["full_refresh_sha256"],
    )
    candidate = call(REBUILD_BASIS, {"target": "all"})
    snapshot_rows = (
        [["change_log", row] for row in current["watcher"]]
        + [["live_runs", row] for row in current["live_runs"]]
        + [
            ["runtime_diagnostics", row]
            for row in current["runtime_diagnostics"]
        ]
        + issue_rows
    )
    replaced = publish(
        REBUILD,
        {"basis": candidate["basis"]},
        full_source,
        facts(
            watcher="snapshot",
            live=True,
            runtime=True,
            audit=audit_roles,
            rows=snapshot_rows,
            content=content("full"),
        ),
    )
    independent = replaced["result_ids"][independent]
    check_atoms("delta")
    for role in audit_roles:
        self.assertEqual(
            read_audit(role), sorted(current["audit"][role], key=repr)
        )
    self.assertEqual(
        run("SELECT operation FROM ops.change_log ORDER BY observed_at")[
            "rows"
        ],
        [[row["operation"]] for row in current["watcher"]],
    )
    self.assertEqual(
        run("SELECT * FROM ops.live_runs")["rows"], current["live_runs"]
    )
    self.assertEqual(
        run("SELECT * FROM ops.runtime_observations")["rows"],
        current["runtime_diagnostics"],
    )

    audit_target = "atom_parse_issues"
    basis = call(REBUILD_BASIS, {"target": audit_target})
    publish(
        REBUILD,
        {"basis": basis["basis"]},
        facts=facts(audit=[audit_target]),
    )
    self.assertEqual(read_audit(audit_target), [])
    self.assertEqual(
        read_audit("atom_schema_issues"),
        sorted(current["audit"]["atom_schema_issues"], key=repr),
    )

    before = call(REBUILD_BASIS, {"target": "all"})
    changed_header = run(
        'SELECT "header.context.container.component" FROM atoms ORDER BY reference'
    )
    watch_id = run("SELECT operation FROM ops.change_log ORDER BY observed_at")
    publish(
        REBUILD,
        {"basis": before["basis"]},
        self.inputs["stream.jsonl"],
        facts(
            watcher="snapshot",
            live=True,
            runtime=True,
            content=content("startup"),
        ),
        commit_status=400,
    )
    self.assertEqual(call(REBUILD_BASIS, {"target": "all"}), before)
    check_atoms("delta")
    self._check_retained_observations((changed_header, watch_id), inline)
    self.assertEqual(
        self.workbench("page", [independent, 0], inline)["result"]["rows"],
        [[99]],
    )
