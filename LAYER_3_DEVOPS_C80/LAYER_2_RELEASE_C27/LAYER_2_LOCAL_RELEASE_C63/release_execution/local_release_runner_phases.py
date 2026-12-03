"""Execute Local Release package and gate phases."""

from concurrent.futures import ThreadPoolExecutor
import sys
from time import monotonic

from . import local_release_runner as r
from ..local_release_progress import BUILD, COPY, DEV_CANARY, IMAGE, STATIC


class RunnerPhases:
    def _phase_output(self, phase):
        if phase == "validate inputs":
            return {"port": self.production_port}
        if phase == BUILD:
            return {
                "package_identity": self.package_identity,
                "product_identity": self.product_identity,
                "build_source_sha": self._phase_source(),
            }
        if phase == IMAGE:
            return {
                "image_id": self.candidate_image,
                "fingerprint": self.candidate_fingerprint,
                "image_timings": getattr(self.manager, "build_timings", {}),
            }
        if phase == "start mcp":
            return {
                "endpoint": self.endpoint,
                "evidence": self._receipt_evidence(),
            }
        return {"logs": self.test_log_paths, "canary": self.canary_endpoint}

    def _run_pending_phase(self, phase):
        done = self.journal.data["done"]
        if (
            phase == DEV_CANARY
            and STATIC in done
            and IMAGE not in done
            and self.default_runner
            and self._source_binding() is not None
        ):
            for step in (COPY, BUILD):
                if step not in done:
                    self._run_phase(step)
            self._build_during_dev_canary()
        else:
            self._run_phase(phase)

    def _build_during_dev_canary(self):
        self.failed_step = "prepare_candidate_image"
        self.journal.check_abort()
        self._verify_release_inputs()
        provenance = self._image_provenance()
        print(
            f"Local release phase START: {IMAGE} (background)",
            file=sys.stderr,
            flush=True,
        )
        with ThreadPoolExecutor(max_workers=1) as executor:
            build = executor.submit(self._build_image, provenance)
            try:
                self._run_phase(DEV_CANARY)
            except Exception:
                failed_step = self.failed_step
                try:
                    self._accept_background_image(build)
                except Exception as image_error:
                    print(
                        f"Background image preparation failed: {image_error}",
                        file=sys.stderr,
                        flush=True,
                    )
                finally:
                    self.failed_step = failed_step
                raise
            self._accept_background_image(build)

    def _accept_background_image(self, build):
        self.failed_step = "prepare_candidate_image"
        self.journal.begin(IMAGE)
        started = monotonic()
        self.manager, self.candidate_image, self.candidate_fingerprint = (
            build.result()
        )
        timings = getattr(self.manager, "build_timings", None)
        if timings is not None:
            timings["wait_after_dev_canary_seconds"] = round(
                monotonic() - started, 3
            )
            self.journal.data.setdefault("phase_seconds", {})[IMAGE] = timings[
                "prepare_seconds"
            ]
        self.journal.check_abort()
        self._verify_release_inputs()
        self.journal.finish(IMAGE, **self._phase_output(IMAGE))

    def _phase(self, phase):
        if phase == "validate inputs":
            self._validate_inputs(phase)
        elif phase == "bump candidate version":
            self._bump_version()
        elif phase in r._TEST_GATES:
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

    def _validate_inputs(self, phase):
        self.failed_step = "validate_inputs"
        self.production_port = r.package_phases.validate_inputs(
            self.root,
            self.selection,
            self.product,
            self.installed,
            self.runtime,
        )
        if self._source_binding() is None:
            self.failed_step = "bump_candidate_version"
            r._read_version(self.root)

    def _gate_options(self, phase, dev_target):
        options = self._test_gate_options()
        if dev_target is not None and self.default_runner:
            options["dev_canary_context"] = {
                "revision": self._phase_source(),
                "environment": self.journal.data["inputs"]["environment"],
                "target": dev_target,
                "production_source_sha": self.journal.production_source_sha(),
            }
        options["functional_fast"] = self.functional_suite == "fast"
        options["allow_combined_image"] = {
            "verify candidate image",
            "verify candidate canary",
        }.issubset(self.journal.test_gates)
        if phase == "verify candidate canary" and self.default_runner:
            proof = self.journal.data["proofs"].get("dev e2e canary", {})
            if report := proof.get("report_path"):
                options["dev_canary_report"] = self.root / report
        return options

    def _run_tests(self, phase, *, dev_target=None):
        self.failed_step = phase.replace(" ", "_")
        suite_phase = r._TEST_GATES[phase]
        log_phase = "image" if suite_phase == "image-tests" else suite_phase
        if suite_phase == "canary" and self.canary_endpoint is not None:
            r._verify_package(self.package, self.package_identity)
            if "image" in self.test_log_paths:
                self.test_log_paths.setdefault(
                    "canary", self.test_log_paths["image"]
                )
            self.test_log_path = self.test_log_paths.get("canary")
            return
        try:
            observed_endpoint = r.run_gate(
                self.root,
                suite_phase,
                self.candidate_image,
                self.package,
                self.package_identity,
                self.selection,
                self.run_id,
                None if self.default_runner else self.runner,
                self.test_log_paths,
                verify=r._verify_package,
                target=r._target,
                named_file=r.tempfile.NamedTemporaryFile,
                logged_process=r.partial(
                    r.run_logged_test_process,
                    lock_fd=self.lock_fd,
                    check_abort=self.journal.check_abort,
                ),
                failed_output=r._failed_test_output,
                record_logs=self.journal.record_logs,
                **self._gate_options(phase, dev_target),
            )
        finally:
            self.test_log_path = self.test_log_paths.get(log_phase)
        self.canary_endpoint = self.canary_endpoint or observed_endpoint
        return observed_endpoint

    def _test_gate_options(self):
        return {}

    def _copy_sources(self):
        self.failed_step = "copy_active_sources"
        r.package_phases.copy_sources(
            self.root, self.selection, self.run_id, self.product
        )

    def _copy_product(self):
        self.failed_step = "copy_product_to_installed_framework"
        r.package_phases.copy_product(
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
        self.staging = r._new_staging_directory(self.root, f"{self.run_id}-")
        self.journal.data["staging"] = self.staging.relative_to(
            self.root
        ).as_posix()
        self.journal.save()
        (
            self.prepared_product,
            self.product_identity,
            self.package,
            self.package_identity,
        ) = r.package_phases.build_package(
            self.root, self.selection, self.product, self.staging
        )

    def _prepare_image(self):
        self.failed_step = "prepare_candidate_image"
        self.manager, self.candidate_image, self.candidate_fingerprint = (
            self._build_image(self._image_provenance())
        )

    def _build_image(self, provenance):
        started = monotonic()
        result = r.package_phases.prepare_image(
            self.root,
            self.selection,
            self.staging,
            self.package,
            self.package_identity,
            self.prepared_product,
            self.product_identity,
            self.cleanup_runner,
            provenance=provenance,
            **(
                {"private_builder": self.private_builder}
                if self.private_builder is not None
                else {}
            ),
        )
        timings = getattr(result[0], "build_timings", None)
        if timings is not None:
            timings["prepare_seconds"] = round(monotonic() - started, 3)
        return result

    def _install_runtime(self):
        self.failed_step = "install_project_runtime"
        r.package_phases.install_runtime(
            self.root,
            self.package,
            self.package_identity,
            self.runtime,
            self.candidate_image,
            self.candidate_fingerprint,
        )
