"""Serve observations for one selected Project and catalog."""

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

from ._retained_file import _verified_history_file, _written_history_state
from ._selected_continuity import _SelectedContinuity
from ._selected_delivery import _SelectedDelivery


class _SelectedObservationOwner(_SelectedContinuity, _SelectedDelivery):
    def __init__(
        self,
        selection,
        catalog_generation,
        launch_id,
        model_pin,
        continuation,
        continuity_authority,
        history,
    ):
        self._selection = selection
        self._catalog_generation = catalog_generation
        self._launch_id = launch_id
        self._continuation = continuation
        self._history = history
        self._active = None
        self._tombstone = None
        self._last_sequence = 0
        self._delivery_fenced = False
        self._mirror_generation = 0
        self._history_uncertain = False
        self._sealed = False
        self._pending_snapshot = None
        try:
            self._authority = self._admit_authority(continuity_authority)
            if continuation is None:
                self._verified_state, initial_rows, _ = _verified_history_file(
                    self._history
                )
            else:
                self._verified_state, initial_rows, self._pending_snapshot = (
                    self._admit_continuation(model_pin)
                )
            self._history._set_rows(initial_rows)
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise WorkbenchUnavailableError(
                "Watcher history unavailable"
            ) from error
        self.continuity_handle = self._authority
        self.close_continuity = self._authority.close
        self.continuity_status = self._authority.status

    def __call__(
        self,
        instance,
        catalog,
        epoch,
        target,
        *,
        batch=None,
        events=None,
        owner_epoch=None,
        delivery_sequence=None,
    ):
        """Read owned facts and attest the reviewed empty Current observations."""
        if (
            instance != self._selection.instance_id
            or catalog != self._catalog_generation
            or type(epoch) is not int
            or epoch < 0
            or (epoch == 0) != (target == "startup")
            or target
            not in {
                "startup",
                "all",
                "change_log",
                "live_runs",
                "runtime_diagnostics",
                "watcher_batch",
            }
        ):
            raise WorkbenchUnavailableError(
                "Foreign or stale observation basis"
            )
        receipt = {"basis": (instance, catalog, epoch, target)}
        try:
            if self._pending_snapshot is not None:
                return receipt | {"watcher": self._pending_watcher(target)}
            if self._sealed:
                raise ValueError("Watcher history is fenced")
            if target == "watcher_batch":
                return self._observe_batch(
                    receipt,
                    epoch,
                    batch,
                    events,
                    owner_epoch,
                    delivery_sequence,
                )
            if target in {"startup", "all", "change_log"}:
                receipt["watcher"] = self._observe_snapshot(target)
        except (OSError, ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                "Watcher history unavailable"
            ) from error

        for role in ("live_runs", "runtime_diagnostics"):
            if target in {"all", role}:
                receipt[role] = ()
        return receipt

    def _prepare_history(self):
        if self._history_uncertain:
            raise ValueError("Watcher history is fenced")
        rows, digest = self._verify_state()
        self._history._set_rows(rows)
        if self._history._path.resolve() != self._history._path:
            raise ValueError("Watcher history path differs from its Project")
        return digest

    def _observe_snapshot(self, target):
        self._prepare_history()
        if target in {"all", "change_log"}:
            self._mirror_generation += 1
        try:
            rows, changed = self._history.prune()
        except OSError, ValueError, RuntimeError:
            self._fence_history()
            raise
        expected = (
            _written_history_state(rows) if changed else self._verified_state
        )
        state, actual, _ = self._read_after_write(expected)
        if actual != rows or state != expected:
            self._fence_history()
            raise ValueError("Watcher history changed during retention")
        self._verified_state = state
        return "snapshot", rows
