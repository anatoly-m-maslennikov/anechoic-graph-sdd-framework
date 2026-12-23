"""C218 owns exact Decision file effects in the admitted Project."""

from contextlib import contextmanager
from datetime import UTC, datetime

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomFileReader,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.project_mount_grant import (
    ProjectWriteDenied,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.transaction import (
    TRANSACTION,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.change_atom_status__pub import (
    change_atom_status,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    create_update_atom,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)

from .decision_requests import CreateDecision, EditDecision, parse_request


class WriteScope:
    def __init__(self, control, scratch):
        self.control, self.scratch = control, scratch

    def check_path(self, path):
        if not path.is_relative_to(self.control) and not path.is_relative_to(self.scratch):
            raise ProjectWriteDenied('C218 write is outside this Project control tree')


class Writer(AtomFileWriter):
    @contextmanager
    def guard(self, preflight=None):
        if self.occupied(TRANSACTION):
            raise ProjectWriteDenied('Previous file transaction requires separate settlement')
        with super().guard(preflight):
            yield


class DecisionFiles:
    def __init__(self, selection, basis):
        admitted = basis.owner.admission
        if (selection.root, selection.control, selection.declaration) != (
                admitted.project_root, admitted.control_root, admitted.project_declaration):
            raise ValueError('C218 requires a matching Project file scope')
        self.basis = basis
        self.reader = AtomFileReader(selection.root, selection.prefix, control_root=selection.control)
        self.writer = Writer(selection.root, selection.control, write_grant=WriteScope(
            selection.control, selection.root / '.anechoic_tmp/atom_lifecycle'))

    def invoke(self, tool, arguments):
        request = parse_request(tool, arguments)
        with self.basis.owner._lifecycle:
            self.basis.verify()
            return self._apply(request)

    def _apply(self, request):
        marker = datetime.now(UTC).isoformat(timespec='seconds')
        if isinstance(request, CreateDecision):
            result = create_update_atom(self.reader, self.writer, self.basis, read_mode='database',
                                        header={'atom_family': 'SPEC', 'container': {'component': request.owner},
                                                'tier': request.tier,
                                                'context': {'template': 'decision', 'viewpoint': request.viewpoint}},
                                        summary=request.summary, content=request.content, clock=lambda: marker)
        else:
            exact = f'{request.atom_id}@{request.version}-draft'
            reference = self.reader.reference(exact)
            path = self.basis.atom_path(reference)
            self.basis.verify_draft(path, self.reader.read_bytes(path)[1])
            prior, _ = self.reader.select(reference, projected_path=path)
            if prior.path != path or prior.header.get('context', {}).get('template') != 'decision':
                raise ValueError('Saved source does not match the committed Decision Draft')
            if isinstance(request, EditDecision):
                if marker == request.expected_updated_at:
                    raise ValueError('A changed Draft needs a new update marker')
                result = create_update_atom(self.reader, self.writer, self.basis, read_mode='database',
                                            atom_id=exact, edit=True, expected_updated_at=request.expected_updated_at,
                                            summary=request.summary, content=request.content, clock=lambda: marker)
            else:
                result = change_atom_status(self.reader, self.writer, self.basis, atom_id=request.atom_id,
                                            version=request.version, target_status='ready', read_mode='database')
                saved = result['saved']
                return {'ref_id': f"{saved['atom_id']}@{saved['version']}"}
        try:
            path, raw = self.reader.read_bytes(self.reader.root / result['path'])
            carrier = parse_carrier(raw, path)
        except (OSError, ValueError) as error:
            raise RuntimeError('Cannot confirm the written Decision source') from error
        if carrier.metadata != result['header'] or carrier.body != result['content']:
            raise RuntimeError('Confirmed file readback does not match the saved Decision')
        return {'source': {**result, 'header': carrier.frontmatter}}
