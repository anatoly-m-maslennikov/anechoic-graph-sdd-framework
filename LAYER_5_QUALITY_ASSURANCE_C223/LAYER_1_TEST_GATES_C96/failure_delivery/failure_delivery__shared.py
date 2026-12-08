"""Check that a failure outcome reaches its declared boundary."""

from . import fallback_consumers as fallback_consumers
from . import exception_notes as exception_notes
from . import process_exit as process_exit


_REPORT_UNKNOWN = "report_unknown"
_REPORT_UNKNOWN_WITH_EFFECTS = "report_unknown_with_confirmed_effects"


def reply_value(action, reports_confirmed):
    if action == _REPORT_UNKNOWN and reports_confirmed:
        action = _REPORT_UNKNOWN_WITH_EFFECTS
    return frozenset({action})


def is_reply(values):
    return bool(values) and all(
        value.startswith("report_") for value in values
    )


def observations(row):
    for site in row.get("consumers", ()):
        yield f"{site['path']}:{site['line']}: {site['observation']}"
    if "delivery" in row:
        yield row["delivery"]


def terminal_problem(state, delivery):
    if state.exit != "return":
        return "violation", "exits without an explicit error"
    if delivery == "process_exit":
        if state.returned != {"nonzero_exit"}:
            return "violation", "failure has no proven nonzero process exit"
        if state.committed or state.unknown_effect:
            return (
                "unverified",
                "exit status leaves effect certainty unverified",
            )
        return None
    if not is_reply(state.returned):
        return "violation", "exits without an explicit error"
    expected = {"report_partial"} if state.committed else {"report_error"}
    if state.unknown_effect:
        expected = {_REPORT_UNKNOWN_WITH_EFFECTS}
        if not state.committed:
            expected.add(_REPORT_UNKNOWN)
    if not state.returned <= expected:
        return "violation", "incorrect effect certainty"
    return None
