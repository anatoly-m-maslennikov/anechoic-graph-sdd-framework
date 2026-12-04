"""Require actual owner settlement before generation handoff."""

import os

import pytest

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution._generation_storage import (
    finish_generation,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


def test_handoff_keeps_identity_and_will_not_replace(tmp_path):
    source = tmp_path / "generation.duckdb"
    target = tmp_path / "project.duckdb"
    source.write_bytes(b"closed generation")
    identity = source.stat().st_ino
    target.write_bytes(b"existing")
    with pytest.raises(FileExistsError):
        finish_generation(source, target, 0)
    assert target.read_bytes() == b"existing" and source.exists()
    target.unlink()
    finish_generation(source, target, 0)
    assert not source.exists()
    assert target.stat().st_ino == identity
    assert target.read_bytes() == b"closed generation"


def test_handoff_refuses_unsettled_and_wal(tmp_path):
    source = tmp_path / "generation.duckdb"
    target = tmp_path / "project.duckdb"
    source.write_bytes(b"owned")
    with pytest.raises(WorkbenchUnavailableError):
        finish_generation(source, target, -9)
    assert source.exists() and not target.exists()
    with pytest.raises(WorkbenchUnavailableError):
        finish_generation(source, target, False)
    assert source.exists() and not target.exists()
    wal = tmp_path / "generation.duckdb.wal"
    wal.write_bytes(b"pending")
    with pytest.raises(WorkbenchUnavailableError):
        finish_generation(source, target, 0)
    assert source.exists() and not target.exists()
    wal.unlink()
    os.symlink(tmp_path / "missing-wal", wal)
    with pytest.raises(WorkbenchUnavailableError):
        finish_generation(source, target, 0)
    assert source.exists() and not target.exists()
    wal.unlink()
    source.unlink()
    os.symlink(target, source)
    with pytest.raises(WorkbenchUnavailableError):
        finish_generation(source, target, 0)
    assert not target.exists()
