"""Local Release journal schema, phase names, and legacy migration."""

import json
import os
import stat

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
)

PHASES = (
    "validate inputs",
    "bump candidate version",
    "static tests",
    "functional tests",
    "copy active sources",
    "build package",
    "prepare candidate image",
    "verify candidate image",
    "verify candidate canary",
    "copy product to installed framework",
    "install project runtime",
    "start mcp",
    "final",
)
_OLD_PHASES = tuple(
    phase for phase in PHASES if phase != "verify candidate canary"
)


def _read(path):
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, encoding="utf-8") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise ValueError("invalid journal file")
            raw = source.read(32 * 1024 * 1024 + 1)
        if len(raw) > 32 * 1024 * 1024:
            raise ValueError("oversized journal")
        return json.loads(raw)
    except (OSError, ValueError) as error:
        raise LocalReleaseError(
            "local-release-resume-journal-invalid"
        ) from error


def _checked(data, run_id):
    if (
        not isinstance(data, dict)
        or data.get("schema") not in (1, 2)
        or data.get("run_id") != run_id
        or not isinstance(data.get("done"), list)
        or (
            data.get("working") is not None
            and data.get("working") not in PHASES
        )
        or not isinstance(data.get("binding"), list)
        or not isinstance(data.get("options"), list)
        or len(data["options"]) != 2
        or not isinstance(data.get("logs"), dict)
        or not isinstance(data.get("proofs", {}), dict)
        or (
            "docker_context" in data
            and data["docker_context"] is not None
            and not isinstance(data["docker_context"], str)
        )
        or not _checked_failures(data.get("failures", []))
        or (
            data.get("result") is not None
            and not isinstance(data["result"], dict)
        )
    ):
        raise LocalReleaseError("local-release-resume-journal-invalid")
    done = data["done"]
    expected = (
        list(_OLD_PHASES[: len(done)])
        if data["schema"] == 1
        else [phase for phase in PHASES if phase in done]
    )
    if done != expected or (data.get("working") in done):
        raise LocalReleaseError("local-release-resume-journal-invalid")
    if data["schema"] == 1:
        _upgrade_combined_gate(data)
    if data.get("delivery") is not None and any(
        phase not in done for phase in PHASES[:9]
    ):
        raise LocalReleaseError("local-release-resume-journal-invalid")
    return data


def _checked_failures(failures):
    return isinstance(failures, list) and all(
        isinstance(item, dict) and isinstance(item.get("logs"), dict)
        for item in failures
    )


def _upgrade_combined_gate(data):
    data.update(schema=2, legacy_inputs=data.pop("inputs", None), proofs={})
    if "verify candidate image" in data["done"]:
        if not isinstance(data.get("canary"), str):
            raise LocalReleaseError("local-release-resume-journal-invalid")
        data["done"].insert(
            PHASES.index("verify candidate canary"), "verify candidate canary"
        )
    source = data.get("source_binding")
    build = data.get("provenance", {}).get("head_commit")
    data.update(
        accepted_source_sha=source[1] if source else build or data.get("head"),
        build_source_sha=build,
    )


def binding(selection):
    return [
        str(selection.root),
        selection.instance_id,
        selection.control_relative.as_posix(),
        selection.manifest_path.relative_to(selection.root).as_posix(),
        selection.manifest_ref,
    ]


def _same_source_binding(recorded, selected):
    if recorded is None or selected is None:
        return recorded == selected
    return (
        isinstance(recorded, list)
        and len(recorded) == len(selected)
        and (recorded[:1] + recorded[2:] == selected[:1] + selected[2:])
    )
