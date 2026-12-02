"""Persist Local Release evidence before and after each phase."""

import json
import os
import tomllib
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _project_path,
)

from .local_release_journal_schema import (
    PHASES as PHASES,
    _checked as _checked,
    _read as _read,
    _same_source_binding,
    binding as binding,
)
from .local_release_source_evidence import (
    _EXCLUDED as _EXCLUDED,
    _OWNED as _OWNED,
    source_identity as source_identity,
    test_environment as test_environment,
)

_RUNS = Path(".anechoic_runtime/simple_local_release/runs")
_STAGES = Path(".anechoic_tmp/simple_local_release")


def abort_request_path(root, journal_path):
    return _project_path(
        root,
        journal_path.parent.relative_to(root) / "abort-requested",
        label="release-abort",
    )


def failure_evidence(journal, error, port):
    data = journal.data if journal is not None else {}
    phases = PHASES[1:2] + PHASES[4:7] + PHASES[9:12]
    if data.get("source_binding") is not None:
        phases = tuple(
            phase
            for phase in phases
            if phase not in {"bump candidate version", "copy active sources"}
        )
    done = data.get("done", ())
    effects = [{"phase": phase} for phase in phases if phase in done]
    if data.get("source_binding") is None and data.get("head") is not None:
        effects.insert(0, {"phase": "git checkpoint", "head": data["head"]})
    if (
        "bump candidate version" not in done
        and journal is not None
        and data.get("version") is not None
        and _version_applied(journal, data["version"][1])
    ):
        effects.append({"phase": "bump candidate version"})
    result = {"effects": effects}
    if "evidence" in data:
        result["evidence"] = data["evidence"]
    if port is not None:
        result["port"] = port
    notes = _startup_diagnostics(error)
    if notes:
        result["diagnostics"] = notes
    return result


def _startup_diagnostics(error):
    return [
        note[:4096]
        for note in getattr(error, "__notes__", ())
        if note.startswith("Local Release startup diagnostics: ")
    ][:2]


def _version_applied(journal, expected):
    try:
        path = _project_path(
            journal.root,
            Path("version.toml"),
            label="version-path",
            require_exists=True,
        )
        return path.read_text(encoding="utf-8") == expected
    except LocalReleaseError, OSError, UnicodeError:
        return False


def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", dir=path.parent, encoding="utf-8", delete=False
    ) as output:
        temporary = Path(output.name)
        try:
            output.write(text)
            output.flush()
            os.fsync(output.fileno())
            if path.is_file():
                temporary.chmod(path.stat().st_mode & 0o777)
            os.replace(temporary, path)
            descriptor = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        finally:
            temporary.unlink(missing_ok=True)


class Journal:
    def __init__(
        self,
        root,
        run_id,
        selection,
        options,
        resume,
        *,
        source_binding=None,
        started_at=None,
    ):
        self.root = root
        self.run_id = run_id
        self.path = _project_path(
            root, _RUNS / run_id / "state.json", label="resume-journal"
        )
        if resume:
            self.data = self._resume(selection, source_binding)
        else:
            if self.path.exists():
                raise LocalReleaseError("local-release-run-id-exists")
            self.data = {
                "schema": 2,
                "run_id": run_id,
                "binding": binding(selection),
                "options": options,
                "source_binding": source_binding,
                "docker_context": os.environ.get("DOCKER_CONTEXT"),
                "done": [],
                "working": None,
                "logs": {},
                "proofs": {},
                "release_started_at": started_at,
            }
            self.data["delivery_seen"] = _delivery_record(root)[1]
            self.save()

    def _resume(self, selection, source_binding):
        if not self.path.is_file():
            raise LocalReleaseError("local-release-resume-run-missing")
        data = _checked(_read(self.path), self.run_id)
        if "docker_context" in data and data[
            "docker_context"
        ] != os.environ.get("DOCKER_CONTEXT"):
            raise LocalReleaseError(
                "local-release-resume-docker-context-changed"
            )
        if data["binding"] != binding(selection) or not _same_source_binding(
            data.get("source_binding"), source_binding
        ):
            raise LocalReleaseError("local-release-resume-binding-changed")
        return data

    def save(self):
        _project_path(
            self.root, self.path.relative_to(self.root), label="resume-journal"
        )
        atomic_write(self.path, json.dumps(self.data, sort_keys=True) + "\n")

    def abort_path(self):
        return abort_request_path(self.root, self.path)

    def check_abort(self):
        if self.abort_path().exists():
            raise LocalReleaseError("local-release-aborted")

    def begin(self, phase):
        self.data["working"] = phase
        self.save()

    def finish(self, phase, **values):
        self.data.update(values, working=None)
        self.data["done"] = [
            item
            for item in PHASES
            if item == phase or item in self.data["done"]
        ]
        self.save()

    def record_failure(self, phase, error, paths):
        self.data["logs"].update(paths)
        failure = {
            "phase": phase,
            "source_sha": self.data.get("accepted_source_sha"),
            "error": str(error)[:8500],
            "error_type": type(error).__name__,
            "logs": paths.copy(),
        }
        notes = _startup_diagnostics(error)
        if notes:
            failure["diagnostics"] = notes
        self.data.setdefault("failures", []).append(failure)
        try:
            self.save()
        except OSError:
            pass

    def record_logs(self, paths):
        self.data["logs"].update(paths)
        self.save()

    def staging(self):
        value = self.data.get("staging")
        if value is None:
            return None
        if not isinstance(value, str):
            raise LocalReleaseError("local-release-resume-staging-invalid")
        path = Path(value)
        if path.parent != _STAGES or not path.name.startswith(
            self.run_id + "-"
        ):
            raise LocalReleaseError("local-release-resume-staging-invalid")
        return _project_path(self.root, path, label="resume-staging")

    def delivery(self, *, claim=False):
        path, latest = _delivery_record(self.root)
        prior = self.data.get("delivery")
        self_record = {"run_id": self.run_id}
        if not _current_delivery(self.data, latest):
            raise LocalReleaseError("local-release-resume-superseded")
        if not claim:
            return
        if prior is None:
            self.data["delivery"] = latest
            self.save()
        if latest != self_record:
            atomic_write(path, json.dumps(self_record) + "\n")


