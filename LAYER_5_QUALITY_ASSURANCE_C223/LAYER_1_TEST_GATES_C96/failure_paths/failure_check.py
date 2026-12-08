"""Check error exits, repeated dispatch, and custom undo on declared paths."""

import ast
from dataclasses import replace
from functools import partial

from ..failure_delivery import failure_delivery__shared as delivery
from ..resource_obligations import resource_obligations__shared as graph
from .failure_values import callee_state, returned_outcomes
from .failure_flow import FailureFlow
from .failure_state import PathState


class Check:
    def __init__(self, entry, units, *, process_wired):
        self.units = units
        self.model = graph.Model(entry, units)
        self.delivery = entry.delivery
        self.process_wired = process_wired

    def run(self, *, include_paths=False):
        state = PathState(events=() if include_paths else None)
        if self.delivery == "process_exit" and not self.process_wired:
            state = state.step("unresolved SystemExit handoff", uncertain=True)
        return self._unit(self.model.entry, state, ())

    def _unit(self, key, state, stack):
        unit = self.units.by_key[key].node
        location = partial(self.units.location, key)
        flow = FailureFlow(
            partial(self._call, key, (*stack, key)),
            lambda node, item: _unknown(item, location(node), "context exit"),
            location,
        )
        if unit.decorator_list:
            state = state.step(
                f"{location(unit)} unresolved decorator", uncertain=True
            )
        return flow.block(unit.body, state)

    def _call(self, key, stack, node, state):
        site = key, node.lineno, node.col_offset
        place = self.units.location(key, node)
        if operation := self.model.operations.get(site):
            return _effect(operation, state, place)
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
        return _call_exits(self._unit(target, callee, stack), state, place)


def _unknown(state, place, detail):
    item = state.step(f"{place} unresolved {detail}", uncertain=True)
    return item, item.fail(f"{place} possible failure")


def _call_exits(outcomes, caller, place):
    for item in outcomes:
        value = item.returned if item.exit == "return" else frozenset({"none"})
        item = replace(
            item,
            bindings=caller.bindings,
            returned=caller.returned,
            value=value,
        )
        if item.exit == "return":
            item = replace(item, exit="continue")
            if delivery.is_reply(value) and not item.failure:
                item = item.fail(
                    f"{place} helper returns an error reply", kind="continue"
                )
        yield item


def _effect(operation, state, place):
    action, intent = operation.action, operation.intent
    if action in {"attempt", "custom_undo", "native_abort"}:
        state = state.record(action, intent or "")
    if action == "attempt":
        if intent in state.failed_intents:
            state = state.flag("automatic_retry", f"{place} repeats {intent}")
        state = replace(state, attempts=state.attempts | {intent})
    if action == "custom_undo":
        state = state.flag("custom_rollback", f"{place} {operation.call}")
    outcomes = (
        [
            replace(
                state,
                value=delivery.reply_value(
                    action, operation.reports_confirmed
                ),
            )
        ]
        if action.startswith("report_")
        else returned_outcomes(operation, place, state)
    )
    if operation.may_raise:
        outcomes.append(state.fail(f"{place} call may raise"))
    if operation.may_lose_reply:
        lost = state.fail(f"{place} reply may be lost")
        outcomes.append(replace(lost, unknown_effect=True))
    return outcomes


def verdict(check, outcomes):
    findings = {}
    possible = set()
    unknown = tuple(
        f"unmatched model {item}" for item in check.model.unmatched
    )
    for state in outcomes:
        if state.uncertain and not unknown:
            unknown = state.trace
        if not state.uncertain and (
            state.failure or state.exit in {"error", "cancel"}
        ):
            problem = delivery.terminal_problem(state, check.delivery)
            if problem:
                status, detail = problem
                if status == "unverified":
                    unknown = (*state.trace, detail)
                else:
                    state = state.flag(
                        "error_handling",
                        f"{state.failure or state.exit}: {detail}",
                    )
        for rule, place in sorted(state.violations):
            findings.setdefault((rule, place), state.trace)
        possible.update(state.possible)
    return findings, tuple(
        f"possible {rule}: {place}"
        for rule, place in sorted(possible - findings.keys())
    ) + unknown
