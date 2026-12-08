"""Interpret one resource obligation over reachable Code Units."""

import ast
from dataclasses import replace
from functools import partial

from .obligation_flow import Flow
from .obligation_sites import Model
from .obligation_state import State


class Check:
    def __init__(self, obligation, units):
        self.model = Model(obligation, units)
        self.units = units

    def run(self):
        return self._unit(self.model.entry, State(), ())

    def _unit(self, key, state, stack):
        flow = Flow(
            partial(self._call, key, (*stack, key)),
            partial(self._context, key),
            partial(self.units.location, key),
        )
        return flow.block(self.units.by_key[key].node.body, state)

    def _call(self, key, stack, node, state):
        site = key, node.lineno, node.col_offset
        place = self.units.location(key, node)
        operation = self.model.operations.get(site)
        if operation is not None:
            return self._effect(place, operation, state)
        candidates = self.units.calls.get(site, ())
        target = self.model.dispatch.get(site)
        if target is not None and candidates and candidates != {target}:
            raise ValueError(
                f"{place} declared dispatch disagrees with the Realization Graph"
            )
        if target is None and len(candidates) == 1:
            target = next(iter(candidates))
        if target is None or target in stack:
            return _unknown(
                state, f"{place} unresolved call {ast.unparse(node.func)}"
            )
        return [
            replace(item, exit="continue") if item.exit == "return" else item
            for item in self._unit(target, state, stack)
        ]

    def _effect(self, place, operation, state):
        action = operation.action
        if action == "acquire":
            success = state.step(
                f"{place} {operation.call} acquired resource",
                pending=True,
                uncertain=state.uncertain or state.pending,
            )
        elif action in {"release", "transfer"}:
            event = (
                f"transfer to {operation.owner}"
                if action == "transfer"
                else action
            )
            success = state.step(f"{place} {event}", pending=False, failure="")
        else:
            success = state
        if operation.may_raise:
            return success, state.fail(f"{place} {operation.call} may raise")
        return (success,)

    def _context(self, key, node, state):
        context = self.model.contexts.get((key, ast.unparse(node)))
        place = self.units.location(key, node)
        if context is None:
            unknown = state.step(
                f"{place} unresolved context exit", uncertain=True
            )
            if unknown.exit in {"error", "cancel"}:
                return unknown, replace(unknown, exit="continue")
            return (unknown,)
        success = (
            replace(state, pending=False, failure="")
            if context.releases
            else state
        )
        if context.may_raise:
            return success, state.fail(f"{place} context exit may raise")
        return (success,)


def _unknown(state, reason):
    result = replace(state, uncertain=True)
    return result.step(reason), result.fail(reason)
