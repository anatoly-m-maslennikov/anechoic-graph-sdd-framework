"""Observe source reads in the actual Realization worker process."""

from contextlib import contextmanager
import subprocess
from unittest.mock import patch


_PROBE = """
from pathlib import Path
import runpy
import sys

module, root, log, denied = sys.argv[1:]
root, log, denied = Path(root), Path(log), Path(denied) if denied else None
read_bytes = Path.read_bytes
read_text = Path.read_text

def read(path):
    if path.suffix == ".py" and path.is_relative_to(root):
        with log.open("a", encoding="utf-8") as stream:
            stream.write(path.relative_to(root).as_posix() + "\\n")
    if path == denied and log.with_suffix(".blocked").exists():
        raise PermissionError("fixture read denied")
    return read_bytes(path)

def trace(path, *args, **kwargs):
    if path.is_relative_to(root) and path.name.endswith(
        (".spec_trace.md", "__spec_bind.yaml")
    ):
        with log.with_suffix(".traces").open("a", encoding="utf-8") as stream:
            stream.write(path.relative_to(root).as_posix() + "\\n")
    return read_text(path, *args, **kwargs)

Path.read_bytes = read
Path.read_text = trace
sys.argv[:] = [module, str(root)]
runpy.run_module(module, run_name="__main__")
"""


@contextmanager
def graph_worker_probe(read_log, *, denied=None):
    start = subprocess.Popen

    def launch(command, *args, **kwargs):
        if (
            isinstance(command, list)
            and len(command) == 6
            and command[3] == "-m"
            and command[4].endswith(".stg_projection__pub")
        ):
            command = [
                *command[:3],
                "-c",
                _PROBE,
                *command[4:],
                str(read_log),
                str(denied) if denied else "",
            ]
            with read_log.with_suffix(".stderr").open("ab") as stderr:
                return start(command, *args, **{**kwargs, "stderr": stderr})
        return start(command, *args, **kwargs)

    with patch.object(subprocess, "Popen", side_effect=launch):
        yield
