"""Foreground entrypoint for a local-only Studio container."""

import argparse
import json
import logging
import os
import signal
from functools import partial
from pathlib import Path
from threading import Event
from uuid import uuid4

from ..LIBRARIES.schema_setup.declarations import owner_catalog
from ..PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
)
from ._staging_binding import canonical_directory
from .packaged_admission import InstalledStartup, PackagedProject
from .project_runtime_supervision import supervise_enabled_projects
from .service_children import start_services
from .startup_diagnostics import LOGGER as startup_logger


def installed(root: Path) -> InstalledStartup:
    atoms = root / "atoms"
    catalogs = [
        owner_catalog(atoms, owner) for owner in ("C211", "C217", "C213")
    ]
    image = ImageBasis(
        root / "model.json",
        root / "model-package",
        root / "lean/bin/lean",
        root / "formal-package",
        root / "rule-package",
    )
    has_structure = any(atoms.rglob("AN-S-5886-SWE-TABLE_DDL--*.md"))
    structure = (
        owner_catalog(atoms, "C214", regular_canon=True)
        if has_structure
        else None
    )
    return InstalledStartup(
        root / "bin/anechoic-db-kernel",
        image,
        *catalogs,
        structure=structure,
    )


def write_session(path, bindings, port):
    records = []
    for owner, token in bindings:
        publication = owner.readiness
        if publication is None:
            raise RuntimeError(
                "Project readiness changed before the launcher published its session"
            )
        records.append(
            {
                "root": str(owner.admission.project_root),
                "instance": owner.admission.scope.instance_id,
                "token": token,
                "model_basis": publication.job.model_basis,
                "staging_commit": publication.staged.database_commit.commit_id,
                "projection_commit": publication.database_commit.commit_id,
            }
        )
    pending = path.with_suffix(".pending")
    fd = os.open(pending, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"port": port, "projects": records}, stream)
        os.link(pending, path)
    finally:
        pending.unlink()


def start_project_foreground(owner):
    """Invoke the admitted Project Runtime's one fresh startup attempt."""
    return owner.start_with_projection("fresh", "startup", "g1")


def bind_packaged_lifecycle(owner):
    """Bind lifecycle tools only for the admitted packaged Project subtype."""
    if not isinstance(owner, PackagedProject):
        raise ValueError("Packaged launcher received a foreign Project Runtime")
    return owner.bind_lifecycle()


def advance_watches(owners):
    for ordinal, owner in enumerate(owners, 1):
        invocation = uuid4().hex
        scope = {
            "component": "C201",
            "project_ordinal": ordinal,
            "operation": "advance_watch",
            "correlation_id": invocation,
        }
        try:
            step = owner.advance_ready_watch(invocation, invocation)
        except Exception:  # noqa: BLE001 - one failed Project must not stop the shared gateway.
            logging.getLogger(__name__).error(
                "Studio Project watch stopped without replay", extra=scope
            )
        else:
            if step is not None and (
                step.projection_reply is None
                or step.projection_reply.result is None
            ):
                logging.getLogger(__name__).error(
                    "Studio Project watch did not settle; no replay",
                    extra=scope,
                )


def run(settings, state, package, host, port):
    if (
        not canonical_directory(state)
        or state.stat().st_uid != os.getuid()
        or state.stat().st_mode & 0o077
        or any(state.iterdir())
    ):
        raise ValueError(
            "Use an empty, private, Runtime-owned state directory for this launch"
        )
    startup = installed(package)
    stopping = Event()

    def request_stop(_signum, _frame):
        stopping.set()

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    with supervise_enabled_projects(
        settings,
        admit_project=partial(startup.admit, run_dir=state),
        start_project=start_project_foreground,
        launch_services=start_services,
        mcp_host=host,
        mcp_port=port,
        bind_tools=bind_packaged_lifecycle,
    ) as (owners, bindings, children):
        if children is None:
            raise ValueError(
                "Packaged Studio requires at least one enabled Project"
            )
        session = state / "session.json"
        write_session(session, bindings, children[1].port)
        try:
            while not stopping.wait(0.25):
                if any(child.process.poll() is not None for child in children):
                    raise RuntimeError(
                        "A Studio service exited; startup does not restart it"
                    )
                advance_watches(owners)
        finally:
            session.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", type=Path, required=True)
    parser.add_argument(
        "--state", type=Path, default=Path("/var/lib/anechoic")
    )
    parser.add_argument("--package", type=Path, default=Path("/opt/anechoic"))
    parser.add_argument(
        "--listen",
        default="127.0.0.1",
        help="Explicit C207 listen address inside the container",
    )
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535 or (
        args.port == 0 and args.listen != "127.0.0.1"
    ):
        parser.error(
            "Expected a valid TCP port (0 is available only on loopback)"
        )
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            "%(timestamp)s %(component)s %(levelname)s %(operation)s %(outcome)s id=%(correlation_id)s",
        )
    )
    startup_logger.addHandler(handler)
    startup_logger.setLevel(logging.INFO)
    startup_logger.propagate = False
    run(args.settings, args.state, args.package, args.listen, args.port)


if __name__ == "__main__":
    main()
