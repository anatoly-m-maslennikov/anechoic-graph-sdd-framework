"""Follow modeled effects through Python exits and cleanup blocks."""

import ast
from dataclasses import replace

from .obligation_state import cancellation_outcomes, merge


def _sequence(nodes, states, visit):
    for node in nodes:
        states = merge(
            outcome
            for state in states
            for outcome in (
                visit(node, state) if state.exit == "continue" else (state,)
            )
        )
    return states


class Flow:
    def __init__(self, call, context, location):
        self.call = call
        self.context = context
        self.location = location

    def block(self, statements, state):
        return _sequence(statements, [state], self.statement)

    def unknown(self, node, state):
        place = self.location(node)
        detail = f"{place} unresolved {type(node).__name__}"
        uncertain = replace(state, uncertain=True)
        return uncertain.step(detail), uncertain.fail(detail)

    def expression(self, node, state):
        if isinstance(node, ast.Call):
            children = (
                node.func,
                *node.args,
                *(kw.value for kw in node.keywords),
            )
            return _sequence(
                [node],
                _sequence(children, [state], self.expression),
                self.call,
            )
        if isinstance(node, ast.Await):
            return cancellation_outcomes(
                self.expression(node.value, state), state, self.location(node)
            )
        if isinstance(
            node,
            (
                ast.ListComp,
                ast.SetComp,
                ast.DictComp,
                ast.GeneratorExp,
                ast.IfExp,
                ast.BoolOp,
            ),
        ):
            return self.unknown(node, state)
        if node is None or isinstance(
            node, (ast.Name, ast.Constant, ast.Lambda)
        ):
            return (state,)
        children = [
            item
            for item in ast.iter_child_nodes(node)
            if isinstance(item, ast.expr)
        ]
        return _sequence(children, [state], self.expression)

    def _exit(self, node, state, kind):
        values = (
            (node.value,)
            if isinstance(node, ast.Return)
            else (node.exc, node.cause)
        )
        detail = f"{self.location(node)} {kind}"
        return [
            (
                item.fail(detail)
                if kind == "error"
                else item.step(detail, exit=kind)
            )
            if item.exit == "continue"
            else item
            for item in _sequence(values, [state], self.expression)
        ]

    def _if(self, node, state):
        if isinstance(node.test, ast.Constant):
            return self.block(
                node.body if node.test.value else node.orelse, state
            )
        outcomes = []
        for evaluated in self.expression(node.test, state):
            if evaluated.exit == "continue":
                outcomes.extend(self.block(node.body, evaluated))
                outcomes.extend(self.block(node.orelse, evaluated))
            else:
                outcomes.append(evaluated)
        return merge(outcomes)

    def _catch(self, handlers, state):
        outcomes = []
        for handler in handlers:
            name = (
                handler.type.id if isinstance(handler.type, ast.Name) else ""
            )
            if (
                handler.type is None
                or name == "BaseException"
                or (name == "Exception" and state.exit == "error")
            ):
                return outcomes + self.block(
                    handler.body, replace(state, exit="continue")
                )
            if name != "Exception":
                state = replace(state, uncertain=True)
                outcomes.extend(
                    self.block(handler.body, replace(state, exit="continue"))
                )
        return outcomes + [state]

    def _try(self, node, state):
        outcomes = []
        for inner in self.block(node.body, state):
            if inner.exit == "continue":
                outcomes.extend(self.block(node.orelse, inner))
            elif inner.exit in {"error", "cancel"}:
                outcomes.extend(self._catch(node.handlers, inner))
            else:
                outcomes.append(inner)
        return merge(
            replace(final, exit=outcome.exit)
            if final.exit == "continue"
            else final
            for outcome in outcomes
            for final in self.block(
                node.finalbody, replace(outcome, exit="continue")
            )
        )

    def _with(self, items, body, state):
        if not items:
            return self.block(body, state)
        head, *tail = items
        outcomes = []
        for inner in self.expression(head.context_expr, state):
            if inner.exit == "continue":
                for outcome in self._with(tail, body, inner):
                    outcomes.extend(self.context(head.context_expr, outcome))
            else:
                outcomes.append(inner)
        return merge(outcomes)

    def statement(self, node, state):
        match node:
            case ast.Return():
                return self._exit(node, state, "return")
            case ast.Raise():
                return self._exit(node, state, "error")
            case ast.Try():
                return self._try(node, state)
            case ast.If():
                return self._if(node, state)
            case ast.With():
                return self._with(node.items, node.body, state)
            case (
                ast.Expr(value=value)
                | ast.Assign(value=value)
                | ast.AnnAssign(value=value)
            ):
                return self.expression(value, state)
            case ast.Pass() | ast.FunctionDef() | ast.AsyncFunctionDef():
                return (state,)
            case _:
                return self.unknown(node, state)
