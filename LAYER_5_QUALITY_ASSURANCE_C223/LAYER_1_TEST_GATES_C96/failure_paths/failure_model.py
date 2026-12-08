"""Declared outcomes at the effectful calls in a checked entry point."""

from typing import ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..resource_obligations import resource_obligations__shared as graph


class Call(graph.CallSite):
    """Model a reviewed call site. An intent includes a stable resource target."""

    action: Literal[
        "observe",
        "attempt",
        "custom_undo",
        "native_abort",
        "report_error",
        "report_partial",
        "report_unknown",
    ]
    intent: str | None = None
    may_raise: bool = False
    may_lose_reply: bool = False
    commits: bool = False
    reports_confirmed: bool = False
    failure_result: Literal["none", "false"] | None = None
    absence_result: Literal["none", "false"] | None = None

    @model_validator(mode="after")
    def check_intent(self):
        if (self.action == "attempt") != bool(self.intent):
            raise ValueError(
                "only attempts require a stable operation and target"
            )
        if self.may_lose_reply and self.action != "attempt":
            raise ValueError("only a dispatched attempt can lose its reply")
        if self.commits and self.action != "attempt":
            raise ValueError("only an attempted effect can commit")
        if self.reports_confirmed and self.action != "report_unknown":
            raise ValueError(
                "only unknown reports annotate prior confirmed effects"
            )
        if (
            self.failure_result or self.absence_result
        ) and self.action not in {
            "observe",
            "attempt",
        }:
            raise ValueError(
                "returned outcomes apply to observations and attempts"
            )
        return self


class Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    name: str = Field(min_length=1)
    sources: list[str] = Field(min_length=1)
    entry: str = Field(min_length=1)
    delivery: Literal["reply", "process_exit"] = "reply"
    operations: list[Call] = Field(min_length=1)
    dispatch: list[graph.Dispatch] = Field(default_factory=list)
    contexts: ClassVar[tuple] = ()
