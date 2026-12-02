"""Create a fresh Draft, a same-ID revision, or an independent copy."""

from datetime import datetime, timezone
import re
from pathlib import Path

from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.database_reader__pub import (
    open_project_database,
)

from ..ATOM_FILE_READER.atom_file_reader__pub import (
    AtomFileReader,
    FAMILY_MARKERS,
    enclosing_carrier,
    summary_heading_end,
)
from ..ATOM_FILE_WRITER.atom_file_writer__pub import AtomFileWriter
from ..ATOM_FILE_WRITER.project_mount_grant import require_project_grant
from .edit_draft import StaleDraft as StaleDraft
from .edit_draft import (
    companion_moves,
    edit_draft,
    prepare_edit,
    remove_authored_relations,
)
from .edit_asset import edit_ticket_asset


def run_create_update(
    binding, database_connection, args, *, write_grant=None, edit_asset=False
):
    """Open the Project Adapters and return the verified effect and catalog ID."""
    require_project_grant(
        write_grant, binding, database_connection["instance"], "create_update"
    )
    database, catalog = open_project_database(binding, **database_connection)
    root = Path(binding["root"])
    control = Path(binding["control_root"])
    reader = AtomFileReader(
        root, binding["project_prefix"], control_root=control
    )
    writer = AtomFileWriter(
        root,
        control,
        tier_one=catalog.tier_one_directory(),
        write_grant=write_grant,
    )
    action = edit_ticket_asset if edit_asset else create_update_atom
    receipt = action(reader, writer, database, **args)
    return receipt, catalog.generation


def create_update_atom(
    reader,
    writer,
    database,
    *,
    atom_id=None,
    copy=False,
    edit=False,
    expected_updated_at=None,
    remove_relations=(),
    header=None,
    summary=None,
    content=None,
    read_mode="filesystem",
):
    """Write one Draft and return its verified native carrier receipt.

    The caller binds the Project database reads. Header supplies authored
    fields, with identity and state set by the Tool.
    """
    changes = {} if header is None else header
    _validate_input(
        reader, writer, read_mode, atom_id, changes, summary, content
    )
    reference = reader.reference(atom_id) if atom_id else None
    _validate_selection(reference, copy, edit, expected_updated_at)
    if edit and not reference.draft:
        if changes or summary is not None or remove_relations:
            raise ValueError("A Current Ticket Asset edit accepts Content only")
        return edit_ticket_asset(
            reader, writer, database, atom_id=atom_id, content=content,
            read_mode=read_mode, expected_updated_at=expected_updated_at,
        )

    def prepare(*, validate):
        source, next_version = _source(
            reader, database, reference, copy, edit, read_mode
        )
        fields = _draft_fields(changes, source)
        remove_authored_relations(fields, remove_relations)
        if reference and not copy:
            if not edit:
                _add_predecessor(fields, source)
            draft_id = reference.atom_id
        else:
            draft_id = reader.next_id(FAMILY_MARKERS[fields["atom_family"]])
        fields = _identify(fields, draft_id, next_version)
        title, body = _draft_body(source, summary, content)
        if edit:
            prepare_edit(fields, body, source, expected_updated_at)
        context = fields.get("context", {})
        if validate:
            database.template_validator(
                fields["atom_family"], context.get("template")
            )(fields, body)
        owner_dir, owner_context = _owner(
            reader,
            database,
            fields.get("container"),
            source=source,
        )
        destination = writer.destination(
            fields, title, owner_dir, owner_context
        )
        ref_id = f"{draft_id}@{next_version}-draft"
        if not destination.name.startswith(ref_id + "-"):
            raise ValueError("Derived filename disagrees with Draft reference")
        _check_draft_paths(reader, writer, source, destination, edit)
        return source, fields, body, destination, ref_id

    with writer.guard(lambda: prepare(validate=False)):
        source, fields, body, destination, ref_id = prepare(validate=True)
        if edit:
            return edit_draft(
                reader,
                writer,
                source,
                destination,
                fields,
                body,
                lambda: _verify(
                    reader, destination, destination, fields, body, ref_id
                ),
            )
        saved = writer.create(destination, fields, body)
        return _verify(reader, saved, destination, fields, body, ref_id)


def _check_draft_paths(reader, writer, source, destination, edit):
    writer.effect_path(destination)
    if source is not None:
        writer.effect_path(source.path)
    if edit:
        for original, target, _ in companion_moves(
            reader, source, destination
        ):
            writer.effect_path(original)
            writer.effect_path(target)


def _validate_input(
    reader, writer, read_mode, atom_id, changes, summary, content
):
    if reader.root != writer.root:
        raise ValueError("Reader and Writer must target the same Project")
    if read_mode not in {"filesystem", "database"}:
        raise ValueError(f"Invalid Atom read mode: {read_mode!r}")
    if atom_id is not None and not isinstance(atom_id, str):
        raise ValueError("Atom ID must be a string")
    if not isinstance(changes, dict) or {"atom_id", "state"} & changes.keys():
        raise ValueError("Header changes must exclude Atom ID and State")
    if summary is not None and (
        not isinstance(summary, str)
        or not summary.strip()
        or not summary.isprintable()
    ):
        raise ValueError("Summary must be a nonempty, printable line")
    if content is not None and not isinstance(content, str):
        raise ValueError("Content must be Markdown text")