def _delivery_record(root):
    path = _project_path(
        root, _RUNS.with_name("delivery.json"), label="resume-delivery"
    )
    value = _read(path) if path.exists() else {}
    if value != {} and (
        not isinstance(value, dict)
        or set(value) != {"run_id"}
        or not isinstance(value["run_id"], str)
    ):
        raise LocalReleaseError("local-release-resume-delivery-invalid")
    return path, value


def _current_delivery(data, latest):
    prior = data.get("delivery")
    origin = prior if prior is not None else data.get("delivery_seen")
    return latest in (origin, {"run_id": data["run_id"]})


def open_artifacts(root):
    """Yield staging paths, image IDs, and logs for open Local Releases."""
    directory = _project_path(root, _RUNS, label="resume-journal")
    if not directory.exists():
        return
    _, latest = _delivery_record(root)
    for entry in directory.iterdir():
        path = _project_path(
            root, _RUNS / entry.name / "state.json", label="resume-journal"
        )
        if not path.is_file():
            continue
        data = _checked(_read(path), entry.name)
        if (data.get("result") or {}).get(
            "outcome"
        ) != "completed" and _current_delivery(data, latest):
            logs = tuple(data["logs"].values()) + tuple(
                path
                for failure in data.get("failures", ())
                for path in failure["logs"].values()
            )
            yield data.get("staging"), data.get("image_id"), logs


def release_evidence(run):
    version = tomllib.loads(
        (run.package / "version.toml").read_text(encoding="utf-8")
    )["framework"]["version"]
    data = run.journal.data
    build = data["provenance"]["head_commit"]
    details = {
        "source_sha": build,
        "image_build_sha": build,
        "accepted_source_sha": data["accepted_source_sha"],
        "verified_phases": data["proofs"],
        "failed_attempts": data.get("failures", []),
        "version": version,
        "project_instance": run.selection.instance_id,
        "project_root": str(run.root),
        "control_root": run.selection.control_relative.as_posix(),
        "port": run.production_port,
        "target_manifest_sha256": data["target_binding"][0],
        "target_runtime_settings_sha256": data["target_binding"][1],
        "image_id": run.candidate_image,
        "fingerprint": run.candidate_fingerprint,
        **run.readiness,
    }
    if "legacy_inputs" in data:
        details["legacy_gate_evidence"] = _legacy_gate_evidence(data)
    if details.get("readiness") == "healthy":
        details["observed_at"] = datetime.now(timezone.utc).isoformat(
            timespec="milliseconds"
        )
    return details


def _legacy_gate_evidence(data):
    recorded = data["legacy_inputs"]
    digest = (
        recorded
        if isinstance(recorded, str)
        else sha256(json.dumps(recorded).encode()).hexdigest()
    )
    return {
        "recorded_inputs_sha256": digest,
        "source_sha": data["accepted_source_sha"],
        "combined_gate_log": data["logs"].get("image"),
        "canary_endpoint": data.get("canary"),
    }
