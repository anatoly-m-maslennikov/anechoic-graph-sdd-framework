"""Check captured native Task Draft identity before promotion."""

from . import common


def _validate_task_capture(capture, draft, atom_id):
    rows = [row for row in capture.atoms if row.get("id") == atom_id]
    if (
        capture.errors
        or len(rows) != 1
        or any(
            rows[0].get(key) != draft.get(key)
            for key in (
                "source_path",
                "id",
                "ref",
                "_exact_ref",
                "version",
                "status",
                "status_group",
                "header_json",
                "_content_bytes",
                "_source_sha256",
            )
        )
    ):
        raise common.SourceChanged(
            "Task Draft changed or its identity already has history."
        )
