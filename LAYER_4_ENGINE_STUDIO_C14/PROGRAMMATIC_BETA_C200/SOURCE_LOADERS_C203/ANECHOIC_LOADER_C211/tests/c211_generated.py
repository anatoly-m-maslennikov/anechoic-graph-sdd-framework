"""Run fresh Lean-generated fixtures through the bound load_anechoic entry."""

import ast
import json
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))

from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211 import load_anechoic as c211
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._c209 import DatabaseOutcomeUnknown


def check_source(active):
    package = HERE.parent / "load_anechoic"
    sidecar = package / "load_anechoic__spec_bind.yaml"
    assert list(HERE.parent.rglob("*__spec_bind.yaml")) == [sidecar]
    assert sidecar.read_text() == "implements:\n  - AN-S-5352@3\n"
    atom = active.read_text()
    front = atom.split("\n---\n", 1)[0]
    assert all(line in front.splitlines() for line in (
        "atom_id: AN-S-5352", "  component: C211", "  status: active", "  version: 3",
    ))
    assert "def endpoint_id : String := \"EP23\"" in atom and "def load_anechoic" in atom
    entry = ast.parse((package / "__init__.py").read_text())
    public = [node.name for node in entry.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
              and not node.name.startswith("_")]
    assert public == ["load_anechoic"]
    db_calls = [node.func.attr for node in ast.walk(entry) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "adapter"]
    assert sorted(db_calls) == ["internal_batch", "write_sql"]
    # C211 may call its ports, but its package has no direct filesystem, native
    # DB, network, or subprocess client. This is a static check, not a sandbox.
    for path in package.glob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert all(alias.name.split(".", 1)[0] not in
                           {"duckdb", "sqlite3", "socket", "subprocess", "os", "urllib", "requests"}
                           for alias in node.names), path
            if isinstance(node, ast.ImportFrom) and node.level == 0:
                assert node.module.split(".", 1)[0] not in {
                    "duckdb", "sqlite3", "socket", "subprocess", "os", "urllib", "requests",
                }, path
            if isinstance(node, ast.Call):
                forbidden = {"open", "read_bytes", "read_text", "write_bytes", "write_text", "unlink",
                             "eval", "exec", "__import__"}
                assert getattr(node.func, "id", None) not in forbidden, path
                assert getattr(node.func, "attr", None) not in forbidden, path


def change(data):
    op = data["operation"]
    if op == "move":
        return c211.Change("renamed", data["previous_path"], data["path"])
    return c211.Change({"create": "created", "edit": "changed", "remove": "removed"}[op], data["path"])


def request(data):
    batch = dict(data["batch"])
    batch["scope"] = c211.Scope(**batch["scope"])
    batch["changes"] = tuple(map(change, batch.pop("observed_changes")))
    batch["covered_paths"] = tuple(batch["covered_paths"])
    return c211.LoadRequest(attempt_id=data["attempt_id"], **batch)


def capture(data):
    items = []
    for item in data["changes"]:
        carrier = dict(item["carrier"])
        kind = carrier.pop("kind")
        cls = {"parsed": c211.StagedAtom, "malformed": c211.IngestionIssue, "removed": c211.Removed}[kind]
        items.append(c211.CapturedChange(change(item["change"]), cls(**carrier)))
    roots = data["enumerated_roots"]
    return c211.Capture(tuple(items), None if roots is None else tuple(roots))


class Recorder:
    def __init__(self, scenario=None):
        self.calls = []
        self.scenario = scenario

    def _reply(self, writer, tx):
        if self.scenario and tx.endswith("/" + self.scenario):
            raise DatabaseOutcomeUnknown("fixture interrupted write reply")
        return {"outcome": {"connection_id": writer.connection_id, "commit_id": "commit:" + tx}}

    def write_sql(self, writer, invocation, tx, sql, params, *, context):
        self.calls.append(("write", invocation, tx, [(sql, params)], context.operation))
        return self._reply(writer, tx)

    def internal_batch(self, writer, invocation, tx, statements, *, batch_context):
        self.calls.append(("batch", invocation, tx, statements, batch_context.operation))
        return self._reply(writer, tx)


