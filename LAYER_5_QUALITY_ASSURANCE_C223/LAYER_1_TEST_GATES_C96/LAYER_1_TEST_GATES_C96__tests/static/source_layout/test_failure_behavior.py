"""Check the same behavior through resolved AST paths, Lean, and a fault run."""

from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
import unittest

from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)

from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.failure_behavior_cases import (
    CASES,
    Observation,
)
from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.failure_path_fixture import (
    FailurePathFixture,
    call,
)


_POLICY = (
    "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/"
    "01_draft/AN-S-5421@1-draft-SWCS-POLICY--verify-selected-programmatic-policies-in-static.md"
)
_LEAN = os.environ.get("ANECHOIC_TEST_LEAN") or shutil.which("lean")
_ABORT_SOURCE = (
    "def invoke():\n    try:\n        execute()\n"
    "    except Exception:\n        rollback()\n        return error()\n"
)
_GENERATE = """
#eval IO.println (String.intercalate "\n" (
  [("denied", false, false), ("after", true, false), ("lost", false, true),
   ("after_lost", true, true)].map fun (name, committed, unknown) =>
    "QA:" ++ name ++ ":" ++ String.intercalate "," (allowedReplies committed unknown)))
"""


def _bool(value):
    return "true" if value else "false"


def _path(row):
    values = [
        _bool(row[key])
        for key in (
            "resolved",
            "failed",
            "returned",
            "process_exit",
            "confirmed_effects",
            "unknown_effects",
        )
    ]
    replies = ", ".join(
        json.dumps(value, ensure_ascii=False) for value in row["reply"]
    )
    events = ", ".join(
        f"({json.dumps(kind)}, {json.dumps(intent)}, {_bool(known)})"
        for kind, intent, known in row["events"]
    )
    return f"⟨{', '.join(values)}, [{replies}], [{events}]⟩"


def _proof(row, expected):
    paths = ",\n  ".join(_path(path) for path in row["paths"])
    bound = _bool(row["bindings_resolved"])
    return (
        f"example : failurePaths {bound} [\n  {paths}] = .{expected} := by rfl"
    )


def _shape(source, bindings, wrapped):
    if not wrapped:
        return source, bindings
    updated = [
        {
            **binding,
            "unit": "implementation",
            "call": "send"
            if binding["call"] == "publish"
            else binding["call"],
        }
        for binding in bindings
    ]
    body = source.replace("invoke", "implementation").replace(
        "publish()", "send()"
    )
    return (
        body
        + "\ndef invoke():\n    result = implementation()\n    return result\n",
        updated,
    )


