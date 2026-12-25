"""Run fresh Lean-generated fixtures through the bound load_anechoic entry."""

import ast
import json
import sys
from dataclasses import replace
from importlib import import_module
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    DatabaseCallError,
    DatabaseOutcomeUnknown,
)
c211 = import_module(
    "ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared"
)

HERE = Path(__file__).resolve().parent


def check_source(active):
    package = HERE.parent / "load_anechoic"
    sidecar = package / "load_anechoic__spec_bind.yaml"
    assert list(HERE.parent.rglob("*__spec_bind.yaml")) == [sidecar]
    assert sidecar.read_text() == "implements:\n  - AN-S-5352@3\n", (
        "C211: incorrect Active Atom pin"
    )
    atom = active.read_text()
    front = atom.split("\n---\n", 1)[0]
    assert all(
        line in front.splitlines()
        for line in (
            "atom_id: AN-S-5352",
            "  component: C211",
            "  status: active",
            "  version: 3",
        )
    )
    assert (
        'def endpoint_id : String := "EP23"' in atom
        and "def load_anechoic" in atom
    )
    entry = ast.parse((HERE.parent / "load_anechoic__shared.py").read_text())
    public = [
        node.name
        for node in entry.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and not node.name.startswith("_")
    ]
    assert public == ["load_anechoic"]
    db_calls = [
        node.func.attr
        for node in ast.walk(entry)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "adapter"
    ]
    assert db_calls == ["write_sql", "write_sql"], (
        "C211 DB writes bypass the bound C209 write_sql endpoint"
    )
    for path in (HERE.parent / "load_anechoic__shared.py", *package.glob("*.py")):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert all(
                    alias.name.split(".", 1)[0]
                    not in {
                        "duckdb",
                        "sqlite3",
                        "socket",
                        "subprocess",
                        "os",
                        "urllib",
                        "requests",
                    }
                    for alias in node.names
                ), path
            if (
                isinstance(node, ast.ImportFrom)
                and node.level == 0
                and node.module is not None
            ):
                assert node.module.split(".", 1)[0] not in {
                    "duckdb",
                    "sqlite3",
                    "socket",
                    "subprocess",
                    "os",
                    "urllib",
                    "requests",
                }, path
            if isinstance(node, ast.Call):
                forbidden = {
                    "open",
                    "read_bytes",
                    "read_text",
                    "write_bytes",
                    "write_text",
                    "unlink",
                    "eval",
                    "exec",
                    "__import__",
                }
                assert getattr(node.func, "id", None) not in forbidden, path
                assert getattr(node.func, "attr", None) not in forbidden, path


def change(data):
    op = data["operation"]
    if op == "move":
        return c211.Change("renamed", data["previous_path"], data["path"])
    if op == "create":
        return c211.Change("created", data["path"])
    if op == "edit":
        return c211.Change("changed", data["path"])
    assert op == "remove", op
    return c211.Change("removed", data["path"])


def request(data):
    batch = dict(data["batch"])
    batch["scope"] = c211.Scope(**batch["scope"])
    batch["changes"] = tuple(map(change, batch.pop("observed_changes")))
    batch["covered_paths"] = tuple(batch["covered_paths"])
    if isinstance(batch["basis"], dict):
        batch["basis"] = json.dumps(batch["basis"], sort_keys=True)
    return c211.LoadRequest(attempt_id=data["attempt_id"], **batch)


def capture(data):
    items = []
    for item in data["changes"]:
        carrier = dict(item["carrier"])
        kind = carrier.pop("kind")
        cls = {
            "parsed": c211.StagedAtom,
            "malformed": c211.IngestionIssue,
            "removed": c211.Removed,
        }[kind]
        items.append(
            c211.CapturedChange(change(item["change"]), cls(**carrier))
        )
    roots = data["enumerated_roots"]
    return c211.Capture(tuple(items), None if roots is None else tuple(roots))


