"""Find replay and error suppression at known Python library calls."""

import ast

from ..source_inventory import source_inventory__shared as sources


python = sources.encapsulation_bindings
_HTTP_TRANSPORTS = {
    f"{module}.{name}"
    for module in ("httpx", "httpx2")
    for name in ("HTTPTransport", "AsyncHTTPTransport")
}
_HTTP_CLIENTS = {
    f"{module}.{name}"
    for module in ("httpx", "httpx2")
    for name in ("Client", "AsyncClient")
}
_RETRY_DEFAULTS = {
    "urllib3.request",
    "urllib3.PoolManager",
    "urllib3.ProxyManager",
    "urllib3.HTTPConnectionPool",
    "urllib3.HTTPSConnectionPool",
}
_RETRY_WRAPPERS = {
    "tenacity.retry",
    "tenacity.Retrying",
    "tenacity.AsyncRetrying",
    "backoff.on_exception",
    "backoff.on_predicate",
}
_TASKS = {"asyncio.create_task", "asyncio.ensure_future"}


def import_bindings(nodes):
    for node in nodes:
        if isinstance(node, ast.Import):
            for item in node.names:
                head = item.name.split(".")[0]
                yield (
                    node,
                    item.asname or head,
                    item.name if item.asname else head,
                )
        elif (
            isinstance(node, ast.ImportFrom) and not node.level and node.module
        ):
            for item in node.names:
                if item.name != "*":
                    yield (
                        node,
                        item.asname or item.name,
                        f"{node.module}.{item.name}",
                    )


def qualified(node, aliases, imports):
    node = python.origin(node, aliases)
    if isinstance(node, ast.Attribute):
        base = qualified(node.value, aliases, imports)
        return f"{base}.{node.attr}" if base else ""
    if isinstance(node, ast.Name):
        return imports.get(node.id, "")
    return ""


def _setting(call, name, default):
    for keyword in call.keywords:
        if keyword.arg == name:
            return (
                keyword.value.value
                if isinstance(keyword.value, ast.Constant)
                else None
            )
    return None if any(item.arg is None for item in call.keywords) else default


def _replay(call, name):
    if name in _HTTP_TRANSPORTS | _RETRY_DEFAULTS:
        default = 0 if name in _HTTP_TRANSPORTS else None
        value = _setting(call, "retries", default)
        if value is not False and value != 0:
            return (
                "library_retry",
                f"{name} can retry or has an unresolved retry setting",
            )
    if (
        name in _HTTP_CLIENTS
        and _setting(call, "follow_redirects", False) is not False
    ):
        return (
            "library_redirect",
            f"{name} can follow redirects or has an unresolved setting",
        )
    if name in _RETRY_WRAPPERS:
        return "library_retry", f"{name} wraps or schedules repeated calls"
    if name == "requests.adapters.HTTPAdapter":
        value = call.args[2] if len(call.args) > 2 else None
        retries = (
            value.value
            if isinstance(value, ast.Constant)
            else None
            if value is not None
            else _setting(call, "max_retries", 0)
        )
        if retries is not False and retries != 0:
            return (
                "library_retry",
                f"{name} can retry or has an unresolved retry setting",
            )
    return None


def classify(call, name, *, discarded, awaited=False):
    if issue := _replay(call, name):
        return issue
    if not discarded:
        return None
    if (
        name == "asyncio.gather"
        and _setting(call, "return_exceptions", False) is not False
    ):
        return (
            "discarded_task_errors",
            "task results may contain discarded exceptions",
        )
    if name in _TASKS and not awaited:
        return "unobserved_task", "the returned task is discarded"
    if name == "subprocess.run" and _setting(call, "check", False) is not True:
        return (
            "discarded_exit_status",
            "process result is discarded without a proven check",
        )
    if name == "os.system":
        return "discarded_exit_status", "process exit status is discarded"
    return None
