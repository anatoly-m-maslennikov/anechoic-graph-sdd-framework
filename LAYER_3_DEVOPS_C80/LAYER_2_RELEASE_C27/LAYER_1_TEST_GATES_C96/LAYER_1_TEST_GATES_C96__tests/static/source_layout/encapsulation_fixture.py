"""Run declared encapsulation checks on a disposable Git project."""

from functools import partial
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from LAYER_1_TEST_GATES_C96 import boundary_lint
from LAYER_1_TEST_GATES_C96.encapsulation_contracts import (
    encapsulation_contracts__shared as gate,
)


def scan_fixture(self, files, *, coverage=False, sources=None, **declarations):
    root = Path(self.enterContext(TemporaryDirectory())).resolve()
    layer = root / "LAYER_4_ENGINE_STUDIO_C14"
    layer.mkdir()
    subprocess.run(["git", "init", "--quiet", str(root)], check=True)
    for path, content in files.items():
        (layer / path).write_text(content, encoding="utf-8")
    resolve = partial(
        boundary_lint._request, (boundary_lint._REALIZATION, str(root))
    )
    if sources is None:
        sources = [path for path in files if Path(path).suffix == ".py"]
    check = gate.report if coverage else gate.scan
    return check(
        root,
        [
            dict(
                name="fixture",
                sources=[f"{layer.name}/{path}" for path in sources],
                **declarations,
            )
        ],
        resolve,
    )
