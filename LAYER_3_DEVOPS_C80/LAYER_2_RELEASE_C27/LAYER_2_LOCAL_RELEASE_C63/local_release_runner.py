"""Ordered phases for the direct local Release."""

from __future__ import annotations

import subprocess
import sys as sys
import tempfile
from contextlib import ExitStack
from functools import partial
from pathlib import Path

from .release_cleanup import (
    cleanup_obsolete_images,
    cleanup_stopped_containers,
)
from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    image_labels,
)
from .release_cleanup_images import record_ready_images
from .release_cleanup_tmp import prune_temporary_files
from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    find_release_container,
    reconcile_release_container,
    start_container,
    verify_release_container,
)
from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    read_release_selection,
)
from .local_release_gates import GateRun, run_gate
from .local_release_recovery import (
    ResumableRelease,
)
from .local_release_operations import (
    LocalReleaseOperations,
    _failed_test_output,
    _TEST_GATES,
)
from .local_release_previous import previous_container
from . import local_release_reports as reports
from .local_release_test_process import run_logged_test_process
from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _RUN_ID,
    _project_path,
    _root,
    _target,
    _verify_package,
)
from .release_support import (
    _launcher_image,
)


class LocalReleaseRun(LocalReleaseOperations, ResumableRelease):
    def _setup_options(self):
        if not isinstance(self.run_id, str) or not _RUN_ID.fullmatch(
            self.run_id
        ):
            raise LocalReleaseError("local-release-run-id-invalid")
        if self.image_mode not in ("refresh", "existing"):
            raise LocalReleaseError("local-release-image-mode-invalid")
        if self.test_modules is not None and (
            not isinstance(self.test_modules, tuple)
        ):
            raise LocalReleaseError("local-release-test-modules-invalid")
        if self.test_modules == ():
            raise LocalReleaseError("local-release-test-modules-empty")
        if self.test_modules is not None and any(
            (not isinstance(module, str) for module in self.test_modules)
        ):
            raise LocalReleaseError("local-release-test-modules-invalid")
        self.root = _root(self.project_root)
        self.installation_lock = ExitStack()
        try:
            self.selection = read_release_selection(self.root)
        except ValueError as error:
            raise LocalReleaseError(
                "local-release-project-selection-invalid"
            ) from error
        self.cleanup_runner = self.runner
        self.default_runner = self.runner is None
        if self.runner is None:
            self.runner = lambda argv, cwd: subprocess.run(
                argv, cwd=cwd, text=True, capture_output=True, check=False
            )
        self.product = self._product_path()
        self.installed = _target(
            self.root,
            self.selection.control_relative / "000_ANECHOIC_framework",
            label="installed-root",
        )

    def _run_tests(self, phase):
        self.failed_step = phase.replace(" ", "_")
        suite_phase = _TEST_GATES[phase]
        log_phase = "image" if suite_phase == "image-tests" else suite_phase
        options = self._test_gate_options()
        options["functional_fast"] = self.functional_suite == "fast"
        if suite_phase == "canary" and self.canary_endpoint is not None:
            _verify_package(self.package, self.package_identity)
            if "image" in self.test_log_paths:
                self.test_log_paths.setdefault(
                    "canary", self.test_log_paths["image"]
                )
            self.test_log_path = self.test_log_paths.get("canary")
            return
        try:
            gate = GateRun(
                root=self.root,
                run_id=self.run_id,
                runner=None if self.default_runner else self.runner,
                log_paths=self.test_log_paths,
                verify=_verify_package,
                target=_target,
                named_file=tempfile.NamedTemporaryFile,
                logged_process=partial(
                    run_logged_test_process,
                    lock_fd=self.lock_fd,
                    check_abort=self.journal.check_abort,
                ),
                failed_output=_failed_test_output,
                record_logs=self.journal.record_logs,
            )
            observed_endpoint = run_gate(
                gate,
                suite_phase,
                self.candidate_image,
                self.package,
                self.package_identity,
                self.selection,
                **options,
            )
        finally:
            self.test_log_path = self.test_log_paths.get(log_phase)
        if observed_endpoint is not None and self.canary_endpoint is None:
            self.canary_endpoint = observed_endpoint
        return observed_endpoint

    def _observe_launcher_image(self):
        return _launcher_image(self.selection)

    def _start_mcp(self):
        self.failed_step = "start_mcp"
        existing = self._find_running() if self.resume else None
        if existing is not None:
            existing = reconcile_release_container(
                self.root,
                self.selection,
                self.candidate_image,
                self.candidate_fingerprint,
                self.production_port,
                existing,
                self.cleanup_runner,
                run_id=self.run_id,
            )
        self._prepare_cleanup()
        run_id = self.run_id
        if existing is None:
            existing, self.cleanup_note, self.cleanup_pending = (
                previous_container(
                    self.root,
                    self.selection,
                    self.prior_project,
                    self.candidate_image,
                    self.cleanup,
                    self.runner,
                    self.cleanup_runner,
                    image_labels,
                    self.cleanup_note,
                )
            )
            if existing is not None:
                run_id = None
                self.journal.data["adopted_container"] = existing
                self.journal.save()
        self.endpoint = start_container(
            self.root,
            self.selection,
            self.candidate_image,
            self.candidate_fingerprint,
            self.production_port,
            self.cleanup_runner,
            existing_container=existing,
            run_id=run_id,
            evidence=self.readiness,
        )

    def _prepare_cleanup(self):
        self.cleanup = cleanup_stopped_containers(
            self.root,
            self.selection.instance_id,
            self.selection.control_relative.as_posix(),
            self.candidate_image,
            self.candidate_fingerprint,
            self.cleanup_runner,
        )
        if self.prior_image is not None:
            self.cleanup.images.add(self.prior_image)

    def _find_running(self):
        return find_release_container(
            self.root, self.selection, self.run_id, self.runner
        )

    def _adopt_running(self):
        adopted = self.journal.data.get("adopted_container")
        existing = adopted or self._find_running()
        if existing is None:
            raise LocalReleaseError("local-release-resume-container-missing")
        endpoint = verify_release_container(
            self.root,
            self.selection,
            self.candidate_image,
            self.candidate_fingerprint,
            self.production_port,
            existing,
            self.cleanup_runner,
            run_id=None if adopted else self.run_id,
            evidence=self.readiness,
        )
        if endpoint != self.endpoint:
            raise LocalReleaseError("local-release-resume-endpoint-changed")

    def _after_start(self):
        if not self._promote_candidate():
            return reports.record_receipt(self)
        self.failed_step = "final"
        if self.cleanup is None:
            self._prepare_cleanup()
        cleanup_stopped_containers(
            self.root,
            self.selection.instance_id,
            self.selection.control_relative.as_posix(),
            self.candidate_image,
            self.candidate_fingerprint,
            self.cleanup_runner,
            cleanup=self.cleanup,
        )
        self._cleanup_ready_images()
        try:
            self.manager.prune_build_cache()
        except OSError, RuntimeError:
            self.cleanup.pending = True
            self.cleanup.notes.append("Docker build cache cleanup failed.")
        if (
            self.prior_image is not None
            and self.previous_image is None
            and (self.prior_image != self.candidate_image)
        ):
            self.cleanup.pending = True
            self.cleanup.notes.append(
                "Prior image retained: readiness evidence unavailable."
            )
        self._cleanup_temporary_files()
        self.cleanup_pending |= self.cleanup.pending
        self.cleanup_note = "\n".join([self.cleanup_note, *self.cleanup.notes])
        reports.record_receipt(self)

    def _cleanup_temporary_files(self):
        try:
            removed, blocked = prune_temporary_files(self.root)
            self.cleanup.notes.append(
                f"Removed {removed} temporary paths older than 48 hours."
            )
            if blocked:
                self.cleanup.pending = True
                self.cleanup.notes.append(
                    f"Temporary file cleanup blocked on {len(blocked)} paths. "
                    f"First error: {blocked[0]}"
                )
        except OSError, LocalReleaseError:
            self.cleanup.pending = True
            self.cleanup.notes.append("Temporary file cleanup failed.")

    def _cleanup_ready_images(self):
        try:
            history = _project_path(
                self.root,
                Path(
                    ".anechoic_runtime/simple_local_release/ready-images.json"
                ),
                label="simple-image-history",
            )
            previous_images = record_ready_images(
                history,
                self.selection.instance_id,
                self.candidate_image,
                self.prior_image,
            )
        except OSError, ValueError, LocalReleaseError:
            self.cleanup.pending = True
            self.cleanup.notes.append(
                "Image history unavailable. Retained existing images."
            )
        else:
            cleanup_obsolete_images(
                self.root,
                self.candidate_image,
                self.candidate_fingerprint,
                self.cleanup,
                self.cleanup_runner,
                previous_images=previous_images,
            )
