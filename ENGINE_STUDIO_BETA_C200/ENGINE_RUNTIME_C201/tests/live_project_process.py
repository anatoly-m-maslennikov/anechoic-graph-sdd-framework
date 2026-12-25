"""Executable native C201 startup controls; isolated archive only."""

import argparse
from dataclasses import replace
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
from uuid import uuid4

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._c209 import (
    DatabaseCallError,
)
from ..live_project_owner import LiveProjectOwner, ServerUnavailable
from ._live_fixture import selected
from ._owner_receipt_control import check_foreign_setup_receipt
from .runtime_staging_process import ObservedWatcher, reader


def expect(error_type, action, code=None):
    try:
        action()
    except error_type as error:
        if code is not None:
            assert error.code == code, (error.code, code)
    else:
        raise AssertionError(f"Expected {error_type.__name__}")


def _check_fresh(admission, grants, calls, watch, watchers):
    owner = LiveProjectOwner(admission, watcher_factory=watch)
    try:
        reply = owner.start("fresh", "first", "g1")
        assert (
            reply.result
            and calls == ["fresh"]
            and owner.process.poll() is None
        )
        assert len(watchers) == 1 and owner.staging.status.generation == "g1"
        expect(RuntimeError, lambda: owner.start("fresh", "again", "g2"))
        rows = reader(owner._adapter, grants)
        before = rows(
            "SELECT attempt_id FROM anechoic_loader.stg_ops_load_attempts ORDER BY attempt_id"
        )
        assert before == [["first"]], before
    finally:
        status = owner.stop()
    assert (
        watchers[0].settled
        and not status.active
        and owner.process.poll() is not None
    )
    assert owner.stop() == status and admission.database_path.is_file()


def _check_occupied(binary, root, admission, watch, watchers):
    occupied, _, occupied_calls, _ = selected(
        binary, root, database=admission.database_path, suffix="occupied"
    )
    refused = LiveProjectOwner(occupied, watcher_factory=watch)
    try:
        expect(
            DatabaseCallError,
            lambda: refused.start("fresh", "forbidden", "g2"),
            "database_exists",
        )
        assert occupied_calls == [] and len(watchers) == 1
    finally:
        refused.stop()
    assert refused.process.poll() is not None


def _check_reopen(binary, root, admission, grants, watch):
    reopened, same_grants, reopened_calls, _ = selected(
        binary,
        root,
        database=admission.database_path,
        suffix="reopen",
        scope=admission.scope,
        grants=grants,
    )
    resumed = LiveProjectOwner(reopened, watcher_factory=watch)
    try:
        assert resumed.start("reopen", "second", "g2").result
        assert reopened_calls == ["reopen"]
        assert reader(resumed._adapter, same_grants)(
            "SELECT attempt_id FROM anechoic_loader.stg_ops_load_attempts ORDER BY attempt_id"
        ) == [["first"], ["second"]]
        assert (
            reader(resumed._adapter, same_grants)(
                "SELECT count(*) FROM anechoic_loader.stg_atoms"
            )[0][0]
            >= 1
        )
    finally:
        resumed.stop()
    assert resumed.process.poll() is not None


def check_fresh_reopen(binary):
    with TemporaryDirectory(prefix="c201-live-", dir="/tmp") as name:
        root = Path(name).resolve()
        admission, grants, calls, source = selected(binary, root)
        watchers = []

        def watch(project, control):
            result = ObservedWatcher(project, control)
            watchers.append(result)
            return result

        _check_fresh(admission, grants, calls, watch, watchers)
        _check_occupied(binary, root, admission, watch, watchers)
        _check_reopen(binary, root, admission, grants, watch)
        assert (
            len(watchers) == 2
            and all(w.settled for w in watchers)
            and source.is_file()
        )


