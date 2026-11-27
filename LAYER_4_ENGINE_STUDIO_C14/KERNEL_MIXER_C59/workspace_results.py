"""Maintain Workspace result references."""

from typing import Any
from .workspace_models import WorkspaceDocument, WorkspaceView


class WorkspaceResults:
    @staticmethod
    def _clear(view: WorkspaceView) -> str | None:
        query_id = (
            view.result.get("query_id") if view.result is not None else None
        )
        view.result = None
        view.model_fields_set.discard("result")
        return query_id if isinstance(query_id, str) else None

    def clear_result(
        self, workspace_id: object, view_id: object
    ) -> tuple[dict[str, Any], str | None]:
        document = self._read(workspace_id)
        view = self._view(document, view_id)
        prior = self._clear(view)
        self._write(document)
        return self.get_view(workspace_id, view_id), prior

    def set_result(
        self, workspace_id: object, view_id: object, result: dict[str, Any]
    ) -> dict[str, Any]:
        document = self._read(workspace_id)
        self._view(document, view_id).result = result
        self._write(document)
        return self.get_view(workspace_id, view_id)

    def replace_result_ids(
        self, replacements: dict[str, dict[str, Any]]
    ) -> None:
        """Publish replacements for each Workspace in one document write."""
        if self._transient_results:
            for result in self._results.values():
                if result.get("query_id") in replacements:
                    result.update(replacements[result["query_id"]])
            return
        if not self._directory.is_dir() or not replacements:
            return
        for path in self._directory.glob("*.json"):
            document = WorkspaceDocument.model_validate_json(path.read_bytes())
            changed = False
            for view in document.views:
                result = view.result
                if (
                    result is not None
                    and result.get("query_id") in replacements
                ):
                    result.update(replacements[result["query_id"]])
                    changed = True
            if changed:
                self._write(document)

    def clear_transient_results(self) -> None:
        if self._transient_results:
            self._results.clear()
            return
        if not self._directory.is_dir():
            return
        for path in self._directory.glob("*.json"):
            try:
                document = WorkspaceDocument.model_validate_json(
                    path.read_bytes()
                )
                for view in document.views:
                    self._clear(view)
                self._write(document)
            except OSError, TypeError, ValueError:
                continue
