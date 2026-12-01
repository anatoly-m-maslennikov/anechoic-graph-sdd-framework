"""Carry a stopped Dev E2E database into the packaged restart check."""

from hashlib import file_digest
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project__shared import (
    PROJECT_DATABASE,
)

from ._release_canary_support import CanaryError, image_timeout

_REPORTS = Path(".anechoic_tmp/test_reports")
_PROJECT = "restart-project"


def retain_database(project, artifacts, seed, report):
    database = _database(project)
    import duckdb

    with duckdb.connect(str(database)) as connection:
        connection.execute("CHECKPOINT")
    report["restart_database_sha256"] = _digest(database)
    report["restart_seed"] = seed
    project.rename(artifacts / _PROJECT)


def restart_checkpoint(source, path, target, run_id, prefix):
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        artifacts = Path(report["artifacts"])
        project = artifacts / _PROJECT
        seed = report["restart_seed"]
        if (
            report["phase"] != "dev-canary"
            or report["status"] != "passed"
            or report["run_id"] != run_id
            or report["case_scope"]["project"] != str(target)
            or artifacts.parent != source / _REPORTS
            or not artifacts.name.startswith("dev-e2e-")
            or project.resolve(strict=True) != project
            or re.fullmatch(rf"{re.escape(prefix)}-S-[0-9]+", seed) is None
            or _digest(_database(project)) != report["restart_database_sha256"]
        ):
            raise ValueError
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise CanaryError(
            "local-release-dev-canary-database-unverified"
        ) from error
    return project, seed


def _database(project):
    database = project / PROJECT_DATABASE
    if database.resolve(strict=True) != database or not database.is_file():
        raise CanaryError("local-release-dev-canary-database-invalid")
    return database


def _digest(database):
    with database.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def copy_database(source, project):
    target = project / PROJECT_DATABASE
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() or target.resolve() != target:
        raise CanaryError("local-release-canary-database-copy-unsafe")
    shutil.copyfile(_database(source), target)


def require_loader(lines, expected):
    prefix = "ANECHOIC_STARTUP_TIMING "
    for line in lines:
        if line.startswith(prefix):
            event = json.loads(line[len(prefix) :])
            if (
                event.get("phase") == "atom_loader_started"
                and event.get("loader") == expected
            ):
                return
    raise CanaryError(f"Canary did not observe the {expected} Atom Loader")


def require_watcher(lines, mode):
    prefix = "ANECHOIC_STARTUP_TIMING "
    for line in lines:
        if line.startswith(prefix):
            event = json.loads(line[len(prefix) :])
            if (
                event.get("phase") == "atom_watcher_ready"
                and event.get("loader") == "rust"
                and event.get("mode") == mode
                and type(event.get("pid")) is int
                and event["pid"] > 0
            ):
                return
    raise CanaryError(f"Canary did not observe the {mode} Rust Atom watcher")


def wait_for_watcher(read_lines, mode):
    timeout = image_timeout(30)
    deadline = None if timeout is None else time.monotonic() + timeout
    while True:
        try:
            require_watcher(read_lines(), mode)
            return
        except CanaryError:
            if deadline is not None and time.monotonic() >= deadline:
                raise
            time.sleep(0.2)


def require_startup_evidence(root, container, *, reused_database):
    def read_logs():
        result = subprocess.run(
            ["docker", "logs", container],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            timeout=image_timeout(30),
        )
        return result.stdout + "\n" + result.stderr

    logs = read_logs()
    if reused_database:
        _require_reuse(logs)
    require_loader(logs.splitlines(), "rust")
    try:
        require_watcher(logs.splitlines(), "poll")
    except CanaryError:
        wait_for_watcher(lambda: read_logs().splitlines(), "poll")
    print("Packaged smoke Atom Loader: rust", flush=True)
    print("Packaged smoke Atom watcher: rust poll", flush=True)


def _require_reuse(logs):
    operations = re.findall(
        r"(?m)^Workbench INFO database_edit operation=(\w+) table=projection ",
        logs,
    )
    if operations != ["reuse"]:
        raise CanaryError(
            "local-release-canary-startup-did-not-reuse-database"
        )
    print("Packaged smoke startup reused the Dev E2E database", flush=True)
