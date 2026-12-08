"""Track an outstanding resource and a witness for each abstract exit."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class State:
    pending: bool = False
    exit: str = "continue"
    uncertain: bool = False
    failure: str = ""
    trace: tuple[str, ...] = ()

    def step(self, detail, **changes):
        return replace(self, trace=(*self.trace, detail), **changes)

    def fail(self, detail, kind="error"):
        failure = self.failure or (detail if self.pending else "")
        return self.step(detail, exit=kind, failure=failure)

    def merge_key(self):
        return self.pending, self.exit, self.uncertain, self.failure


def merge(states):
    unique = {}
    for state in states:
        unique.setdefault(state.merge_key(), state)
    return list(unique.values())


def cancellation_outcomes(evaluated, before, location):
    detail = f"{location} cancellation"
    return (
        *evaluated,
        before.fail(detail, "cancel"),
        *(
            replace(item.fail(detail, "cancel"), uncertain=True)
            for item in evaluated
            if item.exit == "continue" and item.pending != before.pending
        ),
    )
