"""Check Rust event supervision and the C45 source-event boundary."""

import json
import os
import select
import subprocess
from contextlib import contextmanager
from pathlib import Path
from queue import Queue
import sys
from tempfile import TemporaryDirectory
from threading import Event, RLock
from unittest import TestCase, skipUnless
from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client as kernel_module,
    rust_events as rust_module,
)

KernelClient = kernel_module.KernelClient
WorkbenchUnavailableError = kernel_module.WorkbenchUnavailableError
_send_events = kernel_module._send_events
RustEvents = rust_module.RustEvents
_decode = rust_module._decode
relay_rust_events = rust_module.relay_rust_events


class RustEventRelayTest(TestCase):
    def test_python_capture_finds_watcher_on_path_and_fails_if_absent(self):
        selection = Mock(
            root=Path("/project"), control_relative=Path("control")
        )
        with (
            patch.dict(
                os.environ,
                {"ANECHOIC_ATOM_INGEST": "python", "PATH": "/bin"},
                clear=True,
            ),
            patch.object(
                rust_module.shutil,
                "which",
                return_value="/bin/anechoic-atom-ingest",
            ) as find,
            patch.object(RustEvents, "_start"),
        ):
            watcher = RustEvents(selection)
            self.assertEqual(watcher.executable, "/bin/anechoic-atom-ingest")
            find.assert_called_once_with("anechoic-atom-ingest")
        with patch.dict(
            os.environ,
            {"ANECHOIC_ATOM_INGEST": "python", "PATH": ""},
            clear=True,
        ):
            with self.assertRaisesRegex(
                RuntimeError, "event source is unavailable"
            ):
                RustEvents(selection)

    def test_provenance_waits_for_covered_accepted_reconciliation(self):
        watcher = RustEvents.__new__(RustEvents)
        watcher.root, watcher.control = Path("/project"), Path("control")
        watcher.process = Mock(pid=123)
        watcher.process.poll.return_value = None

        def payload(coverage):
            return json.dumps(
                {
                    "project": "/project",
                    "changes": [],
                    "reconcile": True,
                    "watch_backend": "poll",
                    "coverage": coverage,
                }
            ).encode()

        send = Mock(return_value=True)
        with patch.object(rust_module, "_mark_watcher") as mark:
            self.assertFalse(
                watcher._accept(payload(False), None, None, send, False)
            )
            mark.assert_not_called()
            send.return_value = False
            with self.assertRaises(OSError):
                watcher._accept(payload(True), None, None, send, False)
            mark.assert_not_called()
            send.return_value = True
            self.assertTrue(
                watcher._accept(payload(True), None, None, send, False)
            )
            mark.assert_called_once_with("poll", 123)

    def test_kernel_lifecycle_registers_before_open_and_closes_watcher(self):
        order = []
        selection = Mock(structure_snapshot=None, parameters={})
        binding = Mock(selection=selection, realization_options=None)
        stopped = Event()
        native = Mock()
        rust = Mock()
        project_thread, rust_thread = Mock(), Mock()
        native.close.side_effect = lambda: order.append("close watcher")
        rust_thread.join.side_effect = lambda: order.append("join Rust relay")

        @contextmanager
        def binding_context(_args):
            yield binding, object(), object()

        @contextmanager
        def open_context(*_args):
            order.append("open")
            yield object()
            order.append("close kernel")

        def register(_selection):
            order.append("register")
            return rust

        with patch.multiple(
            kernel_module,
            _kernel_binding=binding_context,
            _open_kernel=open_context,
            watch_project=Mock(return_value=native),
            RustEvents=register,
            journal_storage=Mock(return_value="none"),
            relay_source_events=Mock(return_value=(stopped, project_thread)),
            relay_rust_events=Mock(return_value=rust_thread),
        ):
            with kernel_module.kernel_client(object()):
                self.assertEqual(order, ["register", "open"])
                self.assertFalse(stopped.is_set())
        self.assertTrue(stopped.is_set())
        native.close.assert_called_once()
        rust.close.assert_called_once()
        project_thread.join.assert_called_once()
        rust_thread.join.assert_called_once()
        self.assertLess(
            order.index("join Rust relay"), order.index("close kernel")
        )

    @skipUnless(
        os.environ.get("ANECHOIC_TEST_RUST_EVENT_SOURCE")
        and sys.platform == "darwin",
        "Rust host poll source not supplied",
    )
    def test_poll_fence_waits_for_startup_and_preserves_intervening_edit(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            control = root / "control"
            control.mkdir()
            source = control / "AN-T-1.md"
            source.write_text("before")
            with subprocess.Popen(
                [
                    os.environ["ANECHOIC_TEST_RUST_EVENT_SOURCE"],
                    "--event-source",
                    str(root),
                    "control",
                    "--startup-fence",
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
            ) as process:
                try:
                    self.assertFalse(
                        select.select([process.stdout], [], [], 2.5)[0]
                    )
                    source.write_text("during startup")
                    self.assertFalse(
                        select.select([process.stdout], [], [], 1.5)[0]
                    )
                    process.stdin.write(b"\n")
                    process.stdin.flush()
                    self.assertTrue(
                        select.select([process.stdout], [], [], 5)[0]
                    )
                    initial = json.loads(process.stdout.readline())
                    self.assertTrue(initial["coverage"])
                    self.assertTrue(initial["reconcile"])
                    self.assertTrue(
                        any(
                            event["paths"] == ["control/AN-T-1.md"]
                            for event in initial["changes"]
                        )
                    )
                finally:
                    process.terminate()
                    process.wait(timeout=5)

    @skipUnless(
        os.environ.get("ANECHOIC_TEST_RUST_EVENT_SOURCE"),
        "Rust binary not supplied",
    )
    def test_real_rust_events_reach_c45_and_restart_reconciles(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "control").mkdir()
            selection = Mock(
                root=root,
                control_relative=Path("control"),
                manifest_path=root / "manifest.md",
            )
            client = KernelClient.__new__(KernelClient)
            client._process = Mock()
            client._process.poll.return_value = None
            client._interface_lock = RLock()
            client._pending_atom_events = {}
            client._current_selection = None
            client._admitted = selection
            client.complete_startup_archive = Mock()
            captures = Queue()

            def capture(batch, *, full=False):
                current = root / "control" / "AN-T-2.md"
                captures.put(
                    (
                        batch,
                        full,
                        current.read_text() if current.exists() else None,
                    )
                )

            client._publish_watched_atoms = capture
            stopped = Event()
            with patch.dict(
                os.environ,
                {
                    "ANECHOIC_ATOM_INGEST": "python",
                    "ANECHOIC_ATOM_WATCHER": os.environ[
                        "ANECHOIC_TEST_RUST_EVENT_SOURCE"
                    ],
                },
            ):
                watcher = RustEvents(selection)
                initial_process = watcher.process
                initial_process.kill()
                initial_process.wait(timeout=5)
                thread = relay_rust_events(
                    client, watcher, stopped, _send_events
                )
                try:
                    self.assertEqual(captures.get(timeout=5), ([], True, None))
                    self.assertNotEqual(
                        watcher.process.pid, initial_process.pid
                    )
                    source = root / "control" / "AN-T-1.md"
                    source.write_text("first")
                    batch, full, _ = captures.get(timeout=6)
                    if sys.platform == "darwin":
                        self.assertFalse(full)
                    self.assertTrue(
                        any(
                            row["new_path"] == "control/AN-T-1.md"
                            for row in batch
                        )
                    )
                    source.rename(source.with_name("AN-T-2.md"))
                    batch, full, _ = captures.get(timeout=6)
                    if sys.platform == "darwin":
                        self.assertFalse(full)
                    self.assertTrue(
                        any(
                            row["operation"] == "rename"
                            and row["old_path"] == "control/AN-T-1.md"
                            and row["new_path"] == "control/AN-T-2.md"
                            for row in batch
                        )
                    )
                    watcher.process.kill()
                    source.with_name("AN-T-2.md").write_text("during restart")
                    self.assertEqual(
                        captures.get(timeout=6), ([], True, "during restart")
                    )
                finally:
                    stopped.set()
                    thread.join(timeout=7)
                    watcher.close()
                self.assertFalse(thread.is_alive())

    def test_protocol_rejects_cross_project_paths_and_keeps_rename_order(self):
        root = Path("/project")
        control = Path("control")
        raw = json.dumps(
            {
                "project": str(root),
                "reconcile": True,
                "watch_backend": "poll",
                "coverage": True,
                "changes": [
                    {
                        "kind": "rename_both",
                        "paths": ["control/a", "control/d/b"],
                    }
                ],
            }
        ).encode()
        self.assertEqual(
            _decode(raw, root, control),
            (
                [
                    {
                        "operation": "move",
                        "old_path": "control/a",
                        "new_path": "control/d/b",
                    }
                ],
                True,
                "poll",
                True,
            ),
        )
        for path in (
            "../outside",
            "/outside",
            "another/file",
            "control/../outside",
        ):
            value = {
                "project": str(root),
                "reconcile": False,
                "watch_backend": "poll",
                "coverage": True,
                "changes": [{"kind": "create", "paths": [path]}],
            }
            with self.assertRaises(ValueError):
                _decode(json.dumps(value).encode(), root, control)

    def test_real_subprocess_restart_relays_and_has_no_write_grant(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "control").mkdir()
            executable = root / "event-source"
            evidence = root / "environment"
            executable.write_text(
                f"#!{sys.executable}\n"
                "import json, os, sys, time\n"
                'assert sys.argv[-1] == "--startup-fence"\n'
                "assert sys.stdin.buffer.read(1) == b'\\n'\n"
                f'open({str(evidence)!r}, "w").write(str(os.getenv("ANECHOIC_KERNEL_WRITE_GRANT")))\n'
                'print(json.dumps({"project":sys.argv[2],"reconcile":True,"coverage":True,"watch_backend":"poll","changes":[]} ), flush=True)\n'
                'print(json.dumps({"project":sys.argv[2],"reconcile":False,"coverage":True,"watch_backend":"poll","changes":[{"kind":"rename_both","paths":["control/a","control/b"]}]}), flush=True)\n'
                "time.sleep(60)\n"
            )
            executable.chmod(0o755)
            selection = Mock(root=root, control_relative=Path("control"))
            received = Queue()
            client = Mock(
                available=True,
                source_events=lambda batch, **kw: received.put((batch, kw)),
            )
            stopped = Event()
            with patch.dict(
                os.environ,
                {
                    "ANECHOIC_ATOM_INGEST": str(executable),
                    "ANECHOIC_KERNEL_WRITE_GRANT": "secret",
                },
            ):
                watcher = RustEvents(selection)
                thread = relay_rust_events(
                    client, watcher, stopped, _send_events
                )
                try:
                    self.assertEqual(
                        received.get(timeout=5),
                        ([], {"atom_source": True, "reconcile": True}),
                    )
                    batch, options = received.get(timeout=5)
                    self.assertEqual(
                        batch,
                        [
                            {
                                "operation": "rename",
                                "old_path": "control/a",
                                "new_path": "control/b",
                            }
                        ],
                    )
                    self.assertEqual(
                        options, {"atom_source": True, "reconcile": False}
                    )
                    self.assertEqual(evidence.read_text(), "None")
                    watcher.process.kill()
                    self.assertEqual(
                        received.get(timeout=5),
                        ([], {"atom_source": True, "reconcile": True}),
                    )
                finally:
                    stopped.set()
                    thread.join(timeout=7)
                    watcher.close()
                self.assertFalse(thread.is_alive())

    def test_c45_reconciliation_retries_and_project_events_keep_graph(self):
        client = KernelClient.__new__(KernelClient)
        client._interface_lock = RLock()
        client._pending_atom_events = {}
        client._current_selection = None
        client.complete_startup_archive = Mock()
        client._admitted = Mock(
            root=Path("/project"),
            control_relative=Path("control"),
            manifest_path=Path("/project/manifest.md"),
        )
        client._publish_watched_atoms = Mock(
            side_effect=[RuntimeError("unavailable"), None]
        )
        client._publish_watched_graph = Mock()
        client.write_request = Mock()
        with self.assertRaises(WorkbenchUnavailableError):
            client.source_events([], atom_source=True, reconcile=True)
        client.source_events([], atom_source=True, reconcile=True)
        self.assertEqual(
            client._publish_watched_atoms.call_args.kwargs, {"full": True}
        )
        event = {
            "operation": "update",
            "old_path": None,
            "new_path": "control/a.md",
        }
        client._publish_watched_atoms.side_effect = [
            RuntimeError("race"),
            None,
        ]
        with self.assertRaises(WorkbenchUnavailableError):
            client.source_events([event], atom_source=True)
        client.source_events([event], atom_source=True)
        self.assertEqual(
            client._publish_watched_atoms.call_args.args, ([event],)
        )
        self.assertEqual(client._publish_watched_atoms.call_args.kwargs, {})
        client._publish_watched_atoms.reset_mock()
        client.source_events([event])
        self.assertEqual(client.complete_startup_archive.call_count, 3)
        client._publish_watched_graph.assert_called_once_with([event])
        self.assertEqual(client._publish_watched_atoms.call_count, 0)
