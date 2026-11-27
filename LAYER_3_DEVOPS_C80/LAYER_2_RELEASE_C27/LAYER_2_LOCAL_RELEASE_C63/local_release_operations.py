"""Set up a release and run its package and completion operations."""

from pathlib import Path
import sys
import tempfile
from typing import Any

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _cleanup_staging,
    _new_staging_directory,
    _target,
)

from . import local_release_package_phases as package_phases
from . import local_release_reports as reports
from .local_release_recovery import FAST_LIMIT_SECONDS, FAST_TARGET_SECONDS
from .local_release_state import failure_evidence, release_evidence
from .release_support import (
    _DEFAULT_PRODUCT,
    _failed_test_output as _support_failed_test_output,
    _read_version,
)


_TEST_GATES = {
    "preflight tests": "preflight",
    "static tests": "static",
    "functional tests": "functional",
    "verify candidate image": "image-tests",
    "verify candidate canary": "canary",
}


def _failed_test_output(
    root: Path, run_id: str, result: Any, *, log_path: str | None = None
) -> str:
    return _support_failed_test_output(
        root,
        run_id,
        result,
        log_path=log_path,
        named_temporary_file=tempfile.NamedTemporaryFile,
    )


class LocalReleaseOperations:
    def __init__(
        self,
        project_root,
        run_id,
        runner,
        test_modules,
        image_mode,
        *,
        resume=False,
        functional_suite=None,
        started_at=None,
    ):
        self.project_root = project_root
        self.run_id = run_id
        self.runner = runner
        self.test_modules = test_modules
        self.requested_image_mode, self.image_mode = (
            image_mode,
            image_mode if image_mode is not None else "refresh",
        )
        self.resume = resume
        self.release_started_at = started_at
        self._checked_test_environment = False
        self.requested_functional_suite = functional_suite
        self.journal = None
        self._setup_options()
        self._setup_state()

    def _product_path(self):
        return _target(self.root, Path(_DEFAULT_PRODUCT), label="product-root")

    def _setup_state(self):
        self.package = self.prepared_product = self.staging = None
        self.package_identity, self.product_identity, self.readiness = (
            {},
            {},
            {},
        )
        self.candidate_image = self.candidate_fingerprint = (
            self.production_port
        ) = None
        self.runtime = _target(
            self.root,
            Path(".anechoic_runtime/simple_local_release/package"),
            label="simple-runtime",
        )
        if self.product == self.installed:
            raise LocalReleaseError("local-release-target-invalid")
        self.failed_step = "validate_inputs"
        self.endpoint = self.canary_endpoint = self.receipt_path = (
            self.test_log_path
        ) = None
        self.test_log_paths: dict[str, str] = {}
        self.cleanup_note = (
            "No proven superseded Project-owned image identity was available; "
            "none was removed."
        )
        self.cleanup_pending, self.cleanup = False, None
        self.test_scope, self.test_selection = (
            "static and functional",
            "configured required tests",
        )
        self.selected_test_modules = None

    def _validate_inputs(self, phase):
        self.failed_step = "validate_inputs"
        self.production_port = package_phases.validate_inputs(
            self.root,
            self.selection,
            self.product,
            self.installed,
            self.runtime,
        )
        if self._source_binding() is None:
            self.failed_step = "bump_candidate_version"
            _read_version(self.root)

    def _copy_sources(self):
        self.failed_step = "copy_active_sources"
        package_phases.copy_sources(
            self.root, self.selection, self.run_id, self.product
        )

    def _copy_product(self):
        self.failed_step = "copy_product_to_installed_framework"
        package_phases.copy_product(
            self.root,
            self.selection,
            self.installation_lock,
            self.package,
            self.package_identity,
            self.prepared_product,
            self.product_identity,
            self.installed,
        )

    def _build_package(self):
        self.failed_step = "build_package"
        self.staging = _new_staging_directory(self.root, f"{self.run_id}-")
        self.journal.data["staging"] = self.staging.relative_to(
            self.root
        ).as_posix()
        self.journal.save()
        (
            self.prepared_product,
            self.product_identity,
            self.package,
            self.package_identity,
        ) = package_phases.build_package(
            self.root, self.selection, self.product, self.staging
        )

    def _prepare_image(self):
        self.failed_step = "prepare_candidate_image"
        self.manager, self.candidate_image, self.candidate_fingerprint = (
            package_phases.prepare_image(
                self.root,
                self.selection,
                self.staging,
                self.package,
                self.package_identity,
                self.prepared_product,
                self.product_identity,
                self.cleanup_runner,
                provenance=self._image_provenance(),
            )
        )

    def _install_runtime(self):
        self.failed_step = "install_project_runtime"
        package_phases.install_runtime(
            self.root,
            self.package,
            self.package_identity,
            self.runtime,
            self.candidate_image,
            self.candidate_fingerprint,
        )

    def _receipt_evidence(self):
        elapsed = self._release_seconds()
        return release_evidence(self) | {
            "functional_suite": self.functional_suite,
            "ready_seconds": elapsed,
            "fast_target_met": elapsed <= FAST_TARGET_SECONDS
            if elapsed is not None and self.functional_suite == "fast"
            else None,
            "fast_limit_met": elapsed <= FAST_LIMIT_SECONDS
            if elapsed is not None and self.functional_suite == "fast"
            else None,
        }

    def run(self):
        try:
            recorded = self._execute()
            if recorded is not None:
                return recorded
            result = self._completed_result()
            self.journal.data["result"] = result
            self.journal.save()
            if not self.cleanup_pending:
                _cleanup_staging(self.root, self.staging)
            return result
        except (Exception, KeyboardInterrupt) as error:
            return self._failure_result(error)
        finally:
            self.installation_lock.close()

    def _failure_result(self, error):
        if self.failed_step == "installation_lock":
            print(
                f"Local release installation lock failed: {error}",
                file=sys.stderr,
                flush=True,
            )
        if self.journal is not None:
            self.journal.record_failure(
                self.failed_step, error, self.test_log_paths
            )
        staging_note = reports.retained_staging_note(self.staging, self.root)
        report_path = reports.write_failure(
            self.root,
            self.run_id,
            self.failed_step,
            self.image_mode,
            self.test_scope,
            self.test_selection,
            error,
            self.test_log_paths,
            self.endpoint,
            self.cleanup_note,
            self.cleanup,
            staging_note,
        )
        return {
            "outcome": "failed",
            "failed_step": self.failed_step,
            "report_path": report_path,
            "error_type": type(error).__name__,
            "error": str(error)[:8500],
            "test_log_path": self.test_log_path,
            "test_log_paths": self.test_log_paths,
            "endpoint": self.endpoint,
            "canary_endpoint": self.canary_endpoint,
            "test_scope": self.test_scope,
            "test_modules": self.selected_test_modules,
            "image_mode": self.image_mode,
            **failure_evidence(self.journal, error, self.production_port),
        }

    def _phase(self, phase):
        if phase == "validate inputs":
            self._validate_inputs(phase)
        elif phase == "bump candidate version":
            self._bump_version()
        elif phase in _TEST_GATES:
            self._run_tests(phase)
        elif phase == "copy active sources":
            self._copy_sources()
        elif phase == "copy product to installed framework":
            self._copy_product()
        elif phase == "build package":
            self._build_package()
        elif phase == "prepare candidate image":
            self._prepare_image()
        elif phase == "install project runtime":
            self._install_runtime()
        else:
            self._start_mcp()

    def _test_gate_options(self):
        return {}

    def _promote_candidate(self):
        if self.journal.data.get("production_tagged"):
            return True
        self.failed_step = "promote_candidate_image"
        try:
            self.manager.mark_production_image(self.candidate_image)
        except RuntimeError, OSError:
            self.cleanup_pending = True
            self.cleanup_note += (
                "\nProduction image tag failed. Cleanup deferred."
            )
            return False
        self.journal.data["production_tagged"] = True
        self.journal.save()
        return True
