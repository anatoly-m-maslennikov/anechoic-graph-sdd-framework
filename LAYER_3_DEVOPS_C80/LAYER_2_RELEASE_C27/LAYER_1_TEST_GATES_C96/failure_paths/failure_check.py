"""Check error exits, repeated dispatch, and custom undo on declared paths."""

import ast
from dataclasses import replace
from functools import partial

from ..resource_obligations import resource_obligations__shared as graph
from .failure_values import callee_state, returned_outcomes
from .failure_flow import FailureFlow
from .failure_state import PathState


class Check:
    def __init__(self, entry, units):
        self.units = units
        self.model = graph.Model(entry, units)

    def run(self):
        return self._unit(self.model.entry, PathState(), ())

    def _unit(self, key, state, stack):
        unit = self.units.by_key[key].node
        location = partial(self.units.location, key)
        returned_calls = {
            item.value
            for item in ast.walk(unit)
            if isinstance(item, ast.Return)
            and isinstance(item.value, ast.Call)
        }
        flow = FailureFlow(
            partial(self._call, key, (*stack, key), returned_calls),
            lambda node, item: _unknown(item, location(node), "context exit"),
            location,
        )
        if unit.decorator_list:
            state = state.step(
                f"{location(unit)} unresolved decorator", uncertain=True
            )
        return flow.block(unit.body, state)

    def _call(self, key, stack, returned_calls, node, state):
        site = key, node.lineno, node.col_offset
        place = self.units.location(key, node)
        returned = node in returned_calls
        if operation := self.model.operations.get(site):
            return _effect(operation, state, place, returned)
        candidates = self.units.calls.get(site, ())
        target = self.model.dispatch.get(site)
        if target is not None and candidates and candidates != {target}:
            raise ValueError(
                f"{place} declared dispatch disagrees with the Realization Graph"
            )
        if target is None and len(candidates) == 1:
            target = next(iter(candidates))
        if target is None or target in stack:
            return _unknown(state, place, f"call {ast.unparse(node.func)}")
        callee = callee_state(state, self.units.by_key[target], node, place)
        return _call_exits(
            self._unit(target, callee, stack), state, place, returned
        )


def _unknown(state, place, detail):
    item = state.step(f"{place} unresolved {detail}", uncertain=True)
    return item, item.fail(f"{place} possible failure")


def _call_exits(outcomes, caller, place, returned):
    for item in outcomes:
        value = item.returned if item.exit == "return" else frozenset({"none"})
        item = replace(
            item,
            bindings=caller.bindings,
            returned=caller.returned,
            value=value,
        )
        if item.exit == "return":
            yield replace(item, exit="continue")
        elif item.exit == "reported" and not returned:
            yield item.step(
                f"{place} unresolved handling of a returned error",
                exit="continue",
                uncertain=True,
            )
        else:
            yield item


def _effect(operation, state, place, returned):
    action, intent = operation.action, operation.intent
    if action == "attempt":
        if intent in state.failed_intents:
            state = state.flag("automatic_retry", f"{place} repeats {intent}")
        state = replace(state, attempts=state.attempts | {intent})
    if action == "custom_undo":
        state = state.flag("custom_rollback", f"{place} {operation.call}")
    outcomes = (
        _report(operation, state, place, returned)
        if action.startswith("report_")
        else returned_outcomes(operation, place, state)
    )
    if operation.may_raise:
        outcomes.append(state.fail(f"{place} call may raise"))
    if operation.may_lose_reply:
        lost = state.fail(f"{place} reply may be lost")
        outcomes.append(replace(lost, unknown_effect=True))
    return outcomes


def _report(operation, state, place, returned):
    if not returned:
        return list(
            _unknown(state, place, "error report outside a direct return")
        )
    expected = "report_partial" if state.committed else "report_error"
    if state.unknown_effect:
        expected = "report_unknown"
    hides_confirmed = (
        state.committed
        and state.unknown_effect
        and not operation.reports_confirmed
    )
    if state.failure and (operation.action != expected or hides_confirmed):
        state = state.flag(
            "error_handling", f"{place} incorrect effect certainty"
        )
    return [state.step(f"{place} {operation.action}", exit="reported")]


def verdict(check):
    findings = {}
    possible = set()
    unknown = tuple(
        f"unmatched model {item}" for item in check.model.unmatched
    )
    for state in check.run():
        if state.uncertain and not unknown:
            unknown = state.trace
        if (
            not state.uncertain
            and (state.failure or state.exit in {"error", "cancel"})
        ) and state.exit != "reported":
            place = f"{state.failure or state.exit}: exits without an explicit error"
            state = state.flag("error_handling", place)
        for rule, place in sorted(state.violations):
            findings.setdefault((rule, place), state.trace)
        possible.update(state.possible)
    return findings, tuple(
        f"possible {rule}: {place}"
        for rule, place in sorted(possible - findings.keys())
    ) + unknown
