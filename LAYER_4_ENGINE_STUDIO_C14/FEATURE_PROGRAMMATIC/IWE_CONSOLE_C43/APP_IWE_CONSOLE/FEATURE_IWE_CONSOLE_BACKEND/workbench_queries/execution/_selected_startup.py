"""Launch C115 and confirm that the foreground startup commit is ready."""

import json
import os
import subprocess
from hashlib import sha256
from pathlib import Path
from time import sleep

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import KernelReadError
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)
from runtime_settings_CS7.runtime_settings_CS7__public import (
    remaining_timeout,
    runtime_deadline,
)


def _executable():
    binary = Path(os.environ.get("ANECHOIC_C115_BINARY", ""))
    if (
        not binary.is_absolute()
        or not binary.is_file()
        or not os.access(binary, os.X_OK)
    ):
        raise WorkbenchUnavailableError(
            "C115 requires an absolute executable ANECHOIC_C115_BINARY"
        )
    return binary


def launch(owner):
    binary = _executable()
    extensions = Path(
        os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY", "")
    )
    if not extensions.is_absolute() or not extensions.is_dir():
        raise WorkbenchUnavailableError(
            "C115 requires an absolute DuckPGQ extension directory"
        )
    grants = [(grant.operations, grant) for grant in owner._grants.values()]
    grants.extend(owner._workbench_grants.items())
    config = {
        "instance_id": owner.instance,
        "grants": [
            {
                "component": grant.component,
                "token": grant.token,
                "operations": operations,
            }
            for operations, grant in grants
        ],
        "publication": {
            "kernel": "C115",
            "socket": str(owner.socket),
            "selection": owner.selection,
            "model_pin": owner.binding.model_pin,
            "structure_sha256": sha256(
                owner.catalog["structure"].encode("utf-8")
            ).hexdigest(),
            **(
                {"realization_options": owner._graph_options}
                if owner._graph_options is not None
                else {}
            ),
            "status_domains": {
                family: sorted(values)
                for family, values in owner.binding.status_domains.items()
            },
        },
    }
    data = json.dumps(config).encode("utf-8")
    if len(data) > 16384:
        raise WorkbenchUnavailableError("C115 Runtime grant exceeds 16 KiB")
    parent = owner.socket.parent
    grant_file = parent / "grant.json"
    fd = os.open(grant_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)
    return subprocess.Popen(
        [
            binary,
            parent / "project.duckdb",
            owner.socket,
            owner.instance,
            grant_file,
            extensions,
            "--await-startup",
        ],
        stdin=subprocess.DEVNULL,
        stdout=2,
    ), None


def start(owner, source, process, empty_atom_scope, capture_request):
    """Prove startup readiness through C45’s scoped Atom basis."""
    deadline = runtime_deadline("request")
    while process.poll() is None and remaining_timeout(deadline) != 0:
        try:
            owner._basis.atom_basis(empty_atom_scope)
        except KernelReadError as error:
            if error.code == "workbench_unavailable":
                break
            if error.code is not None:
                raise
            sleep(0.05)
        else:
            raise WorkbenchUnavailableError(
                "C115 startup was already committed"
            )
    else:
        raise WorkbenchUnavailableError("C115 did not reach startup admission")

    capture = capture_request(
        owner.binding.selection, owner.binding.status_domains
    )
    capture["defer_archives"] = []
    receipt = owner._publish(
        source,
        "startup_publication",
        capture,
        {
            "capture": {
                "instance_id": owner.instance,
                "model_pin": owner.binding.model_pin,
                "selection": owner.selection,
            },
            "catalog": owner.catalog,
        },
        facts=owner._observations(
            owner.instance, owner.catalog_id, 0, "startup"
        ),
        generation=owner._startup_generation,
    )
    basis = owner._read_atom_basis(empty_atom_scope)
    if (
        receipt["catalog_generation"] != basis["catalog_generation"]
        or receipt["atom_epoch"] != basis["atom_epoch"]
        or basis["atom_epoch"] != 1
        or basis["capture"] is not None
    ):
        raise WorkbenchUnavailableError(
            "C115 startup catalog or Atom epoch differs"
        )
    if owner._continuation is not None:
        owner._observations.confirm_continuation()
        owner._continuation = None
    owner.committed_launch_id = owner._startup_generation
    owner.catalog = None
