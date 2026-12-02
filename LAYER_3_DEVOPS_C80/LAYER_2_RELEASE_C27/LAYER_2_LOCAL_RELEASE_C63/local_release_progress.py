"""Bind reusable Local Release phase evidence to its inputs and source."""

import json
from hashlib import sha256

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _file_identity,
    _walk_regular_files,
    read_release_selection,
)

from .local_release_package_phases import container_settings
from .local_release_delivery import PRESERVE_FRAMEWORK, verify_recorded_targets
from .local_release_gate_proofs import (
    BUILD as BUILD,
    CANARY as CANARY,
    COPY as COPY,
    IMAGE as IMAGE,
    IMAGE_TEST as IMAGE_TEST,
    PREFLIGHT as PREFLIGHT,
    STATIC as STATIC,
    ReleaseGateProofs,
    _canary_matches,
)
from .local_release_gates import _ROOT as COMMAND_ROOT
from .local_release_state import PHASES
from .prepare_test_environment import (
    check_locked_engine,
    ensure_test_environment,
)
from .release_phase_inputs import phase_inputs
from .release_support import _ROOT_PROJECT_GOAL
from .snapshot_inputs import target_runtime_digest


def _tree_digest(root, files):
    digest = sha256()
    for path in files:
        digest.update(
            json.dumps(
                (path.relative_to(root).as_posix(), _file_identity(path))
            ).encode("ascii")
        )
    return digest.hexdigest()


def _target_canary_files(root, control, installed, installed_files):
    files = _walk_regular_files(
        control,
        excluded_root_directories=frozenset({installed.name.casefold()}),
    )
    files += [
        path
        for path in installed_files
        if path.relative_to(installed).parts[0] in PRESERVE_FRAMEWORK
    ]
    goals = sorted(
        path
        for path in root.iterdir()
        if _ROOT_PROJECT_GOAL.fullmatch(path.name)
    )
    if any(path.is_symlink() or not path.is_file() for path in goals):
        raise LocalReleaseError("local-release-source-entry-unsafe")
    return files + goals


def _gate_changes(data, current, legacy_changed):
    previous = data.get("inputs")
    if "start mcp" in data["done"] and previous is not None:
        current["environment"] = previous["environment"]
    changed = legacy_changed or previous is not None and current != previous
    rebuild = (
        legacy_changed
        or previous is not None
        and previous["runtime"] != current["runtime"]
    )
    return changed, rebuild


class ReleaseProgress(ReleaseGateProofs):
    def _target_binding(self):
        binding = [
            self.selection.manifest_sha256,
            target_runtime_digest(self.root),
        ]
        settings = container_settings(self.root)
        if settings is not None:
            binding.append(settings)
        return binding

    def _bind_target(self):
        target = self._target_binding()
        if (
            read_release_selection(self.root) != self.selection
            or self.journal.data.setdefault("target_binding", target) != target
        ):
            raise LocalReleaseError("local-release-resume-binding-changed")

    def _input_identity(self):
        return phase_inputs(
            self.root,
            COMMAND_ROOT,
            external=self.default_runner,
            cache=self._phase_input_cache,
        )

    def _target_canary_identity(self):
        data = self.journal.data
        files = (
            _walk_regular_files(self.installed)
            if self.installed.exists()
            else []
        )
        original = (data.get("canary_inputs") or {}).get("target_install")
        installed = (
            original
            if data.get("delivery") is not None
            else _tree_digest(self.root, files)
        )
        authoring = _target_canary_files(
            self.root, self.selection.control_root, self.installed, files
        )
        return {
            "target": _tree_digest(self.root, authoring),
            "target_install": installed,
        }

    def _phase_source(self):
        return self.head

    def _assert_resume_source(self):
        pass

    def _verify_release_inputs(self):
        if self._target_binding() != self.journal.data["target_binding"]:
            raise LocalReleaseError(
                "local-release-target-runtime-settings-changed"
            )
        if "bump candidate version" in self.journal.data["done"]:
            self._assert_version()
        if self._input_identity() != self.journal.data.get("inputs"):
            raise LocalReleaseError("local-release-gate-inputs-changed")

    def _canary_inputs_match(self):
        expected = self.journal.data.get("canary_inputs")
        return (
            expected is not None and expected == self._target_canary_identity()
        )

    def _verify_canary_inputs(self):
        data = self.journal.data
        legacy = data["proofs"].get(CANARY, {}).get("legacy_combined")
        if not self._canary_inputs_match() and not (
            legacy and data.get("delivery") is not None
        ):
            raise LocalReleaseError("local-release-canary-inputs-changed")

    def _ensure_preflight(self):
        data = self.journal.data
        if self.default_runner and not self._checked_test_environment:
            self.failed_step = "preflight_tests"
            source = self._test_gate_options().get("source_root", self.root)
            ensure_test_environment(source, self.journal)
            check_locked_engine(source)
            self._checked_test_environment = True
        if data.get("preflight"):
            return
        if data.get("inputs") is None:
            self.failed_step = "validate_gate_inputs"
            data["inputs"] = self._input_identity()
            self.journal.save()
        self._run_verified_gate(PREFLIGHT)
        data.update(preflight=True, logs=self.test_log_paths)
        self.journal.save()

    def _refresh_inputs(self):
        data = self.journal.data
        self._assert_resume_source()
        if "start mcp" in data["done"] and "legacy_inputs" in data:
            if not _canary_matches({"endpoint": self.canary_endpoint}, data):
                raise LocalReleaseError("local-release-resume-journal-invalid")
            self._reconcile_legacy_source()
            return
        current = self._input_identity()
        legacy_changed = self._legacy_proofs(current)
        changed, rebuild = _gate_changes(data, current, legacy_changed)
        invalid = self._invalid_gate_proofs(current)
        if data.get("delivery") is not None:
            self._check_claimed_inputs(changed or invalid)
            return
        if data.get("canary") and (
            changed
            and CANARY not in data["done"]
            or not self._canary_inputs_match()
        ):
            invalid.add(CANARY)
        self._check_resume_head(allow_fix=changed)
        if COPY in data.get("targets", {}) and (
            changed or COPY in data["done"]
        ):
            verify_recorded_targets(self, COPY)
        if changed:
            self._accept_input_fix()
        if rebuild:
            invalid.update(PHASES[PHASES.index(STATIC) :])
            invalid.add(PREFLIGHT)
        if (
            changed
            or invalid
            or self._phase_source() != data.get("accepted_source_sha")
        ):
            self._invalidate(invalid)
            data.update(
                inputs=current, accepted_source_sha=self._phase_source()
            )
        self.journal.save()

    def _reconcile_legacy_source(self):
        if self.head is None:
            raise LocalReleaseError("local-release-resume-head-changed")
        self._check_resume_head()

    def _check_claimed_inputs(self, invalid):
        if invalid:
            raise LocalReleaseError("local-release-gate-inputs-changed")
        self._check_resume_head()
        if "start mcp" not in self.journal.data["done"]:
            self._verify_canary_inputs()
        self.journal.save()

    def _accept_input_fix(self):
        data = self.journal.data
        self._validate_inputs("validate inputs")
        if (
            data.get("port") is not None
            and data["port"] != self.production_port
        ):
            raise LocalReleaseError("local-release-resume-port-changed")
        self.head = self._checkpoint_refreshed_inputs()
        data.update(head=self.head, working=None, checkpoint=None)
