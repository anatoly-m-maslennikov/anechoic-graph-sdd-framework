"""Recognize local response and pure parse forms with known semantics."""

import ast

from .failure_control_flow import sole_call


_HTTP_ERRORS = {
    "fastapi.responses.JSONResponse",
    "starlette.responses.JSONResponse",
}
_PARSE_ALTERNATIVES = {"json.loads", "ast.literal_eval"}


def _nonempty_error(value):
    return (
        isinstance(value, ast.Constant)
        and isinstance(value.value, str)
        and bool(value.value.strip())
    )


def _error_payload(payload):
    if not isinstance(payload, ast.Dict):
        return False
    if any(
        not isinstance(key, ast.Constant) or not isinstance(key.value, str)
        for key in payload.keys
    ):
        return False
    fields = {
        key.value: value
        for key, value in zip(payload.keys, payload.values, strict=True)
    }
    if len(fields) != len(payload.keys) or fields.keys() - {"detail", "error"}:
        return False
    return _nonempty_error(fields.get("error")) or _nonempty_error(
        fields.get("detail")
    )


def http_refusal(statement, qualify):
    if not isinstance(statement, ast.Return):
        return False
    value = statement.value
    if (
        not isinstance(value, ast.Call)
        or qualify(value.func) not in _HTTP_ERRORS
    ):
        return False
    if len(value.args) != 1 or not _error_payload(value.args[0]):
        return False
    if [item.arg for item in value.keywords] != ["status_code"]:
        return False
    for option in value.keywords:
        if option.arg == "status_code":
            status = option.value
            return (
                isinstance(status, ast.Constant)
                and type(status.value) is int
                and 400 <= status.value <= 599
            )
    return False


def _pure_operand(call, qualify):
    if (
        call is not None
        and qualify(call.func) in _PARSE_ALTERNATIVES
        and len(call.args) == 1
        and not call.keywords
        and isinstance(call.args[0], ast.Constant)
        and isinstance(call.args[0].value, (str, bytes))
    ):
        return call.args[0].value
    return None


def pure_alternative(attempt, handler, qualify):
    """A second pure grammar can examine the same immutable literal."""
    first = _pure_operand(attempt, qualify)
    if first is None or qualify(handler.type) != "json.JSONDecodeError":
        return False
    if not isinstance(handler.body[-1], ast.Return):
        return False
    alternate = sole_call(handler.body)
    return (
        _pure_operand(alternate, qualify) == first
        and qualify(attempt.func) == "json.loads"
        and qualify(alternate.func) == "ast.literal_eval"
    )
