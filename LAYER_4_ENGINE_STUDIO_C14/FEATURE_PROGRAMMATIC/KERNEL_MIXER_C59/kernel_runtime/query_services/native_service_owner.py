"""Own native Workbench and lifecycle operations for one Project."""

from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import Any

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.capture.capture__shared import (
        capture_indexed_lifecycle,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.\
    ATOM_LIFECYCLE.NATIVE_LIFECYCLE.\
    NATIVE_LIFECYCLE__shared import (
    LIFECYCLE_TOOLS,
    execute_native_lifecycle,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.\
    PROJECT_SUPPORT.RUNTIME_SUPPORT.\
    RUNTIME_SUPPORT__shared import (
    bind_native_runtime,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.structure__shared import (
        read_structure,
    )  # fmt: skip

from ...atom_document import atom_document
from ...errors import WorkbenchUnavailableError
from .native_query_runtime import NativeQueryRuntime


def _new_project_spec(name, arguments):
    values = arguments.get("newAtom")
    return (
        name == "atom_lifecycle_create_draft"
        and isinstance(values, dict)
        and "lens" in values
        and values.get("template") not in ("task", "epic")
    )


def _project_spec_capture(selection, store, capture):
    prefix = f"{selection.project_prefix}-S-"
    last = store.lifecycle_last_id(prefix)
    number = int(last.removeprefix(prefix)) if last else 0
    identity = re.compile(re.escape(prefix) + r"([0-9]+)(?:[-@.]|$)")
    for issue in capture.ingestion_issues:
        filename = PurePosixPath(issue["relative_path"] or "").name
        for value in (issue["atom_ref"] or "", filename):
            if match := identity.match(value):
                number = max(number, int(match[1]))
    return capture_indexed_lifecycle(
        selection, [], {"S": str(number)}, domains=capture.status_domains
    )


class NativeQueryOwner(NativeQueryRuntime):
    def atom_document(self, ref_id: str) -> dict[str, Any]:
        with self._interface_lock:
            store = self._owner()
            if (
                self._capture is None
                or self._projection_selection != self.selection
                or self._manifest_needs_reload(self._capture)
            ):
                raise WorkbenchUnavailableError(
                    "Project capture is unavailable"
                )
            return atom_document(self._root, store, self._capture, ref_id)

    def lifecycle(
        self, name: str, arguments: dict[str, Any]
    ) -> dict[str, Any]:
        if name not in LIFECYCLE_TOOLS:
            raise ValueError("The native Atom Lifecycle Tool is unavailable")
        with self._interface_lock, bind_native_runtime(self.selection):
            store = self._owner()
            assert self._capture is not None
            previous = (
                self._capture
                if self._projection_selection == self.selection
                else None
            )
            if self._manifest_needs_reload(previous):
                return {
                    "outcome": "blocked",
                    "errors": [
                        {
                            "code": "project_manifest_reload_required",
                            "message": (
                                "Project Manifest differs from startup pin "
                                f"{self.selection.manifest_ref}. "
                                "Restart MCP to load the current Manifest."
                            ),
                        }
                    ],
                }
            if _new_project_spec(name, arguments):
                previous = _project_spec_capture(
                    self.selection, store, self._capture
                )
            outcome = execute_native_lifecycle(
                self.selection,
                name,
                arguments,
                previous if previous is not None else self._capture,
                read_structure,
                previous_capture=previous,
                ticket_labels=self._inputs.ticket_labels,
                validate_project_spec=self._inputs.validate_project_spec,
            )
            self._refresh_lifecycle_outcome(store, outcome)
            return outcome

    def _refresh_lifecycle_outcome(self, store, outcome):
        if outcome.get("effects"):
            try:
                self._refresh_after_write(store, outcome["effects"])
            except Exception:
                outcome["outcome"] = "failed"
                outcome.setdefault("errors", []).append(
                    {
                        "code": "projection_refresh_failed",
                        "message": (
                            "Workbench could not refresh after the Atom "
                            "Lifecycle effect. Restart required."
                        ),
                    }
                )
