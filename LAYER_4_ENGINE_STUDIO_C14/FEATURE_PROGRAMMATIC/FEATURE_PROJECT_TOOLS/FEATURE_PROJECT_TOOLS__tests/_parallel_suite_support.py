"""Fixtures and worker callbacks for bounded parallel suite tests."""

from pathlib import Path
import threading
import time

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests \
    import test_full_test_suite as fixtures  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import APP

full = fixtures.full


class ParallelSuiteSupport:
    def _ordinary_modules(self, count: int) -> list[Path]:
        return [
            self.case.file(
                "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_"
                "PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/test_unit_"
                f"{number}.py"
            )
            for number in range(count)
        ]

    def _docker_modules(self, count: int) -> list[Path]:
        return [
            self.case.file(
                str(APP / f"FEATURE_MCP__tests/test_{number}_docker_e2e.py")
            )
            for number in range(count)
        ]

    def _long_host_modules(self) -> list[Path]:
        return [
            self.case.file(str(full.MCP_TESTS / name))
            for name in (
                "test_selected_subject_apply.py",
                "test_subject_publication_confirmation.py",
                "test_subject_publication_gateway.py",
            )
        ]

    def _assert_success_output(self, modules: list[Path]) -> None:
        for module in modules:
            relative = module.relative_to(self.case.root)
            self.assertIn(
                f"Test module FINISH: {relative}\n"
                f"output:{module.name}\n"
                f"Module time: {relative}: 0.250s\n",
                self.case.output.getvalue(),
            )
            self.assertIn(
                f"errors:{module.name}\n", self.case.errors.getvalue()
            )
        self.assertIn(
            "Modules: 12; tests run: 12; skipped: 0; failed modules: 0",
            self.case.output.getvalue(),
        )

    def _interrupt_when_queued(
        self, pending, ready, release, canceled, watchers
    ):
        self.assertTrue(ready.wait(5))
        queued = [future for future in pending if not future.running()]
        queued_modules = [pending[future] for future in queued]
        self.assertEqual(6, len(queued))
        self.assertEqual(
            4,
            sum(
                not full._docker_module(self.case.root, module)
                for module in queued_modules
            ),
        )
        self.assertEqual(
            2,
            sum(
                full._docker_module(self.case.root, module)
                for module in queued_modules
            ),
        )

        def release_after_cancellation():
            deadline = time.monotonic() + 3
            while (
                not all(future.cancelled() for future in queued)
                and time.monotonic() < deadline
            ):
                time.sleep(0.01)
            if all(future.cancelled() for future in queued):
                canceled.set()
            release.set()

        watcher = threading.Thread(target=release_after_cancellation)
        watchers.append(watcher)
        watcher.start()
        raise KeyboardInterrupt

    def _parallel_worker(self, active, peak, lock, ready, release):
        def execute(root, module, environment):
            lane = (
                "docker" if full._docker_module(root, module) else "ordinary"
            )
            print(f"Test module START: {module.relative_to(root)}", flush=True)
            with lock:
                active[lane] += 1
                peak[lane] = max(peak[lane], active[lane])
                if sum(active.values()) == 4:
                    ready.set()
            self.assertTrue(release.wait(5))
            with lock:
                active[lane] -= 1
            self.assertEqual("one-image", environment["ANECHOIC_IMAGE"])
            return (
                True,
                1,
                0,
                f"output:{module.name}\n",
                f"errors:{module.name}\n",
                0.25,
                None,
            )

        return execute

    def _critical_worker(
        self,
        calls,
        critical,
        critical_started,
        critical_release,
        critical_done,
    ):
        def execute(_root, module, _environment):
            print(
                f"Test module START: {module.relative_to(self.case.root)}",
                flush=True,
            )
            calls.append(module)
            if module == critical:
                critical_started.set()
                self.assertTrue(critical_release.wait(5))
                critical_done.set()
                return (
                    False,
                    1,
                    0,
                    "critical-output\n",
                    "critical-error\n",
                    0.0,
                    "critical failed",
                )
            return True, 1, 0, "", "", 0.0, None

        return execute

    def _interrupt_worker(self, started, lock, ready, release):
        def execute(_root, module, _environment):
            with lock:
                started.append(module)
                if len(started) == 4:
                    ready.set()
            self.assertTrue(release.wait(10))
            return True, 1, 0, "", "", 0.0, None

        return execute
