"""Fault controls with independently expected replies and persisted effects."""

from dataclasses import dataclass
from pathlib import Path

from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.failure_path_fixture import (
    call,
)


@dataclass(frozen=True)
class Case:
    name: str
    body: str
    verdict: str
    fault: str
    reply: str | None
    attempts: int
    persists: bool
    events: tuple[str, ...] = ()

    def source(self):
        return (
            "\n".join(
                [
                    "def invoke():",
                    *("    " + line for line in self.body.splitlines()),
                ]
            )
            + "\n"
        )

    def bindings(self):
        return [
            call(
                "invoke",
                "publish",
                "attempt",
                intent="publish A",
                commits=True,
                may_raise=self.fault == "denied",
                may_lose_reply=self.fault == "lost",
            ),
            *[binding for marker, binding in _BINDINGS if marker in self.body],
        ]


_BINDINGS = (
    ("inspect()", call("invoke", "inspect", "observe", may_raise=True)),
    ("error()", call("invoke", "error", "report_error")),
    ("partial()", call("invoke", "partial", "report_partial")),
    ("unknown()", call("invoke", "unknown", "report_unknown")),
    ("undo()", call("invoke", "undo", "custom_undo")),
)
_PUBLISH = "try:\n    publish()\nexcept Exception:\n    "
_INSPECT = "try:\n    publish()\n    inspect()\nexcept Exception:\n    "
CASES = (
    Case(
        "explicit",
        _PUBLISH + "return error()",
        "pass",
        "denied",
        "error",
        1,
        False,
    ),
    Case(
        "discarded",
        _PUBLISH + "error()",
        "violation",
        "denied",
        None,
        1,
        False,
    ),
    Case(
        "partial",
        _INSPECT + "return partial()",
        "pass",
        "after",
        "partial",
        1,
        True,
    ),
    Case(
        "hidden_commit",
        _INSPECT + "return error()",
        "violation",
        "after",
        "error",
        1,
        True,
    ),
    Case(
        "lost_reply",
        _PUBLISH + "return unknown()",
        "pass",
        "lost",
        "unknown",
        1,
        True,
    ),
    Case(
        "hidden_uncertainty",
        _PUBLISH + "return error()",
        "violation",
        "lost",
        "error",
        1,
        True,
    ),
    Case(
        "retry",
        _PUBLISH + "publish()\n    return partial()",
        "violation",
        "denied",
        "partial",
        2,
        True,
    ),
    Case(
        "rollback",
        _INSPECT + "undo()\n    return partial()",
        "violation",
        "after",
        "partial",
        1,
        False,
        ("undo",),
    ),
    Case(
        "unresolved",
        _PUBLISH + "opaque()\n    return error()",
        "unverified",
        "denied",
        "error",
        1,
        False,
        ("opaque",),
    ),
)


class Observation:
    def __init__(self, fault: str, destination: Path):
        self.fault = fault
        self.destination = destination
        self.attempts = 0
        self.events: list[str] = []
        self.diagnostics: list[str] = []

    def publish(self):
        self.attempts += 1
        if self.fault == "denied" and self.attempts == 1:
            raise OSError("denied")
        self.destination.write_text("published", encoding="utf-8")
        if self.fault == "lost":
            raise OSError("reply lost")

    def publish_then_inspect(self):
        self.publish()
        self.inspect()

    def publish_then_lose_reply(self):
        self.publish()
        self.attempts += 1
        self.destination.with_suffix(".second").write_text(
            "published", encoding="utf-8"
        )
        raise OSError("second operation reply lost")

    def inspect(self):
        raise OSError("verification failed")

    def undo(self):
        self.events.append("undo")
        self.destination.unlink()

    def opaque(self):
        self.events.append("opaque")

    def reply(self, outcome):
        self.diagnostics.append(outcome)
        return outcome

    def namespace(self):
        return {
            "publish": self.publish,
            "inspect": self.inspect,
            "undo": self.undo,
            "opaque": self.opaque,
            "error": lambda: self.reply("error"),
            "partial": lambda: self.reply("partial"),
            "unknown": lambda: self.reply("unknown"),
        }
