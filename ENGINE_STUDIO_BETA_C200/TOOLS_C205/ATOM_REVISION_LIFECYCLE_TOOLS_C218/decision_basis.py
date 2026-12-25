"""Compare the held C218 read grant, Canon inputs, and compiled validator."""

import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
)

from ...PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations._compiler import (
    write_model_launcher,
)
from ...PROCESSORS_C204.PROJECT_MODEL_C213.committed_basis import (
    verify_committed_basis,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._capture import (
    _parse,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    StagedAtom,
)

SOURCE = (
    Path(__file__).resolve().parents[2]
    / "PROCESSORS_C204/ATOM_AND_RELATION_PROJECTION_C217"
)


@dataclass(frozen=True)
class HeldRevision:
    path: Path
    raw: bytes
    publication: object
    version: int
    status: str
    versions: tuple[int, ...]


class DecisionBasis:
    def __init__(self, owner, adapter, reader, read, image):
        self.owner, self.adapter, self.reader, self.read = (
            owner,
            adapter,
            reader,
            read,
        )
        if owner.committed_model_image != image:
            raise ValueError("C218 requires the Runtime-held Model package")
        scope = owner.admission.scope
        if (
            read.original_component != "C218"
            or read.operation != "read_sql"
            or reader.original_component != "C218"
            or reader.mode != "RO"
            or (read.project, read.runtime, read.instance_id)
            != (scope.project, scope.runtime, scope.instance_id)
            or reader.database != owner.admission.writer.database
            or adapter._server_instance != owner.admission.server_instance
        ):
            raise ValueError(
                "Expected the issued C218 read binding for this Project"
            )
        adapter._check_handle(reader, "RO")
        adapter._execute_context(read)

    def rows(self, sql, *parameters):
        return self.adapter.read_sql(
            self.reader,
            f"c218-{uuid4().hex}",
            sql,
            list(parameters),
            context=self.read,
        )["data"]["rows"]

    def verify(self):
        image = self.owner.committed_model_image.verify()
        ready = self.owner.readiness
        if ready is None or ready.job.model_basis != image.basis:
            raise ValueError(
                "Project is not Ready on the supported Model basis"
            )
        ((models, templates),) = self.rows("""SELECT
            coalesce((SELECT to_json(list(to_json(m))) FROM canon.mrt_model m), '[]'::JSON)::VARCHAR,
            coalesce((SELECT to_json(list(to_json(t))) FROM canon.mrt_resolved_templates t), '[]'::JSON)::VARCHAR""")
        verify_committed_basis(
            image.basis, image.document, decode(models), decode(templates)
        )
        return ready, image

    def component_directory(self, component):
        ready = self.owner.readiness
        if ready is None:
            raise ValueError("Expected Ready Project Structure")
        rows = self.rows(
            """SELECT json_extract_string(c.identity, '$.source')
          FROM canon.mrt_components c JOIN canon.mrt_project p ON c.basis = p.basis
          WHERE c.id = ? AND p.model_basis = ?""",
            component,
            ready.job.model_basis,
        )
        if len(rows) != 1 or not rows[0][0]:
            raise ValueError("Expected one committed Component placement")
        source = Path(rows[0][0])
        if (
            not source.is_relative_to(self.owner.admission.control_root)
            or not source.is_file()
            or source.resolve(strict=True) != source
        ):
            raise ValueError(
                "Committed Component source is outside the admitted control tree"
            )
        return source.parent

    def atom_path(self, reference):
        rows = self.rows(
            'SELECT "Header.Carrier.File.path" FROM atom_processor.mrt_atoms '
            'WHERE "Header.Identity.ID" = ? AND "Header.Revision.version" = ? '
            "AND \"Header.Revision.status\" = 'draft'",
            reference.atom_id,
            reference.version,
        )
        if len(rows) != 1 or not rows[0][0]:
            raise ValueError("Expected one committed Draft")
        return Path(rows[0][0])

    def capture_revision(self, read_file, atom_id, version, status):
        """Capture one exact projected source and all its retained version numbers under the owner lock."""
        with self.owner._lifecycle:
            ready = self.owner.readiness
            if ready is None:
                raise RuntimeError(
                    "Project no longer has a confirmed publication"
                )
            if version is None and status != "active":
                raise ValueError("An unversioned source must select Active")
            rows = self.rows(
                """SELECT "Header.Carrier.File.path", "Header.Revision.version", "Header.Revision.status"
                FROM atom_processor.mrt_atoms WHERE "Header.Identity.ID" = ?
                  AND (? IS NULL OR "Header.Revision.version" = ?)
                  AND CASE WHEN ? IS NULL THEN "Header.Revision.status" <> 'draft'
                      ELSE "Header.Revision.status" = ? END""",
                atom_id,
                version,
                version,
                status,
                status,
            )
            if len(rows) != 1 or not rows[0][0]:
                raise ValueError(
                    "Expected one exact projected source revision"
                )
            selected, selected_version, selected_status = rows[0]
            path = Path(selected)
            if (
                not path.is_relative_to(self.owner.admission.control_root)
                or path.resolve(strict=True) != path
            ):
                raise ValueError(
                    "Projected revision is outside the admitted control tree"
                )
            observed, raw = read_file(path)
            if observed != path:
                raise ValueError(
                    "File readback did not match the projected carrier path"
                )
            header = self._verify_retained(ready, path, raw)
            state = header.get("state") if isinstance(header, dict) else None
            if (
                not isinstance(header, dict)
                or not isinstance(state, dict)
                or header.get("atom_id") != atom_id
                or header.get("atom_family") != "SPEC"
                or state.get("version") != selected_version
                or state.get("status") != selected_status
            ):
                raise ValueError(
                    "Projected source identity differs from the retained carrier"
                )
            versions = self.retained_versions(ready, atom_id)
            if (
                selected_version not in versions
                or self.owner.readiness != ready
            ):
                raise ValueError(
                    "Could not pin the exact retained revision history"
                )
            return HeldRevision(
                path, raw, ready, selected_version, selected_status, versions
            )

    def retained_versions(self, ready, atom_id):
        request = ready.staged.request
        population = self.rows(
            """SELECT json_extract(s.header, '$.state.version')::VARCHAR
            FROM anechoic_loader.stg_atoms s CROSS JOIN anechoic_loader.stg_ops_load_attempts a
            WHERE a.attempt_id = ? AND a.generation = ? AND a.status = 'done' AND a.retained
              AND s.valid_from <= a.generation_no AND (s.valid_until IS NULL OR a.generation_no < s.valid_until)
              AND json_extract_string(s.header, '$.atom_id') = ?""",
            request.attempt_id,
            request.generation,
            atom_id,
        )
        versions = tuple(decode(value) for (value,) in population)
        if any(
            type(v) is not int or not 1 <= v < 2**64 for v in versions
        ) or len(versions) != len(set(versions)):
            raise ValueError("Invalid retained revision history")
        return tuple(sorted(versions))

    def verify_draft(self, path, raw):
        ready = self.owner.readiness
        if ready is None:
            raise RuntimeError("Project no longer has a confirmed publication")
        self._verify_retained(ready, path, raw)

    def _verify_retained(self, ready, path, raw):
        request = ready.staged.request
        rows = self.rows(
            """SELECT s.header::VARCHAR, s.content::VARCHAR
          FROM anechoic_loader.stg_atoms s CROSS JOIN anechoic_loader.stg_ops_load_attempts a
          WHERE a.attempt_id = ? AND a.generation = ? AND a.status = 'done' AND a.retained
            AND s.filepath = ? AND s.valid_from <= a.generation_no
            AND (s.valid_until IS NULL OR a.generation_no < s.valid_until)""",
            request.attempt_id,
            request.generation,
            str(path),
        )
        current = _parse(raw, str(path))
        if (
            len(rows) != 1
            or not isinstance(current, StagedAtom)
            or [decode(value) for value in rows[0]]
            != [current.header, current.content]
        ):
            raise ValueError(
                "Carrier differs from the exact retained publication"
            )
        return current.header

    def template_validator(self, family, template):
        if (
            family != "SPEC"
            or not isinstance(template, str)
            or not template.strip()
        ):
            raise ValueError(
                "Expected an explicit Template in the supported Specification carrier layout"
            )
        return self.validate

    def validate(self, header, body):
        owner = header["container"]["component"]
        self.component_directory(owner)
        staged = _parse(AtomFileWriter.encode(header, body), "candidate.md")
        if not isinstance(staged, StagedAtom):
            raise TypeError("Invalid authored carrier")
        carrier = {
            "path": "candidate.md",
            "filename": staged.filename,
            "header": json.dumps(staged.header),
            "content": json.dumps(staged.content),
        }
        validate_candidate(self.owner.committed_model_image, owner, carrier)


def decode(value):
    try:
        return json.loads(value)
    except (TypeError, ValueError) as error:
        raise RuntimeError("Invalid Model validator data") from error


def validator_document(reply):
    try:
        response = decode(reply.read_bytes())
        if not isinstance(response, dict):
            raise TypeError("Expected a validator reply object")
        return response
    except (OSError, TypeError) as error:
        raise RuntimeError("Malformed scoped Model validator reply") from error


def validate_candidate(image, component, carrier):
    with TemporaryDirectory(prefix="c218-authoring-") as scratch:
        root = Path(scratch)
        environment = {
            **os.environ,
            "LEAN_PATH": os.pathsep.join((scratch, str(image.package))),
        }
        request, reply = root / "request.json", root / "reply.json"
        request.write_text(json.dumps(carrier), encoding="utf-8")
        subprocess.run(
            [
                image.lean,
                "-DwarningAsError=true",
                "-o",
                root / "BootstrapCarrierValidation.olean",
                "BootstrapCarrierValidation.lean",
            ],
            cwd=SOURCE,
            env=environment,
            check=True,
            capture_output=True,
        )
        launcher = root / "RunScopedAuthoring.lean"
        write_model_launcher(
            image,
            SOURCE / "ValidateScopedAuthoring.lean",
            launcher,
            "runAuthoring",
        )
        subprocess.run(
            [
                image.lean,
                "-DwarningAsError=true",
                "--run",
                launcher,
                request,
                reply,
                component,
            ],
            cwd=root,
            env=environment,
            check=True,
            capture_output=True,
        )
        response = validator_document(reply)

    if "refusal" in response:
        if not isinstance(response["refusal"], str) or "result" in response:
            raise RuntimeError("Malformed scoped Model validator refusal")
        raise ValueError(
            "The committed Model did not admit the scoped carrier"
        )
    verdict = response.get("result")
    if (
        not isinstance(verdict, dict)
        or verdict.get("source") != carrier
        or "issue" not in verdict
    ):
        raise RuntimeError("Uncorrelated scoped Model validator reply")
    if verdict["issue"] is not None:
        raise ValueError("Carrier did not pass the committed Model validator")
    if verdict.get("component_id") != component:
        raise RuntimeError("Scoped Model validator returned a foreign owner")
