"""Preserve the established in-place body edit for Current Ticket Assets."""

from datetime import datetime, timezone
import re

from ..ATOM_FILE_READER.atom_file_reader__pub import summary_line
from ..ATOM_FILE_WRITER.atom_file_writer__pub import FileChange
from .edit_draft import StaleDraft


_ASSETS = {"analysis_report", "work_report", "work_log", "spec_proposal"}


def edit_ticket_asset(
    reader,
    writer,
    database,
    *,
    atom_id,
    content,
    read_mode,
    expected_updated_at=None,
):
    if not isinstance(content, str):
        raise ValueError("Asset body must be Markdown")
    reference = reader.reference(atom_id)

    def select():
        projected = (
            database.atom_path(reference) if read_mode == "database" else None
        )
        source, _ = reader.select(
            reference, projected_path=projected, owner=True
        )
        writer.effect_path(source.path)
        return source

    with writer.guard(select):
        source = select()
        header = source.header
        state = header["state"]
        template = header["context"].get("template")
        if (
            header["atom_family"] != "TKT"
            or not isinstance(template, str)
            or re.sub(r"[ -]", "_", template).lower() not in _ASSETS
            or state["status"] in {"draft", "archived"}
        ):
            raise ValueError("Edit requires a Current Ticket Asset")
        if (
            expected_updated_at is not None
            and state.get("updated_at") != expected_updated_at
        ):
            raise StaleDraft("The Asset changed after it was read")
        if summary_line(content) != summary_line(source.content):
            raise ValueError("Revise the Asset to change its Summary")
        if source.content == content:
            return _receipt(reader, source)
        state = {**state, "updated_at": datetime.now(timezone.utc).isoformat()}
        header = {**header, "state": state}
        database.template_validator("TKT", template)(header, content)
        with writer.changes(
            [
                FileChange(
                    source.path, source.path, header, content, source.digest
                )
            ]
        ):
            saved = reader.read(source.path)
            if saved.header != header or saved.content != content:
                raise ValueError(
                    "Current Asset readback disagrees with the edit"
                )
            return _receipt(reader, saved)


def _receipt(reader, carrier):
    header = carrier.header
    state = header["state"]
    atom_id = header["atom_id"]
    return {
        "atom_id": atom_id,
        "ref_id": f"{atom_id}@{state['version']}",
        **state,
        "path": carrier.path.relative_to(reader.root).as_posix(),
        "filename": carrier.path.name,
        "header": header,
        "content": carrier.content,
    }
