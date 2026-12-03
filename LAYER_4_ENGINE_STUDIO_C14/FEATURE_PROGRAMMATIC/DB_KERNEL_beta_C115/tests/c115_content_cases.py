"""Declared content cases for standalone C115 fixtures."""

import hashlib
import json
import os
from copy import deepcopy
from pathlib import Path

from test_process import request
from c115_test_contract import (
    ATOM,
    STARTUP,
    WORKBENCH_TOKEN,
    event,
    scope,
)


def run_strict_declared_content_without_audit_credentials(self):
    control = Path(os.environ["C115_DECLARED_CONTENT_CONTROL"])
    declarations = json.loads(control.read_bytes())
    self.start(config=self.workbench_config(), profile="declared")
    startup = {"capture": self.header, "catalog": self.catalog}
    inline = {"result_delivery": "inline"}

    def publish(
        route,
        submission,
        source,
        case,
        *,
        watcher=None,
        status=200,
        rows=None,
    ):
        facts = {
            "watcher": watcher,
            "live_runs": False,
            "runtime_diagnostics": False,
            "audit_roles": [],
            "declared_content": case is not None,
        }
        prefix = [["publication_facts", facts]]
        if case is not None:
            prefix += [["declared_content_schema", case["schema"]]]
            prefix += [["declared_content_row", row] for row in rows]
        prefix += [["publication_facts_end", None]]
        payload = (
            b"".join(json.dumps(frame).encode() + b"\n" for frame in prefix)
            + source
        )
        generation = self.stage(route, payload)
        self.call(
            route + "/seal",
            {
                "generation": generation,
                "part_count": 2,
                "byte_count": len(payload),
                "stream_sha256": hashlib.sha256(payload).hexdigest(),
                "fact_prefix": True,
                "submission": submission,
            },
        )
        return self.commit(route, generation, status)

    source = self.inputs["stream.jsonl"]
    selected = declarations["selected"]
    expanded = declarations["expanded"]

    def check_declared_startup():
        publish(STARTUP, startup, source, None, watcher="snapshot", status=400)
        publish(
            STARTUP,
            startup,
            source,
            selected,
            rows=selected["startup"],
            status=400,
        )
        publish(
            STARTUP,
            startup,
            source,
            selected,
            watcher="snapshot",
            status=400,
            rows=[],
        )
        wrong_digest = deepcopy(selected["startup"])
        wrong_digest[0][2] = "0" * 64
        publish(
            STARTUP,
            startup,
            source,
            selected,
            watcher="snapshot",
            status=400,
            rows=wrong_digest,
        )
        publish(
            STARTUP,
            startup,
            source,
            selected,
            watcher="snapshot",
            rows=selected["startup"],
        )
        audit_status, _ = request(
            self.socket,
            "/database/atom-audit-basis",
            {"instance_id": self.instance, "mode": "full"},
            WORKBENCH_TOKEN,
            caller="C45",
        )
        self.assertEqual(audit_status, 403)

    check_declared_startup()

    sql = 'SELECT "content.claim.formal_claim" FROM atoms ORDER BY reference'
    old = self.workbench("run", [sql], inline)["result"]
    self.assertEqual(old["rows"], [[None]])
    self.assertEqual(
        self.workbench(
            "run",
            ["SELECT count(*) FROM mrt.atom_graph_relations"],
            inline,
        )["result"]["rows"],
        [[2]],
    )

    def check_declared_delta():
        area = scope(event("create", new_path=self.added))
        basis = self.atom_basis(area)
        delta = self.atom_submission(basis, area)
        source = self.inputs["delta.jsonl"]
        delta_row = next(
            row
            for row in selected["full"]
            if f"{row[0]}/{row[1]}" == self.added
        )
        publish(ATOM, delta, source, expanded, status=400, rows=[delta_row])
        self.assertEqual(self.atom_basis(area), basis)
        publish(ATOM, delta, source, selected, rows=[delta_row])
        self.assertEqual(
            self.workbench("page", [old["query_id"], 0], inline)["result"][
                "rows"
            ],
            [[None], [None]],
        )

    check_declared_delta()

    area = scope(full=True)
    basis = self.atom_basis(area)
    full_source = control.parent.joinpath(
        "current-full-refresh.jsonl"
    ).read_bytes()
    publish(
        ATOM,
        self.atom_submission(basis, area),
        full_source,
        expanded,
        rows=expanded["full"],
    )
    rows = [[row[3]["content.claim.formal_claim"]] for row in expanded["full"]]
    self.assertEqual(
        self.workbench("page", [old["query_id"], 0], inline)["result"]["rows"],
        rows,
    )
