"""Keep release transcripts outside Docker and temporary staging."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
from uuid import uuid4

from .local_release_safety import _owned_directory
from .release_cleanup_identity import IDENTIFIER, IMAGE, run_docker


RELEASE_LOGS = Path(".anechoic_runtime/logs/local_release")
_SEGMENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


@contextmanager
def open_release_log(root, run_id, name):
    if not _SEGMENT.fullmatch(run_id) or not _SEGMENT.fullmatch(name):
        raise ValueError("Invalid release log identity")
    with _owned_directory(
        root, RELEASE_LOGS / run_id, sync_created=True
    ) as directory:
        fd = os.open(
            name,
            os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=directory,
        )
        with os.fdopen(fd, "w+b") as output:
            try:
                yield output
            finally:
                output.flush()
                os.fsync(output.fileno())
                os.fsync(directory)


def write_release_log_metadata(root, run_id, log_name, metadata):
    with open_release_log(root, run_id, log_name + ".json") as output:
        output.write(
            (
                json.dumps({"run_id": run_id, "log": log_name, **metadata})
                + "\n"
            ).encode()
        )


def archive_container_log(
    root,
    run_id,
    identifier,
    image_id,
    exit_code=None,
    *,
    runner=None,
    health_probes=None,
):
    if (
        IDENTIFIER.fullmatch(identifier) is None
        or IMAGE.fullmatch(image_id) is None
    ):
        raise ValueError("Invalid container log identity")
    if exit_code is None:
        state = json.loads(
            run_docker(
                root,
                runner,
                "container",
                "inspect",
                "--format",
                "{{json .State}}",
                identifier,
            )
        )
        if (
            not isinstance(state, dict)
            or state.get("Running") is not False
            or type(state.get("ExitCode")) is not int
        ):
            raise ValueError("Container exit state is unavailable")
        exit_code = state["ExitCode"]
    name = f"container-{identifier}-{uuid4().hex}.log"
    argv = ("docker", "container", "logs", "--timestamps", identifier)
    with open_release_log(root, run_id, name) as output:
        if runner is None:
            result = subprocess.run(
                argv,
                cwd=root,
                stdout=output,
                stderr=subprocess.STDOUT,
                timeout=30,
                check=False,
            )
        else:
            result = runner(argv, root)
            for stream in (result.stdout, result.stderr):
                if stream:
                    output.write(stream.encode("utf-8", errors="replace"))
        if result.returncode:
            raise RuntimeError("Docker container log export failed")
    write_release_log_metadata(
        root,
        run_id,
        name,
        {
            "container_id": identifier,
            "image_id": image_id,
            "exit_code": exit_code,
            **(
                {"health_probes": health_probes}
                if health_probes is not None
                else {}
            ),
        },
    )
