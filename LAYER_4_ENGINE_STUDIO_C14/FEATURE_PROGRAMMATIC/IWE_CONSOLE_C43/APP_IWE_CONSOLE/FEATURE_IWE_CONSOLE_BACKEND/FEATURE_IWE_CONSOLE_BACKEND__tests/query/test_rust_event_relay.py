"""Check Rust event supervision and the C45 source-event boundary."""

import json
import os
import select
import signal
import subprocess
from contextlib import contextmanager, suppress
from pathlib import Path
from queue import Queue
import sys
from tempfile import TemporaryDirectory
from threading import Event, RLock
from unittest import TestCase, skipUnless
from unittest.mock import Mock, patch
from uuid import UUID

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


def _write_finite_event_source(executable, evidence):
    executable.write_text(
        f"#!{sys.executable} -B\n"
        "import json, os, signal, sys\n"
        "from pathlib import Path\n"
        'assert sys.argv[-1] == "--startup-fence"\n'
        "assert sys.stdin.buffer.read(1) == b'\\n'\n"
        f"evidence = Path({str(evidence)!r})\n"
        "first = not evidence.exists()\n"
        'with evidence.open("a") as log:\n'
        '    print(os.getenv("ANECHOIC_KERNEL_WRITE_GRANT"), file=log)\n'
        'frame = {"project":sys.argv[2],"reconcile":True,"coverage":True,"watch_backend":"poll","changes":[]}\n'
        "print(json.dumps(frame), flush=True)\n"
        "if first:\n"
        '    frame.update(reconcile=False, changes=[{"kind":"rename_both","paths":["control/a","control/b"]}])\n'
        "    print(json.dumps(frame), flush=True)\n"
        "    os.kill(os.getpid(), signal.SIGKILL)\n"
    )
    executable.chmod(0o755)


def _run_finite_event_source(root, executable):
    received, exits = [], []
    stopped = Event()
    client = Mock(
        available=True,
        source_events=lambda batch, **kw: received.append((batch, kw)),
    )
    with patch.dict(
        os.environ,
        {
            "ANECHOIC_ATOM_INGEST": str(executable),
            "ANECHOIC_ATOM_WATCHER": str(executable),
            "ANECHOIC_KERNEL_WRITE_GRANT": "secret",
        },
    ):
        watcher = RustEvents(Mock(root=root, control_relative=Path("control")))
        _relay_through_second_exit(watcher, client, stopped, exits)
    return received, exits


