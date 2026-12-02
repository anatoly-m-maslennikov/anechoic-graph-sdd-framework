"""Record and check the evidence from each Local Release gate."""

from pathlib import Path

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _file_identity,
    _project_path,
    read_release_selection,
)

from .local_release_canary import canary_endpoint
from .local_release_gates import _LOGS, _ROOT as COMMAND_ROOT
from .local_release_git import ReleaseGitCheckpoints
from .local_release_state import source_identity
from .snapshot_inputs import _COMMIT

PREFLIGHT = "preflight tests"
STATIC = "static tests"
COPY = "copy active sources"
BUILD = "build package"
IMAGE = "prepare candidate image"
IMAGE_TEST = "verify candidate image"
CANARY = "verify candidate canary"
_GATES = {
    PREFLIGHT: ("preflight", ("runtime", "environment")),
    STATIC: ("static", ("runtime", "image", "canary", "environment")),
    "functional tests": ("functional", ("runtime", "environment")),
    IMAGE_TEST: ("image", ("runtime", "image", "environment")),
    CANARY: ("canary", ("runtime", "canary", "environment")),
}


def _proof_inputs(phase, data, inputs):
    fields = {key: inputs[key] for key in _GATES[phase][1]}
    if phase in (IMAGE_TEST, CANARY):
        fields["artifact"] = [
            data.get(key)
            for key in ("image_id", "fingerprint", "build_source_sha")
        ]
    if phase == CANARY:
        fields["target"] = data.get("canary_inputs")
    return fields


def _proved_phases(data):
    return [
        phase
        for phase in _GATES
        if phase in data["done"]
        or (phase == PREFLIGHT and data.get("preflight"))
    ]


def _canary_matches(proof, data):
    endpoint = proof.get("endpoint")
    if endpoint != data.get("canary") or not isinstance(endpoint, str):
        return False
    try:
        return (
            canary_endpoint(f"ANECHOIC_CANARY_ENDPOINT {endpoint}") == endpoint
        )
    except LocalReleaseError:
        return False


def _proof_matches(phase, proof, data, inputs):
    if not isinstance(proof, dict) or proof.get("inputs") != _proof_inputs(
        phase, data, inputs
    ):
        return False
    source = proof.get("source_sha")
    valid_source = (
        isinstance(source, str) and _COMMIT.fullmatch(source) is not None
    )
    if not valid_source and not (source is None and proof.get("legacy")):
        return False
    if proof.get("log_path") != data["logs"].get(_GATES[phase][0]):
        return False
    return phase != CANARY or _canary_matches(proof, data)


