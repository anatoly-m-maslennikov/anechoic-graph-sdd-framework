"""Closed receipt checks for the private AN-S-4737@3 live-canary harness.

This module never launches a container, connects to a Project, or performs a
write.  It rejects incomplete evidence rather than inferring a passed gate.
"""

import json
import re
import subprocess
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Never

from .stage1_effect_cases import Stage1EffectCases

_GIT_REVISION = re.compile(r"[0-9a-f]{40,64}")
_IMAGE_ID = re.compile(r"sha256:[0-9a-f]{64}")
_REQUIRED_BUILD_EXITS = (
    "static-resource-caps.exit",
    "static.exit",
    "release-spec.exit",
    "native-case-generation.exit",
    "case-source-bindings.exit",
    "local-tools.exit",
    "functional-process.exit",
    "build.exit",
)


class CanaryReceiptError(RuntimeError):
    """A required canary prerequisite is absent, malformed, or mismatched."""


@dataclass(frozen=True)
class CanaryReceipts:
    source_revision: str
    image_id: str
    stage1_cases_sha256: str


def _fail(message) -> Never:
    raise CanaryReceiptError(message)


def _canonical_directory(value, label):
    path = Path(value)
    try:
        resolved = path.resolve(strict=True)
    except OSError as error:
        raise CanaryReceiptError(
            f"{label} is not an existing directory: {path}"
        ) from error
    if not resolved.is_dir():
        _fail(f"{label} is not a directory: {resolved}")
    return resolved


def _exact_text(path, label):
    try:
        value = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise CanaryReceiptError(
            f"Missing readable {label}: {path}"
        ) from error
    if not value.endswith("\n") or value.count("\n") != 1:
        _fail(f"{label} is not one exact newline-terminated value")
    return value[:-1]


def _zero_exit(path, label):
    if _exact_text(path, label) != "0":
        _fail(f"{label} did not record exit status 0")


def _json_object(path, label):
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise CanaryReceiptError(
            f"{label} is not readable JSON: {path}"
        ) from error
    if not isinstance(value, dict):
        _fail(f"{label} is not a JSON object")
    return value


def _nonempty_file(path, label):
    try:
        if not Path(path).is_file() or Path(path).stat().st_size == 0:
            _fail(f"Missing nonempty {label}: {path}")
    except OSError as error:
        raise CanaryReceiptError(
            f"Missing readable {label}: {path}"
        ) from error


def _git_revision(root, label):
    try:
        value = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError) as error:
        raise CanaryReceiptError(
            f"Could not resolve {label} Git revision"
        ) from error
    if not _GIT_REVISION.fullmatch(value):
        _fail(f"{label} Git revision is not a full object ID")
    return value


def _stage1_receipt(release_cases, verified_cases, label):
    cases = Stage1EffectCases.load(release_cases)
    receipt = _json_object(verified_cases, label)
    expected = {
        "schema": "stage1-mcp-effect-cases/v1",
        "plan_sha256": cases.plan_sha256,
        "verified_case_ids": list(cases.cases),
    }
    if receipt != expected:
        _fail(
            f"{label} does not exactly match release Spec cases"
        )
    return cases.plan_sha256


def _native_plan_identity(native_plan):
    try:
        raw = native_plan.read_bytes()
        plan = json.loads(raw)
        case_ids = [case["case_id"] for case in plan["cases"]]
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise CanaryReceiptError("Native generated case plan is unreadable") from error
    if not case_ids or not all(isinstance(case_id, str) and case_id for case_id in case_ids):
        _fail("Native generated case inventory is invalid")
    return case_ids, sha256(raw).hexdigest()


def _functional_receipt(path, native_plan):
    case_ids, digest = _native_plan_identity(native_plan)
    receipt = _json_object(path, "functional-process receipt")
    commands, manifest = (
        receipt.get("commands"),
        receipt.get("checked_manifest"),
    )
    if (
        receipt.get("phase") != "functional-process"
        or receipt.get("status") != "passed"
        or receipt.get("exit_code") != 0
        or not isinstance(commands, list)
        or not isinstance(manifest, list)
        or not commands
        or len(commands) != len(manifest)
    ):
        _fail(
            "functional-process receipt does not record passing registered cases"
        )
    if len(manifest) != len(case_ids) or len(set(case_ids)) != len(case_ids):
        _fail("Native case receipt does not match the generated inventory")
    for command, entry, case_id in zip(commands, manifest, case_ids, strict=True):
        _verify_functional_case(command, entry, case_id, digest)


def _verify_functional_case(command, entry, case_id, digest):
    if not isinstance(command, dict) or not isinstance(entry, dict):
        _fail("functional-process receipt contains a malformed case")
    if (
        entry.get("name") != case_id
        or entry.get("generated_case_sha256") != digest
        or command.get("name") != case_id
        or command.get("status") != "passed"
        or command.get("exit_code") != 0
    ):
        _fail("functional-process receipt has an unverified case")


def verify_receipts(build_evidence, smoke_evidence, source_root):
    """Return the exact frozen source/image identity or raise explicitly.

    ``source_root`` is the checkout selected for the candidate invocation; it
    must still resolve to the frozen revision.  All paths are explicit inputs
    so a later live driver cannot silently substitute a recent artifact.
    """
    build = _canonical_directory(build_evidence, "build evidence")
    smoke = _canonical_directory(smoke_evidence, "smoke evidence")
    source = _canonical_directory(source_root, "selected source checkout")

    revision = _exact_text(build / "source.revision", "source.revision")
    if not _GIT_REVISION.fullmatch(revision):
        _fail("source.revision is not a full frozen Git revision")
    if _git_revision(source, "selected source checkout") != revision:
        _fail("selected source checkout differs from frozen source.revision")
    frozen = build / "source"
    if (
        _git_revision(
            _canonical_directory(frozen, "frozen source"), "frozen source"
        )
        != revision
    ):
        _fail("frozen source directory differs from source.revision")

    for name in _REQUIRED_BUILD_EXITS:
        _zero_exit(build / name, name)
    _zero_exit(build / "local-tools" / "launcher.exit", "host launcher.exit")
    _functional_receipt(
        build / "functional-process.json", build / "stage1-native-startup-cases.json"
    )
    release_cases = build / "stage1-effect-cases.json"
    plan_sha256 = _stage1_receipt(
        release_cases,
        build / "local-tools" / "verified-effect-cases.json",
        "local verified-effect-cases receipt",
    )
    _stage1_receipt(
        release_cases,
        smoke / "verified-effect-cases.json",
        "smoke verified-effect-cases receipt",
    )

    image_id = _exact_text(build / "image.id", "build image.id")
    iid = _exact_text(build / "build.iid", "build.iid")
    if not _IMAGE_ID.fullmatch(image_id) or iid != image_id:
        _fail(
            "build.iid and image.id are not the same full immutable image ID"
        )
    if (
        _exact_text(smoke / "stage1-smoke.image", "stage1-smoke.image")
        != image_id
    ):
        _fail("stage1-smoke.image differs from the built immutable image ID")
    if _exact_text(smoke / "image.id", "smoke image.id") != image_id:
        _fail("smoke image.id differs from the built immutable image ID")
    _zero_exit(smoke / "container.exit", "smoke container.exit")
    _nonempty_file(smoke / "container.log", "smoke container.log")
    _nonempty_file(smoke / "container.removed", "smoke container.removed")
    _nonempty_file(smoke / "smoke.log", "smoke.log")
    return CanaryReceipts(revision, image_id, plan_sha256)