def _relay_through_second_exit(watcher, client, stopped, exits):
    read, close = watcher._read, watcher.close

    def read_finite_source(*args):
        """Deliver EOF after the startup byte, including when that byte is missing."""
        watcher.process.stdin.close()
        read(*args)

    def reap():
        process = watcher.process
        if process is None:
            stopped.set()
            return
        try:
            with suppress(OSError):
                process.stdin.close()
            exits.append(process.wait())
        finally:
            if len(exits) >= 2:
                stopped.set()
            close()

    with (
        patch.object(watcher, "_read", side_effect=read_finite_source),
        patch.object(watcher, "close", side_effect=reap),
    ):
        thread = relay_rust_events(client, watcher, stopped, _send_events)
        thread.join()
    assert not thread.is_alive()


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
        watcher.extra = None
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
        client = Mock()
        formal = Mock()
        formal.start.side_effect = lambda: order.append("start formal")
        native.close.side_effect = lambda: order.append("close watcher")
        rust_thread.join.side_effect = lambda: order.append("join Rust relay")

        @contextmanager
        def binding_context(_args):
            yield binding, object(), object(), None

        @contextmanager
        def open_context(*_args, **_kwargs):
            order.append("open")
            yield client
            order.append("close kernel")

        def register(_selection):
            order.append("register")
            return rust

        with patch.multiple(
            kernel_module,
            _kernel_binding=binding_context,
            _open_kernel=open_context,
            RustEvents=register,
            FormalHost=Mock(return_value=formal),
            journal_storage=Mock(return_value="none"),
            relay_source_events=Mock(return_value=(stopped, project_thread)),
            relay_rust_events=Mock(return_value=rust_thread),
        ):
            with kernel_module.kernel_client(object()):
                self.assertEqual(order, ["register", "open", "start formal"])
                self.assertFalse(stopped.is_set())
        self.assertTrue(stopped.is_set())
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
                    process.kill()
                    process.wait()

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
                structure_snapshot=None,
            )
            client = KernelClient.__new__(KernelClient)
            client._process = Mock()
            client._process.poll.return_value = None
            client._interface_lock = RLock()
            client._pending_atom_events = {}
            client._rust_batch = None
            client._current_selection = None
            client._admitted = selection
            client.complete_startup_archive = Mock()
            client._publish_watched_graph = Mock()
            client.write_request = Mock()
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
                initial_process.wait()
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

    @skipUnless(
        os.environ.get("ANECHOIC_TEST_RUST_EVENT_SOURCE"),
        "Rust binary not supplied",
    )
    def test_real_poll_routes_source_rename_exclusions_and_recovery(self):
        from queue import Empty

        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for name in ("control", "src", "node_modules", ".anechoic_tmp"):
                (root / name).mkdir()
            snapshot = root / ".anechoic_tmp/structure.json"
            snapshot.write_text("one")
            selection = Mock(
                root=root,
                control_relative=Path("control"),
                manifest_path=root / "manifest.md",
                structure_snapshot=snapshot,
            )
            client = KernelClient.__new__(KernelClient)
            client._process = Mock()
            client._process.poll.return_value = None
            client._interface_lock = RLock()
            client._rust_batch = None
            client._current_selection = None
            client._admitted = selection
            client.complete_startup_archive = Mock()
            client.write_request = Mock()
            atoms, graphs = Queue(), Queue()
            client._reconcile_atom_events = lambda batch: atoms.put(batch)
            client._apply_atom_events = lambda batch: atoms.put(batch)
            client._publish_watched_graph = lambda batch, *, full=False: (
                graphs.put((batch, full))
            )
            stopped = Event()
            with patch.dict(
                os.environ,
                {
                    "ANECHOIC_ATOM_WATCHER": os.environ[
                        "ANECHOIC_TEST_RUST_EVENT_SOURCE"
                    ]
                },
            ):
                watcher = RustEvents(selection)
                thread = relay_rust_events(
                    client, watcher, stopped, _send_events
                )
                try:
                    self.assertEqual(atoms.get(timeout=8), [])
                    self.assertEqual(graphs.get(timeout=8), ([], True))
                    source = root / "src/a.py"
                    source.write_text("print(1)")
                    batch, full = graphs.get(timeout=8)
                    self.assertFalse(full)
                    self.assertTrue(
                        any(row["new_path"] == "src/a.py" for row in batch)
                    )
                    self.assertTrue(atoms.empty())
                    source.rename(root / "src/b.py")
                    batch, _ = graphs.get(timeout=8)
                    self.assertTrue(
                        any(
                            row["old_path"] == "src/a.py"
                            and row["new_path"] == "src/b.py"
                            for row in batch
                        )
                    )
                    (root / "node_modules/secret.py").write_text("secret")
                    with self.assertRaises(Empty):
                        graphs.get(timeout=2.5)
                    snapshot.write_text("two")
                    batch, _ = graphs.get(timeout=8)
                    self.assertTrue(
                        any(
                            row["new_path"] == ".anechoic_tmp/structure.json"
                            for row in batch
                        )
                    )
                    watcher.process.kill()
                    self.assertEqual(atoms.get(timeout=8), [])
                    self.assertEqual(graphs.get(timeout=8), ([], True))
                finally:
                    stopped.set()
                    thread.join(timeout=8)
                    watcher.close()
                self.assertFalse(thread.is_alive())

    @skipUnless(
        os.environ.get("ANECHOIC_TEST_RUST_EVENT_SOURCE"),
        "Rust binary not supplied",
    )
    def test_real_poll_covered_independent_paths_and_ambiguous_hardlinks(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "control").mkdir()
            (root / "src").mkdir()
            old = root / "src/old.py"
            old.write_text("old = 1\n")
            linked = root / "src/linked.py"
            linked.write_text("linked = 1\n")
            os.link(linked, root / "src/linked_alias.py")
            selection = Mock(
                root=root,
                control_relative=Path("control"),
                structure_snapshot=None,
            )
            received = Queue()
            client = Mock(
                available=True,
                source_events=lambda batch, **options: received.put(
                    (batch, options)
                ),
            )
            stopped = Event()
            with patch.dict(
                os.environ,
                {
                    "ANECHOIC_ATOM_WATCHER": os.environ[
                        "ANECHOIC_TEST_RUST_EVENT_SOURCE"
                    ]
                },
            ):
                watcher = RustEvents(selection)
                thread = relay_rust_events(
                    client, watcher, stopped, _send_events
                )
                try:
                    _, initial = received.get(timeout=8)
                    self.assertTrue(initial["coverage_lost"])
                    os.kill(watcher.process.pid, signal.SIGSTOP)
                    try:
                        (root / "src/new.py").write_text("new = 1\n")
                        old.unlink()
                    finally:
                        os.kill(watcher.process.pid, signal.SIGCONT)
                    batch, options = received.get(timeout=8)
                    paths = {
                        (row["old_path"], row["new_path"]) for row in batch
                    }
                    self.assertIn(("src/old.py", None), paths)
                    self.assertIn((None, "src/new.py"), paths)
                    self.assertFalse(options["reconcile"])
                    self.assertFalse(options["coverage_lost"])
                    linked.write_text("linked = 2\n")
                    batch, options = received.get(timeout=8)
                    self.assertTrue(options["reconcile"], batch)
                    self.assertTrue(options["coverage_lost"], batch)
                finally:
                    stopped.set()
                    thread.join(timeout=8)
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
                True,
            ),
        )
        for path in (
            "../outside",
            "/outside",
            "node_modules/file",
            ".env",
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

    def test_unpaired_rename_requires_full_coverage_recovery(self):
        raw = json.dumps(
            {
                "project": "/project",
                "reconcile": True,
                "coverage_lost": False,
                "watch_backend": "poll",
                "coverage": True,
                "changes": [{"kind": "rename_from", "paths": ["src/a.py"]}],
            }
        ).encode()
        batch, reconcile, _, _, lost = _decode(
            raw, Path("/project"), Path("control")
        )
        self.assertTrue(reconcile)
        self.assertTrue(lost)
        self.assertEqual(batch[0]["old_path"], "src/a.py")
        value = json.loads(raw)
        value["changes"] = []
        self.assertTrue(
            _decode(json.dumps(value), Path("/project"), Path("control"))[-1]
        )

    def test_real_subprocess_restart_relays_and_has_no_write_grant(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "control").mkdir()
            executable, evidence = root / "event-source", root / "environment"
            _write_finite_event_source(executable, evidence)
            received, exits = _run_finite_event_source(root, executable)
            self.assertEqual(
                evidence.read_text().splitlines(), ["None", "None"]
            )
        self.assertEqual(exits, [-signal.SIGKILL, 0])
        self._assert_restarted_event_order(received)

    def _assert_restarted_event_order(self, received):
        recovery = (
            [],
            {"atom_source": True, "reconcile": True, "coverage_lost": True},
        )
        self.assertEqual(len(received), 3)
        first, rename, restarted = received
        self.assertEqual(first, recovery)
        batch, options = rename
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
        batch_id = options.pop("watcher_batch_id")
        self.assertEqual(str(UUID(batch_id)), batch_id)
        self.assertEqual(
            options,
            {"atom_source": True, "reconcile": False, "coverage_lost": False},
        )
        self.assertEqual(restarted, recovery)

    def test_partition_keeps_rename_pairs_and_excludes_private_paths(self):
        selection = Mock(
            root=Path("/project"),
            control_relative=Path("control"),
            manifest_path=Path("/project/manifest.md"),
            structure_snapshot=Path("/project/.anechoic_tmp/structure.json"),
        )

        def event(old, new):
            return {"operation": "move", "old_path": old, "new_path": new}

        atom = event(None, "control/a.md")
        source = event(None, "src/a.py")
        crossed = event("control/a.md", "src/a.py")
        trace = event(None, "src/a.py.spec_trace.md")
        snapshot = event(None, ".anechoic_tmp/structure.json")
        manifest = event(None, "manifest.md")
        excluded = event(None, "node_modules/lib/a.py")
        secret = event(None, "src/.env.secret")
        batch = [
            atom,
            source,
            crossed,
            trace,
            snapshot,
            manifest,
            excluded,
            secret,
        ]
        atoms, realization = kernel_module.partition_source_events(
            selection, batch
        )
        self.assertEqual(atoms, [atom, crossed, manifest])
        self.assertEqual(
            realization, [source, crossed, trace, snapshot, manifest]
        )

    def test_graph_recovery_requests_full_capture_for_empty_batch(self):
        client = KernelClient.__new__(KernelClient)
        client.selection = Mock(instance_id="project-a")
        client._model_pin = ("one", "two", "three")
        client.write_request = Mock(
            return_value={"graph": {"operation": "prepare"}, "epoch": 7}
        )
        client._publish_capture = Mock()
        client._publish_watched_graph([], full=True)
        client.write_request.assert_called_once_with(
            "graph_basis", {"events": [], "full": True}
        )
        submission = client._publish_capture.call_args.args[1]
        self.assertTrue(submission.full)
        self.assertEqual(submission.events, [])

    def test_rust_dispatch_refusal_fences_old_delivery(self):
        client = KernelClient.__new__(KernelClient)
        client._interface_lock = RLock()
        client._rust_batch = None
        client._watcher_atom_attempt = None
        client._current_selection = None
        client._admitted = Mock(
            root=Path("/project"),
            control_relative=Path("control"),
            manifest_path=Path("/project/manifest.md"),
            structure_snapshot=None,
        )
        client.complete_startup_archive = Mock()
        client._query_owner = None
        client.write_request = Mock(
            side_effect=lambda operation, *args: (
                {"batch": args[0]}
                if operation
                in ("begin_analysis_batch", "complete_analysis_batch")
                else {"accepted": True}
            )
        )
        client._apply_atom_events = Mock()
        client._reconcile_atom_events = Mock()
        client._publish_watched_graph = Mock()
        atom = {
            "operation": "update",
            "old_path": None,
            "new_path": "control/a.md",
        }
        source = {
            "operation": "move",
            "old_path": "src/a.py",
            "new_path": "src/b.py",
        }
        client.source_events([atom], atom_source=True, reconcile=True)
        client._apply_atom_events.assert_called_once_with([atom], retry=True)
        client._publish_watched_graph.assert_not_called()
        client._apply_atom_events.reset_mock()
        client.source_events([source], atom_source=True, reconcile=True)
        client._apply_atom_events.assert_not_called()
        client._publish_watched_graph.assert_called_once_with(
            [source], full=False
        )
        client._publish_watched_graph.reset_mock()
        client._apply_atom_events.reset_mock()
        atom_removed = {
            "operation": "remove",
            "old_path": "control/old.md",
            "new_path": None,
        }
        atom_added = {
            "operation": "create",
            "old_path": None,
            "new_path": "control/new.md",
        }
        source_removed = {
            "operation": "remove",
            "old_path": "src/old.py",
            "new_path": None,
        }
        source_added = {
            "operation": "create",
            "old_path": None,
            "new_path": "src/new.py",
        }
        client.source_events(
            [atom_removed, atom_added, source_removed, source_added],
            atom_source=True,
        )
        client._apply_atom_events.assert_called_once_with(
            [atom_removed, atom_added], retry=True
        )
        client._publish_watched_graph.assert_called_once_with(
            [source_removed, source_added], full=False
        )
        client._publish_watched_graph.reset_mock()
        client._apply_atom_events.reset_mock()
        crossed = {
            "operation": "move",
            "old_path": "control/a.md",
            "new_path": "src/a.py",
        }
        client.source_events([crossed], atom_source=True)
        client._apply_atom_events.assert_called_once_with(
            [crossed], retry=True
        )
        client._publish_watched_graph.assert_called_once_with(
            [crossed], full=False
        )
        client._publish_watched_graph.reset_mock()
        client.source_events(
            [], atom_source=True, reconcile=True, coverage_lost=True
        )
        client._reconcile_atom_events.assert_called_once_with([])
        client._publish_watched_graph.assert_called_once_with([], full=True)
        client._reconcile_atom_events.reset_mock()
        client._publish_watched_graph.reset_mock()
        client.source_events(
            [atom, source],
            atom_source=True,
            reconcile=True,
            coverage_lost=True,
        )
        client._reconcile_atom_events.assert_called_once_with([atom])
        client._publish_watched_graph.assert_called_once_with(
            [source], full=True
        )

        client._publish_watched_graph.reset_mock()
        client._publish_watched_graph.side_effect = WorkbenchUnavailableError(
            "unconfirmed"
        )
        with self.assertRaises(WorkbenchUnavailableError):
            client.source_events([atom, source], atom_source=True)
        with self.assertRaises(WorkbenchUnavailableError):
            client.source_events([atom, source], atom_source=True)
        self.assertEqual(client._publish_watched_graph.call_count, 1)

    def test_c45_reconciliation_failure_fences_old_delivery(self):
        client = KernelClient.__new__(KernelClient)
        client._interface_lock = RLock()
        client._pending_atom_events = {}
        client._rust_batch = None
        client._watcher_atom_attempt = None
        client._current_selection = None
        client.complete_startup_archive = Mock()
        client._admitted = Mock(
            root=Path("/project"),
            control_relative=Path("control"),
            manifest_path=Path("/project/manifest.md"),
            structure_snapshot=None,
        )
        client._publish_watched_atoms = Mock()
        client._publish_watched_graph = Mock()
        client._query_owner = None
        client.write_request = Mock(
            side_effect=lambda operation, *args: (
                {"batch": args[0]}
                if operation
                in ("begin_analysis_batch", "complete_analysis_batch")
                else {"accepted": True}
            )
        )
        client.source_events(
            [], atom_source=True, reconcile=True, coverage_lost=True
        )
        self.assertEqual(
            client._publish_watched_atoms.call_args.kwargs, {"full": True}
        )
        client._publish_watched_graph.assert_called_once_with([], full=True)
        event = {
            "operation": "update",
            "old_path": None,
            "new_path": "control/a.md",
        }
        client._publish_watched_atoms.reset_mock()
        client._publish_watched_atoms.side_effect = RuntimeError("unavailable")
        with self.assertRaises(WorkbenchUnavailableError):
            client.source_events([event], atom_source=True)
        with self.assertRaises(WorkbenchUnavailableError):
            client.source_events([event], atom_source=True)
        client._publish_watched_atoms.assert_called_once()
