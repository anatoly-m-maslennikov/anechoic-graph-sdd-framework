"""Build typed watcher fixtures shared by the C59 tests."""

from pathlib import Path
from pydantic import BaseModel, Field


EPOCH = "00000000-0000-4000-8000-0000000000aa"


BATCH = "00000000-0000-4000-8000-000000000001"


class _WatcherSelection(BaseModel):
    root: Path
    control_relative: str | Path
    instance_id: str
    manifest_sha256: str
    control_root: Path | None = None
    manifest_path: Path | None = None


class _ManifestIdentity(BaseModel):
    manifest_sha256: str


class _AtomCapture(BaseModel):
    deferred_archives: list[str] | None = None
    status_domains: None = None
    versions: list[str]
    carrier_hashes: dict[str, str]
    atoms: list = Field(default_factory=list)
    errors: dict = Field(default_factory=dict)
    rejected_duplicates: dict = Field(default_factory=dict)
    classified_templates: dict = Field(default_factory=dict)
    ingestion_issues: list = Field(default_factory=list)


class _AtomSubmission(BaseModel):
    epoch: int
    selection: _WatcherSelection
    watcher_receipt: dict
    archive: bool
    instance_id: str
    model_pin: tuple[str, str, str]
    operation: str
    paths: list[str]


class _AtomProofScope(BaseModel):
    watcher_commit: object
    events: list
    directories: set
    full: bool
    archive: bool
    selection: object