def check_stop_before_start(binary):
    with TemporaryDirectory(prefix="c201-live-", dir="/tmp") as name:
        root = Path(name).resolve()
        admission, _, calls, _ = selected(binary, root)
        watchers = []
        owner = LiveProjectOwner(
            admission, watcher_factory=lambda *roots: watchers.append(roots)
        )
        assert owner.stop() is None
        expect(RuntimeError, lambda: owner.start("fresh", "too-late", "g1"))
        assert (
            owner.process is None
            and owner.staging is None
            and not admission.socket_path.exists()
            and not admission.database_path.exists()
            and not calls
            and not watchers
        )


def check_missing_reopen_and_scope(binary):
    with TemporaryDirectory(prefix="c201-live-", dir="/tmp") as name:
        root = Path(name).resolve()
        admission, _, calls, _ = selected(binary, root)
        watchers = []
        owner = LiveProjectOwner(
            admission, watcher_factory=lambda *roots: watchers.append(roots)
        )
        try:
            expect(
                DatabaseCallError,
                lambda: owner.start("reopen", "missing", "g1"),
                "database_missing",
            )
            assert (
                not calls
                and not watchers
                and not admission.database_path.exists()
            )
        finally:
            owner.stop()
        assert owner.process.poll() is not None
        expect(
            ValueError,
            lambda: LiveProjectOwner(
                replace(
                    admission,
                    writer=replace(admission.writer, instance_id="foreign"),
                )
            ),
        )
        assert not admission.database_path.exists()


def check_health_and_exit(binary):
    with TemporaryDirectory(prefix="c201-live-", dir="/tmp") as name:
        root = Path(name).resolve()
        admission, _, calls, _ = selected(binary, root)
        watchers = []

        expect(
            ValueError,
            lambda: LiveProjectOwner(
                replace(admission, server_instance=str(uuid4()))
            ),
        )

        class DeniedHealth(LiveProjectOwner):
            def _health(self):
                original = self.admission
                self.admission = replace(
                    original, runtime_token=secrets.token_urlsafe(32)
                )
                try:
                    super()._health()
                finally:
                    self.admission = original

        denied = DeniedHealth(
            admission, watcher_factory=lambda *roots: watchers.append(roots)
        )
        try:
            expect(
                ServerUnavailable, lambda: denied.start("fresh", "wrong", "g1")
            )
            assert (
                not calls
                and not watchers
                and not admission.database_path.exists()
            )
        finally:
            denied.stop()
        exit_selection = replace(
            admission,
            binary=Path("/usr/bin/false"),
            socket_path=root / "exit.sock",
        )
        exited = LiveProjectOwner(
            exit_selection,
            watcher_factory=lambda *roots: watchers.append(roots),
        )
        try:
            expect(
                ServerUnavailable, lambda: exited.start("fresh", "exit", "g1")
            )
            assert (
                not watchers
                and not calls
                and not admission.database_path.exists()
            )
        finally:
            exited.stop()


def check_exit_after_staging(binary):
    with TemporaryDirectory(prefix="c201-live-", dir="/tmp") as name:
        root = Path(name).resolve()
        admission, _, _, _ = selected(binary, root)
        watchers = []

        def watch(project, control):
            result = ObservedWatcher(project, control)
            watchers.append(result)
            return result

        owner = LiveProjectOwner(admission, watcher_factory=watch)
        try:
            assert owner.start("fresh", "baseline", "g1").result
            owner.process.kill()
            owner.process.wait(timeout=8)
            expect(
                ServerUnavailable, lambda: owner.poll("not-dispatched", "g2")
            )
            assert owner.staging.status.generation == "g1"
            assert owner.staging.status.pending is None
        finally:
            status = owner.stop()
        assert not status.active and watchers[0].settled


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    if (Path(__file__).resolve().parents[3] / ".git").exists():
        parser.error("Run only in an isolated archive")
    binary = args.binary.resolve(strict=True)
    for check in (
        check_fresh_reopen,
        check_stop_before_start,
        check_missing_reopen_and_scope,
        check_health_and_exit,
        check_foreign_setup_receipt,
        check_exit_after_staging,
    ):
        check(binary)
        print(f"PASS {check.__name__}", flush=True)


if __name__ == "__main__":
    main()