def normalize(statements):
    result = []
    for sql, params in statements:
        if sql.startswith("CREATE TEMP TABLE c211_capture AS "):
            # Lean's HashMap traversal and JSON key order are not SQL semantics.
            rows = json.loads(params[0])
            assert len({row["filepath"] for row in rows}) == len(rows)
            params = [sorted(rows, key=lambda row: row["filepath"])]
        result.append((sql, params))
    return result


def check_cases(path):
    document = json.loads(path.read_text())
    assert document["schema"] == "c211-load-cases/v1" and document["cases"]
    scope = document["database"]["scope"]
    c209_scope = dict(**scope, database="fixture", storage_id="fixture-store", target="fixture-db",
                      operation="load_anechoic")
    writer = SimpleNamespace(**scope, database="fixture", storage_id="fixture-store", mode="RW",
                             connection_id=document["database"]["writer"]["connection_id"])
    statement = c211.AdmissionContext(**c209_scope, authority_ref="statements")
    batch = c211.BatchAdmissionContext(**c209_scope, authority_ref="batch")
    w = document["watcher"]
    watcher = c211.WatcherAdmission(c211.Scope(**w["scope"]), w["id"], tuple(w["anechoic_roots"]))

    def exercise(case, scenario=None):
        adapter = Recorder(scenario)
        req = request(case["request"])
        observed = capture(case["capture"])

        def read(received):
            adapter.calls.append(("capture",))
            assert received == req
            return observed

        try:
            result = c211.load_anechoic(adapter, writer, watcher, req, read,
                                       statement_grant=statement, batch_grant=batch)
        except c211.LoadError as exc:
            result = exc
        return req, result, adapter.calls

    def write(step, req, statement):
        tx = f"{req.attempt_id}/{step}"
        return ("write", tx, tx, [(statement["sql"], statement["params"])], "load_anechoic")

    cases = document["cases"]
    assert len({c["name"] for c in cases}) == len(cases)
    for case in cases:
        req, result, calls = exercise(case)
        expected = case["expected"]
        if not expected["admitted"]:
            assert result.code == "invalid_input" and not result.is_unknown, case["name"]
            assert calls == [] and not result.confirmed_effects, case["name"]
        elif expected["capture"] == "invalid_capture":
            assert result.code == "invalid_capture" and not result.is_unknown, case["name"]
            assert not result.additional_errors, case["name"]
            assert calls == [write("start", req, case["start"]), ("capture",), write("failed", req, case["fail"])]
            assert len(result.confirmed_effects) == 2
        else:
            # Every successful fixture comes with a Lean-generated transaction.
            assert isinstance(result, c211.StagingCommit) and result.request == req, case["name"]
            assert calls[:2] == [write("start", req, case["start"]), ("capture",)] and len(calls) == 3
            kind, inv, tx, actual, operation = calls[2]
            assert (kind, inv, tx, operation) == ("batch", case["stage"]["transaction_id"],
                                                   case["stage"]["transaction_id"], "load_anechoic")
            assert result.database_commit.transaction_id == tx and len(result.confirmed_effects) == 2
            assert normalize(actual) == normalize((s["sql"], s["params"]) for s in case["stage"]["statements"])
    good = next(case for case in cases if case["name"] == "initial")
    invalid = next(case for case in cases if case["name"] == "incomplete_enumeration")
    for case, step, count in ((good, "start", 1), (good, "stage", 3), (invalid, "failed", 3)):
        _, result, calls = exercise(case, step)
        assert len(calls) == count and result.is_unknown, (step, calls, result)
        if step == "failed":
            assert result.code == "invalid_capture" and result.additional_errors[0].code == "commit_outcome_unknown"
        else:
            assert result.code == "commit_outcome_unknown" and not result.additional_errors
        assert len(result.confirmed_effects) == (0 if step == "start" else 1)
    print(f"PASS {len(cases)} Lean-generated C211 endpoint cases and 3 settlement controls")


if __name__ == "__main__":
    check_source(Path(sys.argv[1]))
    check_cases(Path(sys.argv[2]))
