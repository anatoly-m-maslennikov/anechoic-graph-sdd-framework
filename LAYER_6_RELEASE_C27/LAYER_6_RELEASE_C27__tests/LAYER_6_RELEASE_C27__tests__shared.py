"""Shared data and invocation helper for release CLI tests."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path

import LAYER_6_RELEASE_C27__shared as release

DRAFT = {
    "base_commit": "a" * 40,
    "head_commit": "b" * 40,
    "changes": [
        {
            "title": "Host command",
            "details": "Route through the host CLI.",
            "evidence": ["AN-T-1"],
            "highlight": True,
        }
    ],
}


class ReleaseCliFixture:
    def invoke(self, arguments: list[str]) -> tuple[int, dict[str, object]]:
        output = io.StringIO()
        with redirect_stdout(output):
            status = release.main(arguments)
        payload = json.loads(output.getvalue())
        if log := payload.get("log"):
            self.addCleanup(Path(log).unlink, missing_ok=True)
        return status, payload