class _Writer(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    project: str
    runtime: str
    instance_id: str
    database: str
    storage_id: str
    mode: Literal["RW"]
    original_component: Literal["C211"]
    connection_id: str


class Recorder:
    def __init__(self, scenario=None):
        self.calls = []
        self.scenario = scenario

    def _reply(self, writer, tx):
        if self.scenario == "refused-start" and tx.endswith("/start"):
            raise DatabaseCallError(
                {"invocation_id": tx, "error": {"code": "invalid_input"}}
            )
        if self.scenario and tx.endswith("/" + self.scenario):
            raise DatabaseOutcomeUnknown("fixture interrupted write reply")
        return {
            "outcome": {
                "connection_id": writer.connection_id,
                "commit_id": "commit:" + tx,
            }
        }

    def write_sql(
        self,
        writer,
        invocation,
        tx,
        sql=None,
        params=(),
        *,
        context=None,
        statements=None,
        batch_context=None,
    ):
        if statements is None:
            assert context is not None
            self.calls.append(
                ("write", invocation, tx, [(sql, params)], context.operation)
            )
        else:
            assert batch_context is not None
            self.calls.append(
                ("batch", invocation, tx, statements, batch_context.operation)
            )
        return self._reply(writer, tx)


def normalize(statements):
    result = []
    for sql, params in statements:
        if sql.startswith("CREATE TEMP TABLE c211_capture AS "):
            rows = json.loads(params[0])
            assert len({row["filepath"] for row in rows}) == len(rows)
            params = [sorted(rows, key=lambda row: row["filepath"])]
        result.append((sql, params))
    return result


def _check_expected_case(case, exercise, model_verdicts):
    def write(step, req, statement):
        tx = f"{req.attempt_id}/{step}"
        return (
            "write",
            tx,
            tx,
            [(statement["sql"], statement["params"])],
            "load_anechoic",
        )

    req, reply, calls = exercise(case)
    result = reply.error if reply.error is not None else reply.result
    expected = case["expected"]
    if not expected["admitted"]:
        assert isinstance(result, c211.LoadError), (
            f"C211 admitted refused request: {case['name']}"
        )
        assert result.code == "invalid_input" and not result.is_unknown, case[
            "name"
        ]
        assert calls == [] and not result.confirmed_effects, case["name"]
    elif expected["capture"] == "invalid_capture":
        assert result.code == "invalid_capture" and not result.is_unknown, (
            case["name"]
        )
        assert not result.additional_errors, case["name"]
        assert calls == [
            write("start", req, case["start"]),
            ("capture",),
            write("failed", req, case["fail"]),
        ]
        assert len(result.confirmed_effects) == 2
    else:
        assert (
            isinstance(result, c211.StagingCommit) and result.request == req
        ), case["name"]
        assert (
            calls[:2] == [write("start", req, case["start"]), ("capture",)]
            and len(calls) == 3
        )
        kind, inv, tx, actual, operation = calls[2]
        assert (kind, inv, tx, operation) == (
            "batch",
            case["stage"]["transaction_id"],
            case["stage"]["transaction_id"],
            "load_anechoic",
        )
        assert (
            result.database_commit.transaction_id == tx
            and len(result.confirmed_effects) == 2
        )
        expected_sql = normalize(
            (s["sql"], s["params"]) for s in case["stage"]["statements"]
        )
        assert normalize(actual) == expected_sql, (
            f"C211 stage SQL or parameters differ: {case['name']}"
        )
    if case["name"] in model_verdicts:
        assert (
            isinstance(result, c211.StagingCommit) and not result.format_issues
        ), case["name"]


def _check_settlement(cases, good, exercise, statement):
    _, foreign, calls = exercise(
        good, statement_grant=replace(statement, original_component="C204")
    )
    assert (
        foreign.error is not None
        and foreign.error.code == "invalid_input"
        and not calls
    ), "C211 accepted foreign grant owner"
    _, refused, calls = exercise(good, "refused-start")
    assert (
        refused.error is not None
        and refused.error.code == "required_request_refused"
    ), "C211 leaked a required DB refusal as caller input error"
    assert (
        not refused.is_unknown
        and not refused.confirmed_effects
        and len(calls) == 1
    )
    invalid = next(
        case for case in cases if case["name"] == "incomplete_enumeration"
    )
    for case, step, count in (
        (good, "start", 1),
        (good, "stage", 3),
        (invalid, "failed", 3),
    ):
        _, reply, calls = exercise(case, step)
        result = reply.error
        assert len(calls) == count, (step, calls, result)
        assert reply.is_unknown, (
            f"C211 failed to propagate unknown settlement: {step}"
        )
        if step == "failed":
            assert (
                result.code == "invalid_capture"
                and result.additional_errors[0].code
                == "commit_outcome_unknown"
            )
        else:
            assert (
                result.code == "commit_outcome_unknown"
                and not result.additional_errors
            )
        assert len(result.confirmed_effects) == (0 if step == "start" else 1)


def check_cases(path):
    document = json.loads(path.read_text())
    assert document["schema"] == "c211-load-cases/v1" and document["cases"]
    scope = document["database"]["scope"]
    c209_scope = dict(
        **scope,
        database="fixture",
        storage_id="fixture-store",
        target="fixture-db",
        operation="load_anechoic",
        original_component="C211",
    )
    writer = _Writer(
        **scope,
        database="fixture",
        storage_id="fixture-store",
        mode="RW",
        original_component="C211",
        connection_id=document["database"]["writer"]["connection_id"],
    )
    statement = c211.AdmissionContext(**c209_scope, authority_ref="statements")
    batch = c211.BatchAdmissionContext(**c209_scope, authority_ref="batch")
    w = document["watcher"]
    watcher = c211.WatcherAdmission(
        c211.Scope(**w["scope"]), w["id"], tuple(w["anechoic_roots"])
    )

    def exercise(case, scenario=None, *, statement_grant=statement):
        adapter = Recorder(scenario)
        req = request(case["request"])
        observed = capture(case["capture"])

        def read(received):
            adapter.calls.append(("capture",))
            assert received == req
            return observed

        reply = c211.load_anechoic(
            adapter,
            writer,
            watcher,
            req,
            read,
            statement_grant=statement_grant,
            batch_grant=batch,
            trace="generated-trace",
        )
        assert isinstance(reply, c211.PipelineReply), (
            "C211 callable omitted PipelineReply"
        )
        assert reply.warnings == ()
        assert reply.result is None or reply.error is None
        if reply.error is not None:
            assert reply.error.trace == (
                None
                if reply.error.code == "invalid_input"
                else "generated-trace"
            )
            assert all(
                error.trace == "generated-trace"
                for error in reply.additional_errors
            )
            assert reply.confirmed_effects == reply.error.confirmed_effects
        else:
            assert reply.result is not None
            assert reply.confirmed_effects == reply.result.confirmed_effects
        return req, reply, adapter.calls

    cases = document["cases"]
    assert len({c["name"] for c in cases}) == len(cases)
    model_verdicts = {
        c["name"]: c["c213_model_accepts"]
        for c in cases
        if "c213_model_accepts" in c
    }
    assert model_verdicts == {
        "model_valid_decision": True,
        "model_revision_zero": False,
        "model_missing_id": False,
    }
    for case in cases:
        _check_expected_case(case, exercise, model_verdicts)
    good = next(case for case in cases if case["name"] == "initial")
    _check_settlement(cases, good, exercise, statement)

    class BrokenRecorder(Recorder):
        def write_sql(self, *args, **kwargs):
            raise RuntimeError("unexpected Python fault")

    try:
        c211.load_anechoic(
            BrokenRecorder(),
            writer,
            watcher,
            request(good["request"]),
            lambda _: capture(good["capture"]),
            statement_grant=statement,
            batch_grant=batch,
            trace="generated-trace",
        )
    except RuntimeError as fault:
        assert str(fault) == "unexpected Python fault"
    else:
        raise AssertionError("C211 concealed unexpected Python fault")
    print(
        f"PASS {len(cases)} Lean-generated C211 endpoint cases and 3 settlement controls "
        f"(including {len(model_verdicts)} C213 Model boundary cases)"
    )


if __name__ == "__main__":
    check_source(Path(sys.argv[1]))
    check_cases(Path(sys.argv[2]))
