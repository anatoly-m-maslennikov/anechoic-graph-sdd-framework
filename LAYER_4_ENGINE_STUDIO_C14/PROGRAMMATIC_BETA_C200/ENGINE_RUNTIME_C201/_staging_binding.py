"""An already-admitted Project and its issued C211 write capabilities."""

from dataclasses import dataclass
from pathlib import Path

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._c209 import (
    AdmissionContext, BatchAdmissionContext, C209Adapter, Connection,
)
from ..SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic import Scope, _writer_admitted


def identifier(value):
    return (isinstance(value, str) and bool(value.strip()) and value == value.strip()
            and "/" not in value and "\\" not in value and "\x00" not in value)


def canonical_directory(path):
    return path.is_absolute() and ".." not in path.parts and path.resolve(strict=True) == path and path.is_dir()


@dataclass(frozen=True)
class ProjectStagingBinding:
    project_root: Path
    control_root: Path
    scope: Scope
    adapter: C209Adapter
    writer: Connection
    statement_grant: AdmissionContext
    batch_grant: BatchAdmissionContext

    def verify(self):
        if not all(canonical_directory(root) for root in (self.project_root, self.control_root)):
            raise ValueError("Expected existing canonical Project directories")
        if not self.control_root.is_relative_to(self.project_root):
            raise ValueError("Control root must belong to the selected Project")
        scope = self.scope
        if (type(scope) is not Scope or not all(identifier(part) for part in
                (scope.project, scope.runtime, scope.instance_id)) or not isinstance(self.adapter, C209Adapter)
                or not _writer_admitted(self.writer, self.statement_grant, self.batch_grant, scope)):
            raise ValueError("Staging scope or C209 grants do not match")
        # Verify the handles and modes issued by this adapter, not a copied token.
        self.adapter._check_handle(self.writer, "RW")
        self.adapter._execute_context(self.statement_grant)
        self.adapter._execute_batch_context(self.batch_grant)