def _validate_selection(reference, copy, edit, expected_updated_at):
    if type(copy) is not bool or type(edit) is not bool or (copy and edit):
        raise ValueError("Choose at most one of Copy or Edit")
    if copy and reference is None:
        raise ValueError("Copy requires a source reference")
    if edit and (reference is None or reference.version is None):
        raise ValueError(
            "Edit requires an exact Draft or Ticket Asset reference"
        )
    if expected_updated_at is not None and (
        not edit or not isinstance(expected_updated_at, str)
    ):
        raise ValueError("Expected Updated At requires an exact edit")


def _source(reader, database, reference, copy, edit, read_mode):
    if reference is None:
        return None, 1
    hint = database.atom_path(reference) if read_mode == "database" else None
    source, version = reader.select(
        reference, projected_path=hint, allocate=not (copy or edit)
    )
    if edit:
        return source, reference.version
    return source, 1 if copy else version


def _draft_fields(changes, source):
    previous = source.header if source else {}
    fields = previous | changes
    family = fields.get("atom_family")
    if family not in FAMILY_MARKERS or (
        source and previous["atom_family"] != family
    ):
        raise ValueError(
            "Supply a SPEC or TKT family consistent with the source"
        )
    if family == "TKT":
        fields.setdefault("priority", 2)
    for key in ("context", "relations"):
        if key in fields:
            if not isinstance(fields[key], dict):
                raise ValueError(f"Header {key} must be a mapping")
            fields[key] = previous.get(key, {}) | changes.get(key, {})
    return fields


def _identify(fields, atom_id, version):
    family = fields.pop("atom_family")
    fields.pop("atom_id", None)
    fields.pop("state", None)
    order = (
        "concern",
        "container",
        "tier",
        "priority",
        "context",
        "relations",
    )
    authored = {key: fields.pop(key) for key in order if key in fields}
    return {
        "atom_family": family,
        "atom_id": atom_id,
        **authored,
        **fields,
        "state": {
            "status": "draft",
            "version": version,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
    }


def _add_predecessor(fields, source):
    state = source.header["state"]
    suffix = "-draft" if state["status"] == "draft" else ""
    predecessor = f"{source.header['atom_id']}@{state['version']}{suffix}"
    relations = fields.setdefault("relations", {})
    targets = relations.setdefault("IS_REPLACEMENT_FOR", [])
    if not isinstance(targets, list):
        raise ValueError("IS_REPLACEMENT_FOR must be a list of references")
    if predecessor not in targets:
        relations["IS_REPLACEMENT_FOR"] = [*targets, predecessor]


def _owner(reader, database, container, *, source=None):
    if not isinstance(container, dict):
        raise ValueError("Container must be a mapping")
    if container.keys() == {"component"}:
        return reader.root / database.component_directory(
            container["component"]
        ), None
    if container.keys() == {"atom"}:
        reference = reader.reference(container["atom"])
        if reference.version is not None:
            raise ValueError("Container Atom must use a stable ID")
        parent = (
            enclosing_carrier(reader, source.path, reference.atom_id)
            if source
            else None
        )
        if parent is None:
            parent, _ = reader.select(
                reference, owner=True, allow_draft_owner=True
            )
        return parent.path.with_suffix(""), parent.header.get("context", {})
    raise ValueError("Container needs one Component or Atom ID")


def _draft_body(source, summary, content):
    body = (
        (source.content if source else "")
        if content is None
        else content.replace("\r\n", "\n")
    )
    index = summary_heading_end(body)
    if index is None:
        if not summary:
            raise ValueError("A Draft requires a Summary")
        return summary, f"## Summary\n\n{summary}\n\n{body}"
    lines = body.splitlines(keepends=True)
    while index < len(lines) and not lines[index].strip():
        index += 1
    if index == len(lines) or re.match(r"^[ \t]*#", lines[index]):
        raise ValueError("A Draft requires a nonempty Summary")
    if summary is not None:
        lines[index] = summary + "\n"
    return lines[index].strip(), "".join(lines)


def _verify(reader, path, destination, header, content, ref_id):
    try:
        if path != reader.root / destination:
            raise ValueError("Saved path disagrees with derived Draft path")
        carrier = reader.read(path)
        if (carrier.header, carrier.content, carrier.path) != (
            header,
            content,
            path,
        ):
            raise ValueError(
                "Saved carrier disagrees with the requested Draft"
            )
    except (OSError, ValueError) as error:
        raise RuntimeError(
            f"Draft was written but verification failed: {path}"
        ) from error
    return {
        "atom_id": header["atom_id"],
        "ref_id": ref_id,
        **header["state"],
        "filename": path.name,
        "path": path.relative_to(reader.root).as_posix(),
        "header": carrier.header,
        "content": carrier.content,
    }
