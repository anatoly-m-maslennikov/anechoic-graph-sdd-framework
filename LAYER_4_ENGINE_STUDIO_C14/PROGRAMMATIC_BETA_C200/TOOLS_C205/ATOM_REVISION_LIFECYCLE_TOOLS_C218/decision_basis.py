"""Compare the held C218 read grant, Canon inputs, and compiled validator."""

import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
)

from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._capture import _parse
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import StagedAtom

SOURCE = Path(__file__).resolve().parents[2] / 'PROCESSORS_C204/ATOM_AND_RELATION_PROJECTION_C217'


class DecisionBasis:
    def __init__(self, owner, adapter, reader, read, image):
        self.owner, self.adapter, self.reader, self.read = owner, adapter, reader, read
        self.image = image
        scope = owner.admission.scope
        if (read.original_component != 'C218' or read.operation != 'read_sql'
                or reader.original_component != 'C218' or reader.mode != 'RO'
                or (read.project, read.runtime, read.instance_id) != (scope.project, scope.runtime, scope.instance_id)
                or reader.database != owner.admission.writer.database
                or adapter._server_instance != owner.admission.server_instance):
            raise ValueError('Expected the issued C218 read binding for this Project')
        adapter._check_handle(reader, 'RO')
        adapter._execute_context(read)

    def rows(self, sql, *parameters):
        return self.adapter.read_sql(self.reader, f'c218-{uuid4().hex}', sql, list(parameters), context=self.read)['data']['rows']

    def verify(self):
        image = self.image.verify()
        ready = self.owner.readiness
        if ready is None or ready.job.model_basis != image.basis:
            raise ValueError('Project is not Ready on the supported Model basis')
        if self.rows('SELECT basis, sha256(model::VARCHAR) FROM canon.mrt_model') != [[image.basis, image.basis]]:
            raise ValueError('Committed Model differs from the paired validator')
        expected = sorted((entry['id'], image.basis, entry) for entry in image.document['templates'])
        actual = [(id_, basis, decode(value)) for id_, basis, value in self.rows(
            'SELECT id, basis, template::VARCHAR FROM canon.mrt_resolved_templates ORDER BY id')]
        if actual != expected:
            raise ValueError('Committed Templates differ from the paired validator')

    def component_directory(self, component):
        rows = self.rows('SELECT json_extract_string(identity, \'$.source\') FROM canon.mrt_components WHERE id = ?',
                         component)
        if len(rows) != 1 or not rows[0][0]:
            raise ValueError('Expected one committed Component placement')
        source = Path(rows[0][0])
        if (not source.is_relative_to(self.owner.admission.control_root) or not source.is_file()
                or source.resolve(strict=True) != source):
            raise ValueError('Committed Component source is outside the admitted control tree')
        return source.parent

    def atom_path(self, reference):
        rows = self.rows('SELECT "Header.Carrier.File.path" FROM atom_processor.mrt_atoms '
                         'WHERE "Header.Identity.ID" = ? AND "Header.Revision.version" = ? '
                         'AND "Header.Revision.status" = \'draft\' AND "Header.Directive.Template" = \'decision\'',
                         reference.atom_id, reference.version)
        if len(rows) != 1 or not rows[0][0]:
            raise ValueError('Expected one committed Decision Draft')
        return Path(rows[0][0])

    def verify_draft(self, path, raw):
        ready = self.owner.readiness
        if ready is None:
            raise RuntimeError('Project no longer has a confirmed publication')
        request = ready.staged.request
        rows = self.rows('''SELECT s.header::VARCHAR, s.content::VARCHAR
          FROM anechoic_loader.stg_atoms s CROSS JOIN anechoic_loader.stg_ops_load_attempts a
          WHERE a.attempt_id = ? AND a.generation = ? AND a.status = 'done' AND a.retained
            AND s.filepath = ? AND s.valid_from <= a.generation_no
            AND (s.valid_until IS NULL OR a.generation_no < s.valid_until)''',
                         request.attempt_id, request.generation, str(path))
        current = _parse(raw, str(path))
        if (len(rows) != 1 or not isinstance(current, StagedAtom)
                or [decode(value) for value in rows[0]] != [current.header, current.content]):
            raise ValueError('Draft differs from the exact retained publication')

    def template_validator(self, family, template):
        if (family, template) != ('SPEC', 'decision'):
            raise ValueError('Only Decision authoring is admitted')
        return self.validate

    def validate(self, header, body):
        owner = header['container']['component']
        self.component_directory(owner)
        staged = _parse(AtomFileWriter.encode(header, body), 'candidate.md')
        if not isinstance(staged, StagedAtom):
            raise TypeError('Invalid Decision carrier')
        carrier = {'path': 'candidate.md', 'filename': staged.filename,
                   'header': json.dumps(staged.header), 'content': json.dumps(staged.content)}
        validate_candidate(self.image, owner, carrier)


def decode(value):
    try:
        return json.loads(value)
    except (TypeError, ValueError) as error:
        raise RuntimeError('Invalid Model validator data') from error


def validate_candidate(image, component, carrier):
    with TemporaryDirectory(prefix='c218-decision-') as scratch:
        root = Path(scratch)
        environment = {**os.environ, 'LEAN_PATH': os.pathsep.join((scratch, str(image.package)))}
        request, reply = root / 'request.json', root / 'reply.json'
        request.write_text(json.dumps([carrier]), encoding='utf-8')
        subprocess.run([image.lean, '-DwarningAsError=true', '-o', root / 'BootstrapCarrierValidation.olean',
                        'BootstrapCarrierValidation.lean'], cwd=SOURCE, env=environment, check=True, capture_output=True)
        subprocess.run([image.lean, '-DwarningAsError=true', '--run', 'ValidateBootstrapBatch.lean',
                        request, reply, component], cwd=SOURCE, env=environment, check=True, capture_output=True)
        verdict, = decode(reply.read_bytes())
    if verdict['issue'] is not None or verdict['component_id'] != component or verdict['source'] != carrier:
        raise ValueError('Decision did not pass the committed Model validator')