class ReleaseGateProofs(ReleaseGitCheckpoints):
    def _new_proof(self, phase, inputs, source, *, legacy=False):
        data = self.journal.data
        proof = {
            "source_sha": source,
            "inputs": _proof_inputs(phase, data, inputs),
            "log_path": self.test_log_paths.get(_GATES[phase][0]),
        }
        if proof["log_path"] is not None and not legacy:
            proof["log_identity"] = self._log_identity(proof["log_path"])
        if phase == CANARY:
            proof["endpoint"] = self.canary_endpoint
        if legacy:
            proof[
                "legacy_combined"
                if phase in (IMAGE_TEST, CANARY)
                else "legacy"
            ] = True
        return proof

    def _run_verified_gate(self, phase):
        self.failed_step = "validate_gate_inputs"
        self._verify_release_inputs()
        data = self.journal.data
        legacy_image = (
            phase == IMAGE_TEST
            and self.default_runner
            and self._test_gate_options().get("source_root") is not None
        )
        checks_target = phase == CANARY or (
            legacy_image and CANARY not in data["done"]
        )
        target = self._target_canary_identity() if checks_target else None
        if phase == CANARY and target != data.get("canary_inputs"):
            self.canary_endpoint = None
        observed_endpoint = self._run_tests(phase)
        self.failed_step = "validate_project_selection"
        if read_release_selection(self.root) != self.selection:
            raise LocalReleaseError("local-release-project-selection-changed")
        self.failed_step = "validate_gate_inputs"
        self._check_resume_head()
        self._verify_release_inputs()
        if checks_target and (
            phase == CANARY or observed_endpoint is not None
        ):
            if target != self._target_canary_identity():
                raise LocalReleaseError("local-release-canary-inputs-changed")
            data["canary_inputs"] = target
            if phase == IMAGE_TEST:
                self.canary_endpoint = observed_endpoint
        data["proofs"][phase] = self._new_proof(
            phase, data["inputs"], self._phase_source()
        )

    def _legacy_identity(self, legacy, current):
        if (
            isinstance(legacy, str)
            and source_identity(
                self.root, COMMAND_ROOT, external=self.default_runner
            )
            == legacy
        ):
            return current
        return None

    def _legacy_proofs(self, current):
        data = self.journal.data
        if "legacy_inputs" not in data:
            return False
        previous = self._legacy_identity(data["legacy_inputs"], current)
        if previous is None:
            if data.get("delivery") is not None:
                raise LocalReleaseError("local-release-gate-inputs-changed")
            data.pop("legacy_inputs")
            return True
        if CANARY in data["done"]:
            if not _canary_matches({"endpoint": self.canary_endpoint}, data):
                raise LocalReleaseError("local-release-resume-journal-invalid")
            if "image" in self.test_log_paths:
                self.test_log_paths.setdefault(
                    "canary", self.test_log_paths["image"]
                )
                data["logs"].update(self.test_log_paths)
        data.pop("legacy_inputs")
        data["inputs"] = previous
        if BUILD in data["done"] and not data.get("build_source_sha"):
            data["build_source_sha"] = data.get("accepted_source_sha")
        for phase in _proved_phases(data):
            source = data.get("accepted_source_sha")
            if not data.get("source_binding") and phase not in (
                IMAGE_TEST,
                CANARY,
            ):
                source = None
            data["proofs"][phase] = self._new_proof(
                phase, previous, source, legacy=True
            )
        data["legacy_proofs"] = data["proofs"].copy()
        return False

    def _log_identity(self, value):
        if not isinstance(value, str) or not Path(value).is_relative_to(_LOGS):
            raise LocalReleaseError("local-release-test-log-path-invalid")
        path = _project_path(
            self.root,
            Path(value),
            label="resume-test-log",
            require_exists=True,
        )
        if not path.is_file():
            raise LocalReleaseError("local-release-test-log-path-invalid")
        return list(_file_identity(path))

    def _log_matches(self, proof):
        if (
            proof.get("log_path") is None
            or proof.get("legacy")
            or proof.get("legacy_combined")
        ):
            return True
        try:
            return self._log_identity(proof["log_path"]) == proof.get(
                "log_identity"
            )
        except LocalReleaseError, OSError:
            return False

    def _invalid_gate_proofs(self, current):
        data = self.journal.data
        invalid = set()
        for phase in _proved_phases(data):
            proof = data["proofs"].get(phase)
            if not _proof_matches(phase, proof, data, current):
                invalid.add(phase)
            elif data.get("delivery") is None and not self._log_matches(proof):
                invalid.add(phase)
        return invalid

    def _verify_gate_proofs(self):
        data = self.journal.data
        if set(
            _proved_phases(data)
        ) != _GATES.keys() or self._invalid_gate_proofs(data["inputs"]):
            raise LocalReleaseError("local-release-gate-evidence-unverified")

    def _invalidate(self, phases):
        data = self.journal.data
        if BUILD in phases:
            data.update(staging=None, build_source_sha=None)
            self.staging = self.package = self.prepared_product = None
            for key in ("package_identity", "product_identity"):
                data.pop(key, None)
        if IMAGE in phases:
            for key in ("image_id", "fingerprint", "provenance"):
                data.pop(key, None)
            self.candidate_image = self.candidate_fingerprint = None
        if COPY in phases:
            data.get("targets", {}).pop(COPY, None)
        if CANARY in phases:
            data["canary"] = self.canary_endpoint = None
            data.pop("canary_inputs", None)
        if PREFLIGHT in phases:
            data["preflight"] = False
        for phase in phases & _GATES.keys():
            data["proofs"].pop(phase, None)
            log = _GATES[phase][0]
            data["logs"].pop(log, None)
            self.test_log_paths.pop(log, None)
        data["done"] = [phase for phase in data["done"] if phase not in phases]
        if data.get("working") in phases:
            data.update(working=None, checkpoint=None)
        self._restore_log_path()

    def _restore_log_path(self):
        self.test_log_path = next(
            (
                self.test_log_paths[log]
                for log, _ in reversed(tuple(_GATES.values()))
                if log in self.test_log_paths
            ),
            None,
        )
