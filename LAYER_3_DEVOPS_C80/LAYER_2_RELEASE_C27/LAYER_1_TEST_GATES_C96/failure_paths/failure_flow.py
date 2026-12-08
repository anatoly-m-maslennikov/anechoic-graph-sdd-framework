"""Interpret the supported Python paths and expose remaining unknown paths."""

import ast
from dataclasses import replace

from ..resource_obligations import resource_obligations__shared as graph
from . import failure_values


def _named_callee(node):
    while isinstance(node, ast.Attribute):
        node = node.value
    return isinstance(node, ast.Name)


class FailureFlow(graph.Flow):
    def unknown(self, node, state):
        return super().unknown(node, replace(state, value=failure_values.ANY))

    def expression(self, node, state):
        if isinstance(node, ast.Call) and _named_callee(node.func):
            states = [state]
            for arg in (*node.args, *(kw.value for kw in node.keywords)):
                states = graph.merge(
                    outcome
                    for item in states
                    for outcome in (
                        self.expression(arg, item)
                        if item.exit == "continue"
                        else (item,)
                    )
                )
            return graph.merge(
                outcome
                for item in states
                for outcome in (
                    self.call(node, replace(item, value=failure_values.ANY))
                    if item.exit == "continue"
                    else (item,)
                )
            )
        if isinstance(node, ast.Name):
            return (replace(state, value=state.read(node.id)),)
        if node is None or isinstance(node, ast.Constant):
            member = failure_values.literal(
                None if node is None else node.value
            )
            return (replace(state, value=frozenset({member})),)
        return self.unknown(node, state)

    def _exit(self, node, state, kind):
        return [
            replace(item, returned=item.value)
            if item.exit == "return"
            else item
            for item in super()._exit(node, state, kind)
        ]

    def _if(self, node, state):
        tested = failure_values.identity_test(node.test)
        if tested is None:
            return super()._if(node, state)
        branches = zip(
            (node.body, node.orelse),
            failure_values.split(state, tested),
            strict=True,
        )
        return graph.merge(
            result
            for body, branch in branches
            if branch is not None
            for result in self.block(body, branch)
        )

    def statement(self, node, state):
        if isinstance(node, ast.While) and isinstance(node.test, ast.Constant):
            return self._constant_loop(node, state)
        if isinstance(node, (ast.Break, ast.Continue)):
            exit_kind = "break" if isinstance(node, ast.Break) else "next"
            return (replace(state, exit=exit_kind),)
        if isinstance(node, ast.Assign):
            if len(node.targets) != 1 or not isinstance(
                node.targets[0], ast.Name
            ):
                return self.unknown(node, state)
            return [
                item.bind(node.targets[0].id, item.value)
                if item.exit == "continue"
                else item
                for item in self.expression(node.value, state)
            ]
        if isinstance(node, ast.AnnAssign):
            return self.unknown(node, state)
        return super().statement(node, state)

    def _constant_loop(self, node, state):
        if not node.test.value:
            return self.block(node.orelse, state)
        active, exits = [state], []
        # One back edge is enough to witness a simple retry.
        for _ in range(2):
            following = []
            for item in active:
                for result in self.block(node.body, item):
                    if result.exit in {"next", "continue"}:
                        following.append(replace(result, exit="continue"))
                    elif result.exit == "break":
                        exits.append(replace(result, exit="continue"))
                    else:
                        exits.append(result)
            active = graph.merge(following)
        return graph.merge(
            [
                *exits,
                *(
                    item.step(
                        f"{self.location(node)} additional loop iterations unverified",
                        uncertain=True,
                    )
                    for item in active
                ),
            ]
        )