class FailureBehaviorTests(FailurePathFixture):
    @unittest.skipUnless(_LEAN, "Lean unavailable")
    def test_projected_paths_obey_the_same_policy_for_equivalent_code(self):
        proofs = []
        for case in CASES:
            with self.subTest(case=case.name):
                for wrapped in (False, True):
                    source, bindings = _shape(
                        case.source(), case.bindings(), wrapped
                    )
                    row = self.scan(source, bindings, include_paths=True)
                    self.assertEqual(case.verdict, row["status"])
                    proofs.append(_proof(row, case.verdict))
        proofs.append(_proof(self._native_abort_paths(), "pass"))
        typed = CASES[0]
        uncertain = self.scan(
            typed.source().replace("except Exception:", "except OSError:"),
            typed.bindings(),
            include_paths=True,
        )
        self.assertEqual("unverified", uncertain["status"])
        proofs.append(_proof(uncertain, "unverified"))
        output = self._check_lean(proofs)
        cases = [
            line.split(":", 2)[1:]
            for line in output.splitlines()
            if line.startswith("QA:")
        ]
        self.assertEqual(4, len(cases))
        for fault, options in cases:
            with self.subTest(generated=fault):
                self._observe_policy_reply(fault, set(options.split(",")))

    def _native_abort_paths(self):
        return self.scan(
            _ABORT_SOURCE,
            [
                call(
                    "invoke",
                    "execute",
                    "attempt",
                    intent="SQL transaction",
                    may_raise=True,
                ),
                call("invoke", "rollback", "native_abort"),
                call("invoke", "error", "report_error"),
            ],
            include_paths=True,
        )

    def _check_lean(self, proofs):
        root = Path(__file__).resolve().parents[5]
        path = root / _POLICY
        policy = (
            path.read_text(encoding="utf-8")
            .partition("```lean\n")[2]
            .partition("```")[0]
        )
        self.assertIn("def failurePaths", policy)
        directory = Path(self.enterContext(TemporaryDirectory())).resolve()
        target = directory / "FailurePaths.lean"
        target.write_text(
            policy
            + "\nopen ProgrammaticStaticPolicy\n"
            + "\n".join(proofs)
            + "\n"
            + _GENERATE,
            encoding="utf-8",
        )
        result = subprocess.run(
            [_LEAN, str(target)],
            cwd=directory,
            capture_output=True,
            text=True,
            check=False,
            timeout=runtime_timeout("build"),
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result.stdout

    def _observe_policy_reply(self, fault, permitted):
        operations = {
            "denied": ("publish", "report_error", "report_partial"),
            "after": (
                "publish_then_inspect",
                "report_partial",
                "report_error",
            ),
            "lost": ("publish", "report_unknown", "report_error"),
            "after_lost": (
                "publish_then_lose_reply",
                "report_unknown_with_confirmed_effects",
                "report_unknown",
            ),
        }
        method, proper, incorrect = operations[fault]
        for reply in (proper, incorrect):
            folder = Path(self.enterContext(TemporaryDirectory()))
            observed = Observation(fault, folder / "effect.txt")
            outcome = self._failure_run(
                getattr(observed, method), observed, reply
            )
            self.assertEqual(reply == proper, outcome in permitted)
            self.assertEqual([outcome], observed.diagnostics)
            self.assertEqual(
                2 if fault == "after_lost" else 1, observed.attempts
            )
            self.assertEqual(fault != "denied", observed.destination.exists())
            self.assertEqual(
                fault == "after_lost",
                observed.destination.with_suffix(".second").exists(),
            )

    def _failure_run(self, operation, observed, reply):
        try:
            operation()
        except OSError:
            return observed.reply(reply)
        self.fail("Expected an injected operation failure")

    def test_native_abort_settles_the_transaction_without_publishing(self):
        folder = Path(self.enterContext(TemporaryDirectory()))
        database = folder / "state.db"
        connection = self.enterContext(closing(sqlite3.connect(database)))
        connection.execute("CREATE TABLE entries (id INTEGER)")
        connection.commit()
        observed = Observation("denied", folder / "effect.txt")

        def write_then_fail():
            connection.execute("INSERT INTO entries VALUES (1)")
            raise OSError("transaction interrupted")

        namespace = {
            "execute": write_then_fail,
            "rollback": connection.rollback,
            "error": observed.namespace()["error"],
        }
        exec(compile(_ABORT_SOURCE, "<database control>", "exec"), namespace)
        self.assertEqual("error", namespace["invoke"]())
        self.assertEqual(["error"], observed.diagnostics)
        reader = self.enterContext(closing(sqlite3.connect(database)))
        self.assertEqual(
            [], reader.execute("SELECT id FROM entries").fetchall()
        )

    def test_runtime_observes_reply_and_effects_for_equivalent_code(self):
        for case in CASES:
            with self.subTest(case=case.name):
                for wrapped in (False, True):
                    directory = Path(self.enterContext(TemporaryDirectory()))
                    observed = Observation(
                        case.fault, directory / "effect.txt"
                    )
                    namespace = observed.namespace()
                    namespace["send"] = namespace["publish"]
                    source, _ = _shape(case.source(), case.bindings(), wrapped)
                    exec(
                        compile(source, "<failure control>", "exec"), namespace
                    )
                    self.assertEqual(case.reply, namespace["invoke"]())
                    self.assertEqual(case.attempts, observed.attempts)
                    self.assertEqual(
                        case.persists, observed.destination.exists()
                    )
                    self.assertEqual(case.events, tuple(observed.events))
                    expected = (
                        "error" if case.name == "discarded" else case.reply
                    )
                    self.assertEqual([expected], observed.diagnostics)
