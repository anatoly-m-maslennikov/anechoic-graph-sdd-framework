"""Track failure evidence without losing it at handler or helper exits."""

from dataclasses import dataclass, replace

from .failure_values import ANY


@dataclass(frozen=True)
class PathState:
    exit: str = "continue"
    uncertain: bool = False
    failure: str = ""
    attempts: frozenset[str] = frozenset()
    failed_intents: frozenset[str] = frozenset()
    committed: bool = False
    unknown_effect: bool = False
    value: frozenset[str] = ANY
    returned: frozenset[str] = ANY
    bindings: tuple[tuple[str, frozenset[str]], ...] = ()
    violations: frozenset[tuple[str, str]] = frozenset()
    possible: frozenset[tuple[str, str]] = frozenset()
    trace: tuple[str, ...] = ()
    events: tuple[tuple[str, str, bool], ...] | None = None

    def merge_key(self):
        return (
            self.exit,
            self.uncertain,
            self.failure,
            self.attempts,
            self.failed_intents,
            self.committed,
            self.unknown_effect,
            self.value,
            self.returned,
            self.bindings,
            self.violations,
            self.possible,
            self.events,
        )

    def step(self, detail, **changes):
        return replace(self, trace=(*self.trace, detail), **changes)

    def read(self, name):
        return dict(self.bindings).get(name, ANY)

    def bind(self, name, values):
        bindings = dict(self.bindings)
        bindings[name] = values
        return replace(self, bindings=tuple(sorted(bindings.items())))

    def record(self, event, intent=""):
        if self.events is None:
            return self
        return replace(
            self, events=(*self.events, (event, intent, not self.uncertain))
        )

    def fail(self, detail, kind="error"):
        return self.record("failure").step(
            detail,
            exit=kind,
            failure=self.failure or detail,
            failed_intents=self.failed_intents | self.attempts,
        )

    def flag(self, rule, place):
        if self.uncertain:
            return replace(self, possible=self.possible | {(rule, place)})
        return replace(self, violations=self.violations | {(rule, place)})
