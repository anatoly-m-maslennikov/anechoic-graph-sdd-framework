"""Exercise failure rules through the static gate and Realization Graph."""

from functools import partial
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from LAYER_1_TEST_GATES_C96 import boundary_lint
from LAYER_1_TEST_GATES_C96.failure_paths import failure_paths__shared as gate


def call(unit, name, action, **options):
    return {"unit": unit, "call": name, "action": action, **options}


class FailurePathFixture(unittest.TestCase):
    def scan(self, source, operations, *, include_paths=False, **options):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        subprocess.run(["git", "init", "--quiet", str(root)], check=True)
        path = Path("LAYER_4_ENGINE_STUDIO_C14/entry.py")
        (root / path).parent.mkdir()
        (root / path).write_text(source, encoding="utf-8")
        resolve = partial(
            boundary_lint._request,
            (boundary_lint._REALIZATION, str(root)),
        )
        (row,) = gate.scan(
            root,
            [
                {
                    "name": "invocation",
                    "entry": "invoke",
                    "sources": [path.as_posix()],
                    "operations": operations,
                    **options,
                }
            ],
            resolve,
            include_paths=include_paths,
        )
        return row
