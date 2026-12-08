"""Own native Workbench and lifecycle operations for one Project."""

from __future__ import annotations

import re
from contextlib import contextmanager
from pathlib import PurePosixPath
from typing import Any

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.capture.lifecycle_capture_wire__pub import (
    lifecycle_capture_records,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    LIFECYCLE_TOOLS,
)

from ...atom_document import atom_document
from ...errors import WorkbenchUnavailableError
from .native_query_runtime import NativeQueryRuntime


def _new_project_spec(name, arguments):
    values = arguments.get("newAtom")
    return (
        name == "atom_lifecycle_create_draft"
        and isinstance(values, dict)
        and "viewpoint" in values
        and values.get("template") not in ("task", "epic")
    )


def _project_spec_number(selection, store, capture):
    prefix = f"{selection.project_prefix}-S-"
    last = store.lifecycle_last_id(prefix)
    number = int(last.removeprefix(prefix)) if last else 0
    identity = re.compile(re.escape(prefix) + r"([0-9]+)(?:[-@.]|$)")
    for issue in capture.ingestion_issues:
        filename = PurePosixPath(issue["relative_path"] or "").name
        for value in (issue["atom_ref"] or "", filename):
            if match := identity.match(value):
                number = max(number, int(match[1]))
    return str(number)


def _worker_request(selection, inputs, name, arguments, number, reuse_capture):
    return {
        "binding": {
            "root": str(selection.root),
            "control_root": selection.control_relative.as_posix(),
            "manifest_path": selection.manifest_path.relative_to(
                selection.root
            ).as_posix(),
            "manifest_sha256": selection.manifest_sha256,
            "project_prefix": selection.project_prefix,
        },
        "name": name,
        "arguments": arguments,
        "retained_capture": {
            "structure": None,
            "manifest_ref": selection.manifest_ref,
            "parameters": selection.parameters,
            "model": None,
            "model_generation": inputs.model_generation,
            "ticket_labels": inputs.ticket_labels,
            "spec_number": number,
            "reuse_capture": reuse_capture,
        },
    }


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

    @property
    def lifecycle_snapshot(self):
        return self.selection.structure_snapshot

    @contextmanager
    def lifecycle_request(self, name, arguments):
        yield self.prepare_lifecycle(name, arguments)

    def prepare_lifecycle(self, name: str, arguments: dict[str, Any]):
        if name not in LIFECYCLE_TOOLS:
            raise ValueError("The native Atom Lifecycle Tool is unavailable")
        with self._interface_lock:
            store = self._owner()
            assert self._capture is not None
            if self._archive_pending:
                return {
                    "outcome": "blocked",
                    "errors": [
                        {
                            "code": "archive_incomplete",
                            "message": "Archived Atom history is incomplete",
                        }
                    ],
                }, None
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
                }, None
            number = (
                _project_spec_number(self.selection, store, self._capture)
                if _new_project_spec(name, arguments)
                else None
            )
            request = _worker_request(
                self.selection,
                self._inputs,
                name,
                arguments,
                number,
                previous is not None,
            )
            records = (
                lifecycle_capture_records(self._capture)
                if number is None
                else None
            )
            return request, records

    def complete_lifecycle(self, outcome, *, forwarded=False):
        with self._interface_lock:
            store = self._owner()
            if forwarded:
                envelope = outcome
                valid = (
                    isinstance(envelope, dict)
                    and set(envelope) == {"outcome", "publication"}
                    and envelope["publication"]
                    in ("published", "failed", "not_required")
                )
                outcome = envelope["outcome"] if valid else None
                valid = valid and (
                    (
                        outcome is None
                        and envelope["publication"] == "not_required"
                    )
                    or (
                        isinstance(outcome, dict)
                        and isinstance(outcome.get("outcome"), str)
                        and isinstance(outcome.get("effects"), list)
                        and isinstance(outcome.get("errors"), list)
                        and (
                            envelope["publication"] in ("published", "failed")
                            if outcome["effects"]
                            else envelope["publication"] == "not_required"
                        )
                    )
                )
                if not valid:
                    self._capture = None
                    with store._lock:
                        store._available = False
                    raise ValueError("Invalid lifecycle publication envelope")
            if outcome is None:
                self._capture = None
                with store._lock:
                    store._available = False
                return {
                    "outcome": "failed",
                    "errors": [
                        {
                            "code": "effect_uncertain",
                            "message": (
                                "Atom Lifecycle could not confirm the write outcome. "
                                "Restart required."
                            ),
                        }
                    ],
                }
            if forwarded:
                if envelope["publication"] == "failed":
                    self._capture = None
                    with store._lock:
                        store._available = False
                    self._projection_refresh_failed(outcome)
            else:
                self._refresh_lifecycle_outcome(store, outcome)
            return outcome

    def _refresh_lifecycle_outcome(self, store, outcome):
        if outcome.get("effects"):
            try:
                self._refresh_after_write(store, outcome["effects"])
            except Exception:
                self._projection_refresh_failed(outcome)

    @staticmethod
    def _projection_refresh_failed(outcome):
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
