"""Pre-build functional gate against the actual C201 launcher, without Docker."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from .local_mcp_atom_effects import check_atom_effects
from .orbstack_mcp_smoke import check_peer_absence, check_session

ENTRYPOINT = "ENGINE_STUDIO_BETA_C200.ENGINE_RUNTIME_C201.container_start"
ROOT_CARRIER = Path("AN-S-3037-SWE-PROJECT_DECLARATION--declare-anechoic.md")
STUDIO_CARRIER = Path(
    "_anechoic_anechoic/01_TIER_1_ARCHITECTURE/AN-S-3039-SWE-COMPONENT_DECLARATION--declare-engine-studio.md"
)


def wait_for_session(path, child):
    deadline = monotonic() + 120
    while monotonic() < deadline and child.poll() is None:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
        sleep(0.1)
    raise RuntimeError(
        "Local Beta did not publish a session; see launcher.log"
    )


def stop(child):
    if child.poll() is None:
        child.terminate()
    try:
        return child.wait(timeout=20)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait(timeout=10)
        raise


def check(package, evidence):
    evidence.mkdir()
    with TemporaryDirectory(prefix="beta-local-tools-", dir="/tmp") as scratch:
        base = Path(scratch).resolve()
        project, peer, state = base / "project", base / "peer", base / "state"
        for root in (project, peer):
            control = root / "_anechoic_anechoic"
            control.mkdir(parents=True)
            shutil.copy2(ROOT_CARRIER, root)
            shutil.copy2(STUDIO_CARRIER, control)
        state.mkdir(mode=0o700)
        settings = base / "settings.toml"
        settings.write_text(
            f"enabled_projects = {json.dumps([str(project), str(peer)])}\n",
            encoding="utf-8",
        )
        with (evidence / "launcher.log").open("w", encoding="utf-8") as log:
            child = subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    ENTRYPOINT,
                    "--settings",
                    str(settings),
                    "--state",
                    str(state),
                    "--package",
                    str(package),
                    "--port",
                    "0",
                ],
                env=os.environ.copy(),
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            try:
                session = wait_for_session(state / "session.json", child)
                bindings = {row["root"]: row for row in session["projects"]}
                if len(session["projects"]) != 2 or set(bindings) != {
                    str(project),
                    str(peer),
                }:
                    raise RuntimeError(
                        "Local launcher did not return the two exact disposable Projects"
                    )
                binding, neighbor = bindings[str(project)], bindings[str(peer)]
                if (
                    binding["instance"] == neighbor["instance"]
                    or binding["token"] == neighbor["token"]
                ):
                    raise RuntimeError(
                        "Expected independently issued Project sessions"
                    )
                url = f"http://127.0.0.1:{session['port']}"
                authored = check_session(
                    binding,
                    url,
                    other_project=neighbor,
                    check_local_effects=partial(check_atom_effects, project),
                )
                check_session(
                    neighbor,
                    url,
                    other_project=binding,
                    check_local_effects=partial(check_peer_absence, authored),
                )
            finally:
                exit_code = stop(child)
                (evidence / "launcher.exit").write_text(
                    f"{exit_code}\n", encoding="utf-8"
                )
        if exit_code != 0:
            raise RuntimeError("Local launcher did not shut down cleanly")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "host_package",
        type=Path,
        help="Verified host-native Lean and C202 package, not the Linux bundle",
    )
    parser.add_argument("evidence", type=Path, help="Fresh evidence directory")
    args = parser.parse_args()
    check(args.host_package.resolve(strict=True), args.evidence.resolve())


if __name__ == "__main__":
    main()
