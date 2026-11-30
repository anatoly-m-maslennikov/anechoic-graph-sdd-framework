"""Call Studio's canary driver and admit its test evidence."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Literal

from pydantic import BaseModel, ConfigDict

from .suite_images import CODE_ROOT


class _Reply(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    status: Literal[0, 1]
    report: dict


def run_studio_canary(request, report):
    with TemporaryDirectory(prefix="anechoic-test-gate-") as directory:
        inputs = Path(directory) / "request.json"
        reply = inputs.with_name("reply.json")
        inputs.write_text(json.dumps(request), encoding="utf-8")
        command = (
            sys.executable,
            "-B",
            "-P",
            "-m",
            "FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.canary__pub",
            str(inputs),
            str(reply),
        )
        result = subprocess.run(
            command,
            cwd=CODE_ROOT,
            env=os.environ | {"PYTHONPATH": str(CODE_ROOT)},
            check=False,
        )
        if not reply.is_file():
            raise RuntimeError(
                f"Studio canary exited {result.returncode} without evidence"
            )
        evidence = _Reply.model_validate_json(reply.read_bytes())
        if result.returncode != evidence.status:
            raise RuntimeError(
                "Studio canary status disagrees with its evidence"
            )
    report.update(evidence.report)
    return evidence.status
