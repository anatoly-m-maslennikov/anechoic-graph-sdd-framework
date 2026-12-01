"""Reuse case outcomes from the latest incomplete Dev E2E attempt."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess

from pydantic import BaseModel, ConfigDict, Field
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

from ._dev_canary_browser import FRONTEND

_REPORTS = Path(".anechoic_tmp/tests/reports")
_ENGINE_ENV = Path("LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine")


class Context(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    revision: str = Field(pattern=r"^[0-9a-f]{40}$")
    environment: str = Field(pattern=r"^[0-9a-f]{64}$")
    target: dict[str, str]
    production_source_sha: str | None = Field(
        default=None, pattern=r"^[0-9a-f]{40}$"
    )


def _git_changes(source, context):
    def git(*args):
        return subprocess.check_output(
            ("git", *args),
            cwd=source,
            stderr=subprocess.DEVNULL,
            timeout=runtime_timeout("request"),
        )

    if git("rev-parse", "HEAD").decode().strip() != context.revision:
        raise ValueError("candidate HEAD differs")
    if git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("candidate checkout is not clean")
    return (
        git(
            "diff",
            "--name-only",
            "-z",
            "--no-renames",
            context.production_source_sha,
            context.revision,
        )
        .decode()
        .split("\0")
    )


def _classify_changes(changes):
    console = str(FRONTEND) + "/"
    mcp = (
        "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/"
        "MCP_PATCHBAY_C21/FEATURE_MCP/"
    )
    reasons = {"console": [], "mcp": []}
    for path in filter(None, changes):
        if path.startswith(console):
            reasons["console"].append(path)
        elif (
            path.startswith(mcp + "FEATURE_MCP__tests/")
            or path == mcp + "server.py"
        ):
            reasons["mcp"].append(path)
        elif path not in {"README.md", "version.toml"} and not (
            path.startswith("LAYER_5_PROJECT_DOCUMENTATION_C97/")
            and path.endswith(".md")
        ):
            reasons["console"].append(path)
            reasons["mcp"].append(path)
    return {
        suite: "changed: " + ", ".join(paths) if paths else "unchanged"
        for suite, paths in reasons.items()
    }


def select_suites(source, context):
    """Select only when the candidate and production trees are provable."""
    selection = {
        "api": "always required",
        "console": "baseline unavailable",
        "mcp": "baseline unavailable",
    }
    if context is None or context.production_source_sha is None:
        return selection
    try:
        return {
            "api": "always required",
            **_classify_changes(_git_changes(source, context)),
        }
    except OSError, subprocess.SubprocessError, UnicodeError, ValueError:
        return {
            **selection,
            "console": "source comparison unavailable",
            "mcp": "source comparison unavailable",
        }


def check_api(endpoint, project, selection):
    """Check the real catalog and a query through the host HTTP contract."""
    import httpx2
    from contextlib import closing
    from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
        AdmissionClient,
    )

    with closing(AdmissionClient()) as admit:
        binding = admit(project, selection["control_root"])
    with httpx2.Client(trust_env=False, timeout=None) as client:
        catalog = client.get(endpoint + "/")
        catalog.raise_for_status()
        tools = catalog.json()["result"]["tools"]
        if "query_run" not in {tool["name"] for tool in tools}:
            raise ValueError("API catalog does not advertise query_run")
        response = client.post(
            endpoint + "/",
            headers={"X-Anechoic-Project-Instance": binding.instance_id},
            json={
                "name": "query_run",
                "arguments": {
                    "project_root": str(project),
                    "sql": "SELECT 42",
                    "result_delivery": "inline",
                },
                "session_id": None,
                "public_base_url": None,
            },
        )
        response.raise_for_status()
        payload = response.json()
        if payload["project"]["instance_id"] != binding.instance_id or payload[
            "result"
        ]["value"]["rows"] != [[42]]:
            raise ValueError("API query returned an unexpected result")
    return {"status": "passed", "catalog_tools": len(tools)}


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
            "_dev_canary_probe.py",
            "_release_canary.py",
            "_release_canary_support.py",
            "_release_canary_mcp.py",
            "_canary_copy.py",
            "_canary_restart.py",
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
    context = Context.model_validate_json(serialized) if serialized else None
    selection = select_suites(source, context)
    report["suite_selection"] = selection
    report["production_source_sha"] = (
        context.production_source_sha if context else None
    )
    if context is None:
        return {}
    report.update(
        case_revision=context.revision,
        case_scope={
            "project": str(root),
            "environment": context.environment,
            "target": context.target,
            "production_source_sha": context.production_source_sha,
            "selection": selection,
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
