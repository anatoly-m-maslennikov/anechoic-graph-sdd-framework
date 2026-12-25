"""C218 owns exact Specification Draft effects in the admitted Project."""

from contextlib import contextmanager
from datetime import UTC, datetime
from threading import get_ident

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomFileReader,
    Carrier,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.file_access import (
    read_project_bytes,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.project_mount_grant import (
    ProjectWriteDenied,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.change_atom_status__pub import (
    change_atom_status,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    _draft_body,
    _draft_fields,
    _identify,
    _verify,
    create_update_atom,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)

from .decision_requests import (
    CreateDraft,
    DeriveDraft,
    EditDraft,
    parse_request,
    require_version,
)
from .write_preflight import ExactCreate, WritePreflight


class WriteScope:
    def __init__(self, control, scratch):
        self.control, self.scratch = control, scratch

    def check_path(self, path):
        if not path.is_relative_to(self.control) and not path.is_relative_to(
            self.scratch
        ):
            raise ProjectWriteDenied(
                "C218 write is outside this Project control tree"
            )


class Writer(AtomFileWriter):
    def __init__(self, root, control, scope, admission):
        super().__init__(root, control, write_grant=scope)
        self.admission = admission
        self._guard_thread: int | None = None

    @contextmanager
    def guard(self, preflight=None, *, recover_interrupted=False):
        if recover_interrupted:
            raise ProjectWriteDenied("C218 cannot recover interrupted writes")
        with super().guard(preflight, recover_interrupted=False):
            self._guard_thread = get_ident()
            try:
                yield
            finally:
                self._guard_thread = None

    def create(self, destination, header, content):
        relative = self.effect_path(destination)
        recheck = (
            self._recheck_exact_create
            if self._guard_thread == get_ident()
            else None
        )
        self.admission.admit_create(
            self.encode(header, content), relative, recheck_files=recheck
        )
        return super().create(destination, header, content)

    def _recheck_exact_create(self, plan: ExactCreate) -> None:
        source = self.effect_path(plan.source)
        if source == plan.destination:
            raise ValueError(
                "The checked C218 create cannot replace its source"
            )
        path, raw = read_project_bytes(self.root, source)
        if path != self.root / source or raw != plan.source_bytes:
            raise ValueError("The checked C218 source changed before create")
        if self.occupied(plan.destination):
            raise ValueError("The checked C218 destination is occupied")

    @contextmanager
    def changes(self, changes):
        changes = tuple(changes)
        if (
            len(changes) != 1
            or changes[0].header is None
            or changes[0].content is None
            or changes[0].raw is not None
        ):
            raise ValueError(
                "The bound validator did not admit the complete file effect set"
            )
        (change,) = changes
        self.effect_path(change.source)
        self.effect_path(change.destination)
        self.admission.admit(self.encode(change.header, change.content))
        with super().changes(changes):
            yield


class CheckedBasis:
    def __init__(self, basis, admit):
        self.basis, self.admit = basis, admit

    def atom_path(self, reference):
        return self.basis.atom_path(reference)

    def component_directory(self, component):
        return self.basis.component_directory(component)

    def template_validator(self, family, template):
        validate = self.basis.template_validator(family, template)

        def check(header, body):
            validate(header, body)
            self.admit.checked(AtomFileWriter.encode(header, body))

        return check


class DecisionFiles:
    def __init__(self, selection, basis):
        admitted = basis.owner.admission
        if (selection.root, selection.control, selection.declaration) != (
            admitted.project_root,
            admitted.control_root,
            admitted.project_declaration,
        ):
            raise ValueError("C218 requires a matching Project file scope")
        self.basis = basis
        self.reader = AtomFileReader(
            selection.root, selection.prefix, control_root=selection.control
        )
        self.scope = WriteScope(
            selection.control, selection.root / ".anechoic_tmp/atom_lifecycle"
        )

    def invoke(self, tool, arguments):
        request = parse_request(tool, arguments)
        with self.basis.owner._lifecycle:
            return self._apply(request, self.basis.verify())

    def _derive(self, request, pin, marker):
        held = self.basis.capture_revision(
            self.reader.read_bytes,
            request.atom_id,
            request.version,
            request.status,
        )
        original = parse_carrier(held.raw, held.path)
        source = Carrier(original.metadata, original.body, held.path, "")
        fields = _draft_fields({}, source)
        container = fields.get("container")
        if not isinstance(container, dict) or container.keys() != {
            "component"
        }:
            raise ValueError(
                "Derived Specification requires a committed Component placement"
            )

        def recheck():
            if self.basis.verify() != pin or pin[0] != held.publication:
                raise ValueError(
                    "Project publication or validator changed before file dispatch"
                )
            local = tuple(
                sorted(
                    self.reader.read_revision(name).header["state"]["version"]
                    for name in self.reader.revision_names(atom_id)
                )
            )
            expected = () if request.copy else held.versions
            if (
                local != expected
                or self.basis.retained_versions(held.publication, atom_id)
                != expected
            ):
                raise ValueError(
                    "Target revision history changed before file dispatch"
                )

        admission = WritePreflight(recheck)
        writer = Writer(
            self.reader.root, self.scope.control, self.scope, admission
        )
        with writer.guard(lambda: writer.effect_path(held.path)):
            if request.copy:
                atom_id, version = self.reader.next_id("S"), 1
                if "relations" in fields:
                    fields["relations"].pop("IS_REPLACEMENT_FOR", None)
            else:
                atom_id, version = (
                    request.atom_id,
                    require_version(max(held.versions) + 1),
                )
                relations = fields.setdefault("relations", {})
                history = relations.get("IS_REPLACEMENT_FOR", [])
                relations["IS_REPLACEMENT_FOR"] = list(
                    dict.fromkeys([*history, f"{atom_id}@{held.version}"])
                )
            fields = _identify(fields, atom_id, version, clock=lambda: marker)
            summary, body = _draft_body(
                source, request.summary, request.content
            )
            self.basis.validate(fields, body)
            owner = self.basis.component_directory(container["component"])
            destination = writer.effect_path(
                writer.destination(fields, summary, owner, None)
            )
            ref_id = f"{atom_id}@{version}-draft"
            if not destination.name.startswith(ref_id + "-"):
                raise ValueError(
                    "Derived filename disagrees with Draft reference"
                )
            admission.checked_create(
                writer.encode(fields, body),
                ExactCreate(
                    destination, writer.effect_path(held.path), held.raw
                ),
            )
            saved = writer.create(destination, fields, body)
            return _verify(
                self.reader, saved, destination, fields, body, ref_id
            )

    def _apply(self, request, pin):
        source = None

        def recheck():
            if self.basis.verify() != pin:
                raise ValueError(
                    "Project publication or validator changed before file dispatch"
                )
            if source is not None:
                self.basis.verify_draft(
                    source, self.reader.read_bytes(source)[1]
                )

        admission = WritePreflight(recheck)
        basis = CheckedBasis(self.basis, admission)
        writer = Writer(
            self.reader.root, self.scope.control, self.scope, admission
        )
        marker = datetime.now(UTC).isoformat(timespec="seconds")
        if isinstance(request, DeriveDraft):
            result = self._derive(request, pin, marker)
        elif isinstance(request, CreateDraft):
            result = create_update_atom(
                self.reader,
                writer,
                basis,
                read_mode="database",
                header={
                    "atom_family": "SPEC",
                    "container": {"component": request.owner},
                    "tier": request.tier,
                    "context": {
                        "template": request.template,
                        "viewpoint": request.viewpoint,
                    },
                },
                summary=request.summary,
                content=request.content,
                clock=lambda: marker,
            )
        else:
            exact = f"{request.atom_id}@{request.version}-draft"
            reference = self.reader.reference(exact)
            path = self.basis.atom_path(reference)
            source = path
            self.basis.verify_draft(path, self.reader.read_bytes(path)[1])
            prior, _ = self.reader.select(reference, projected_path=path)
            if prior.path != path or prior.header.get("atom_family") != "SPEC":
                raise ValueError(
                    "Saved source does not match the committed Specification Draft"
                )
            if isinstance(request, EditDraft):
                if marker == request.expected_updated_at:
                    raise ValueError(
                        "A changed Draft needs a new update marker"
                    )
                result = create_update_atom(
                    self.reader,
                    writer,
                    basis,
                    read_mode="database",
                    atom_id=exact,
                    edit=True,
                    expected_updated_at=request.expected_updated_at,
                    summary=request.summary,
                    content=request.content,
                    clock=lambda: marker,
                )
            else:
                result = change_atom_status(
                    self.reader,
                    writer,
                    basis,
                    atom_id=request.atom_id,
                    version=request.version,
                    target_status="ready",
                    read_mode="database",
                )
                saved = result["saved"]
                return {"ref_id": f"{saved['atom_id']}@{saved['version']}"}
        return self._confirm_written_source(result)

    def _confirm_written_source(self, result):
        try:
            path, raw = self.reader.read_bytes(
                self.reader.root / result["path"]
            )
            carrier = parse_carrier(raw, path)
        except (OSError, ValueError) as error:
            raise RuntimeError("Cannot confirm the written source") from error
        if (
            carrier.metadata != result["header"]
            or carrier.body != result["content"]
        ):
            raise RuntimeError(
                "Confirmed file readback does not match the saved carrier"
            )
        return {"source": {**result, "header": carrier.frontmatter}}
