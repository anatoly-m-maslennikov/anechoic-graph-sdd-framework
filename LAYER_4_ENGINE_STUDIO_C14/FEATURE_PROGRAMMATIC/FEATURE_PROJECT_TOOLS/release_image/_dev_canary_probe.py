"""Verify MCP replies and readbacks from pending publications."""

import asyncio
from time import monotonic

from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


class _Probe:
    def __init__(self, session, project, tools, report):
        self.session = session
        self.project = project
        self.tools = tools
        self.report = report
        self.remaining = set(tools)
        self.failed = False
        self.publication_pending = False
        self.seen = set()

    def record(self, tool, start, error, case=None):
        entry = {
            "tool": tool,
            "elapsed_seconds": round(monotonic() - start, 3),
            "status": "failed" if error else "passed",
        }
        if case:
            entry["case"] = case
        if error:
            entry["error"] = error
            self.failed = True
        self.report.append(entry)
        print(f"Dev E2E Canary {entry}", flush=True)

    async def __call__(
        self,
        tool,
        /,
        *,
        expected=None,
        refused_field=None,
        case=None,
        **arguments,
    ):
        if tool not in self.tools:
            return {}
        self.remaining.discard(tool)
        self.seen.add(tool)
        start = monotonic()
        print(f"Dev E2E Canary calling {tool}", flush=True)
        data, error = await self._reply(
            tool, arguments, expected, refused_field
        )
        if self.publication_pending and _projection_pending(
            tool, data, error, expected
        ):
            try:
                async with asyncio.timeout(runtime_timeout("lifecycle_wait")):
                    while _projection_pending(tool, data, error, expected):
                        await asyncio.sleep(0.1)
                        data, error = await self._reply(
                            tool, arguments, expected, refused_field
                        )
            except TimeoutError:
                error = (
                    f"Publication did not reach the expected readback: {error}"
                )
        if not error and data.get("publication", {}).get("state") == "pending":
            self.publication_pending = True
        self.record(tool, start, error, case)
        return {} if error else data

    async def _reply(self, tool, arguments, expected, refused_field):
        result = await self.session.call_tool(
            tool, {"project_root": str(self.project), **arguments}
        )
        data = result.structured_content
        return data, _reply_error(tool, result, data, expected, refused_field)


def _projection_pending(tool, data, error, expected):
    if not error or not expected or not isinstance(data, dict):
        return False
    if error.startswith("unexpected readback"):
        return tool in {"iwe_console_atom_document", "query_run"}
    return tool == "iwe_console_atom_document" and any(
        isinstance(item, str)
        and item.startswith(
            (
                "atom_not_found: Atom revision is unavailable or ambiguous",
                "workbench_unavailable: Atom document is unavailable or changed",
            )
        )
        for item in data.get("diagnostics", ())
    )


def _reply_error(tool, result, data, expected, refused_field):
    if not isinstance(data, dict) or not data:
        return "missing structured MCP reply"
    errors = data.get("errors") or []
    if refused_field:
        if (
            result.is_error
            and data.get("diagnostics") == ["tool_input_invalid"]
            and not data.get("effects")
            and not data.get("publication")
            and not data.get("artifact")
        ):
            return None
        if (
            data.get("status") == "failed"
            and data.get("effects") == []
            and any(
                error["code"] == "invalid_input"
                and error.get("field") == refused_field
                for error in errors
            )
        ):
            return None
        return f"expected refusal for {refused_field}"
    failure = {"failed", "blocked", "needs_input"}
    if (
        result.is_error
        or data.get("status") in failure
        or data.get("outcome") in failure
        or data.get("valid") is False
        or (
            tool.startswith("atom_lifecycle_")
            and data.get("status") != "completed"
        )
    ):
        return str(errors or data.get("diagnostics") or "tool action failed")
    if expected:
        mismatched = [
            key for key, value in expected.items() if data.get(key) != value
        ]
        if mismatched:
            return f"unexpected readback for {', '.join(mismatched)}"
    return None
