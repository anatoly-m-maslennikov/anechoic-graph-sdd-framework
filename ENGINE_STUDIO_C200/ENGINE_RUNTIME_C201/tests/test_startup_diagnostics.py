"""A failing diagnostic sink cannot replace the startup outcome."""

from contextlib import redirect_stderr
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from ..startup_diagnostics import LOGGER, startup_step


class StartupDiagnosticsTests(TestCase):
    def test_sink_failure_keeps_startup_outcome_and_emits_safe_notice(self):
        stderr = StringIO()
        with (
            redirect_stderr(stderr),
            patch.object(
                LOGGER, "log", side_effect=OSError("private sink detail")
            ) as emit,
        ):
            with startup_step("start_project", "test-correlator"):
                result = object()
            primary = RuntimeError("private startup detail")
            with (
                self.assertRaises(RuntimeError) as failure,
                startup_step("start_project", "test-correlator"),
            ):
                raise primary
        self.assertIsNotNone(result)
        self.assertIs(failure.exception, primary)
        self.assertEqual(emit.call_count, 4)
        self.assertEqual(
            stderr.getvalue().splitlines(),
            ["C201 startup diagnostic emission failed"] * 4,
        )
