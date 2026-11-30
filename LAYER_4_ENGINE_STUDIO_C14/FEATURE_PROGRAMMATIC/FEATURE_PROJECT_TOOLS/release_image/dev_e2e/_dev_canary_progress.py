"""Reuse case outcomes from the latest incomplete Dev E2E attempt."""

from hashlib import sha256
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from ._dev_canary_browser import FRONTEND

_REPORTS = Path(".anechoic_tmp/test_reports")
_ENGINE_ENV = Path("LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine")


class Context(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    revision: str = Field(pattern=r"^[0-9a-f]{40}$")
    environment: str = Field(pattern=r"^[0-9a-f]{64}$")
    target: dict[str, str]
    production_source_sha: str | None = Field(
        default=None, pattern=r"^[0-9a-f]{40}$"
    )


def _suite_identity(source):
    frontend = source / FRONTEND
    tests = frontend / "FEATURE_IWE_CONSOLE_FRONTEND__tests"
    files = list(path for path in tests.rglob("*") if path.is_file())
    harness = Path(__file__).parent
    files.extend(harness.glob("_dev_canary*.py"))
    files.append(harness / "dev_e2e__shared.py")
    files.extend(
        harness.parent / name
        for name in (
            "dev_canary.py",
            "_release_canary.py",
            "_release_canary_support.py",
            "_release_canary_mcp.py",
            "_canary_copy.py",
        )
    )
    files += [
        frontend / name for name in ("package.json", "package-lock.json")
    ]
    files += [
        source / _ENGINE_ENV / name for name in ("pyproject.toml", "uv.lock")
    ]
    digest = sha256()
    for path in sorted(files):
        digest.update(str(path.relative_to(source)).encode())
        digest.update(b"\0")
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _latest_attempt(source, run_id):
    for path in sorted(
        (source / _REPORTS).glob("*-dev-canary-*.json"), reverse=True
    ):
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
        except OSError, ValueError:
            continue
        if isinstance(entry, dict) and entry.get("run_id") == run_id:
            return entry
    return {}


def dev_canary_progress(source, root, run_id, serialized, report):
    if serialized is None:
        return {}
    context = Context.model_validate_json(serialized)
    report.update(
        case_revision=context.revision,
        case_scope={
            "project": str(root),
            "environment": context.environment,
            "target": context.target,
            "production_source_sha": context.production_source_sha,
            "suite": _suite_identity(source),
        },
    )
    prior = _latest_attempt(source, run_id)
    if (
        prior.get("status") == "failed"
        and prior.get("case_scope") == report["case_scope"]
    ):
        return prior
    return {}
