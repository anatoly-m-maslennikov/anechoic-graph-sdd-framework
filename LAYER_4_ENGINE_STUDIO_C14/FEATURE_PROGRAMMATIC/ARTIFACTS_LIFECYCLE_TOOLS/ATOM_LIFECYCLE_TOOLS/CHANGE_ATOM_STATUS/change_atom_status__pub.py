"""Change a native Atom's Status under one Project write guard."""

from pathlib import Path

from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.database_reader__pub import (
    open_project_database,
)

from ..ATOM_FILE_READER.atom_file_reader__pub import (
    AtomFileReader,
    enclosing_carrier,
    summary_line,
)
from ..ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
    DestinationCollision,
)
from ..ATOM_FILE_WRITER.project_mount_grant import require_project_grant
from .companion import companion_effects
from .effects import carrier_effect
from .replacement import (
    Revisions,
    archive_destination,
    predecessors,
    promoted_header,
)
from .status_authority import StatusAuthority
from .status_policy import (
    check_promotion,
    check_transition,
    is_epic,
    status,
)


def run_change_status(
    binding, database_connection, args, *, write_grant=None, current=False
):
    """Open the Project Adapters and return the verified effect and catalog ID."""
    require_project_grant(
        write_grant, binding, database_connection["instance"], "change_status"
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
    authority = None
    if current:
        authority = StatusAuthority(
            catalog,
            binding,
            database_connection["instance"],
            reader,
            lambda: open_project_database(binding, **database_connection)[1],
        )
    return change_atom_status(
        reader, writer, database, authority=authority, **args
    ), catalog.generation


def change_atom_status(
    reader,
    writer,
    database,
    *,
    atom_id,
    target_status,
    version=None,
    read_mode="filesystem",
    authority=None,
):
    """Return the verified Status receipt and individual file effects."""
    if reader.root != writer.root:
        raise ValueError("Reader and Writer must target the same Project")
    if read_mode not in {"filesystem", "database"}:
        raise ValueError(f"Invalid Atom read mode: {read_mode!r}")
    if not isinstance(atom_id, str) or not isinstance(target_status, str):
        raise ValueError("Supply an Atom reference and target Status")
    reference = reader.reference(atom_id)

    def prepare():
        revisions = Revisions(reader)
        source = _source(
            reader, database, revisions, reference, version, read_mode
        )
        decision = (
            check_transition
            if authority is None
            else authority.check_transition
        )
        decision(source, target_status)
        return revisions, source

    def preflight():
        revisions, source = prepare()
        for effect in _plan(
            reader,
            writer,
            database,
            revisions,
            source,
            target_status,
            validate=False,
        ):
            writer.effect_path(effect.source)
            writer.effect_path(effect.destination)

    with writer.guard(preflight):
        revisions, source = prepare()
        return _execute(
            reader,
            writer,
            database,
            revisions,
            source,
            target_status,
            authority,
        )


def _execute(reader, writer, database, revisions, source, target, authority):
    rejected = {}
    while True:
        effects = _plan(reader, writer, database, revisions, source, target)
        if authority is not None:
            authority.recheck()
        try:
            with writer.changes(effect.change() for effect in effects):
                verified = [effect.verify(reader) for effect in effects]
        except DestinationCollision as error:
            collision = next(
                (
                    item
                    for item in effects
                    if item.destination == reader.root / error.path
                ),
                None,
            )
            if collision is None or collision.kind != "archived":
                raise
            version = collision.header["state"]["version"]
            rejected.setdefault(collision.header["atom_id"], set()).add(
                version
            )
            revisions = Revisions(reader, rejected)
        else:
            receipt = {"saved": verified[0], "effects": verified}
            if authority is not None:
                receipt["status_authority"] = authority.receipt(
                    source, target
                )
            return receipt


def _source(reader, database, revisions, reference, version, read_mode):
    if version is not None:
        if type(version) is not int or version < 1:
            raise ValueError("Version must be a positive integer")
        if reference.version is None:
            source = revisions.target(
                f"{reference.atom_id}@{version}", allow_draft=True
            )
            return reader.read(source.path)
        if version != reference.version:
            raise ValueError("Atom reference and Version disagree")
    projected = (
        database.atom_path(reference) if read_mode == "database" else None
    )
    source, _ = reader.select(reference, projected_path=projected, owner=True)
    return source


def _plan(
    reader, writer, database, revisions, source, target, *, validate=True
):
    location = _owner(
        reader,
        database,
        source.header,
        physical_child=source.path if target == "archived" else None,
    )
    title = summary_line(source.content)
    if target == "archived":
        header, destination = archive_destination(
            writer, revisions, source, location, title
        )
        final = carrier_effect(source, destination, header, "archived")
        return [
            final,
            *companion_effects(
                reader,
                writer,
                source,
                destination,
                header,
                transition=target,
            ),
        ]
    promotion = check_promotion(source, target)
    if validate:
        validator = _validator(database, source.header)
        if promotion:
            validator(source.header, source.content)
    if promotion:
        expected = writer.destination(source.header, title, *location)
        if source.path.name != expected.name:
            raise ValueError(
                f"Filename disagrees with authored Header and Summary: {source.path}"
            )
    replaced = predecessors(reader, revisions, source, target)
    header = promoted_header(reader, source, target, replaced, title)
    if validate:
        validator(header, source.content)
    destination = writer.destination(header, title, *location)
    effects = [carrier_effect(source, destination, header, "saved")]
    transition = (
        target if promotion or target in {"done", "canceled"} else None
    )
    effects.extend(
        companion_effects(
            reader,
            writer,
            source,
            destination,
            header,
            transition=transition,
            database=database,
            validate=validate,
        )
    )
    for prior in replaced:
        effects.extend(
            _replacement_effects(
                reader,
                writer,
                database,
                revisions,
                prior,
                destination,
                header,
            )
        )
    return effects


def _replacement_effects(
    reader, writer, database, revisions, prior, published, header
):
    previous, archived = archive_destination(
        writer,
        revisions,
        prior,
        _owner(reader, database, prior.header, physical_child=prior.path),
        summary_line(prior.content),
    )
    effects = [carrier_effect(prior, archived, previous, "archived")]
    if (
        is_epic(prior.header)
        and is_epic(header)
        and status(prior) != "archived"
    ):
        effects.extend(
            companion_effects(reader, writer, prior, published, header)
        )
    else:
        effects.extend(
            companion_effects(
                reader,
                writer,
                prior,
                archived,
                previous,
                transition="archived",
            )
        )
    return effects


def _owner(reader, database, header, *, physical_child=None):
    container = header.get("container", {})
    if container.keys() == {"component"}:
        return reader.root / database.component_directory(
            container["component"]
        ), None
    if container.keys() == {"atom"}:
        reference = reader.reference(container["atom"])
        if reference.version is not None:
            raise ValueError("Container Atom must use a stable ID")
        parent = (
            enclosing_carrier(reader, physical_child, reference.atom_id)
            if physical_child
            else None
        )
        if parent is None:
            parent, _ = reader.select(reference, owner=True)
        return parent.path.with_suffix(""), parent.header["context"]
    raise ValueError("Container needs one Component or Atom ID")


def _validator(database, header):
    return database.template_validator(
        header["atom_family"],
        header.get("context", {}).get("template"),
    )
