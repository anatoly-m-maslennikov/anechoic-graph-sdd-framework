"""Protect managed target files during a pinned Local Release."""

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
    _RUN_ID,
    _project_path,
)

from .local_release_delivery import INSTALL_PHASES, _observed, desired_targets
from .local_release_state import _RUNS, _checked, _read
from .snapshot_inputs import _target_git


class SnapshotTargetProtection:
    def _before_delivery(self, phase):
        for target_phase in (
            INSTALL_PHASES if phase == INSTALL_PHASES[0] else (phase,)
        ):
            self.failed_step = target_phase.replace(" ", "_")
            self._guard_target_changes(target_phase)

    def _guard_target_changes(self, phase):
        targets = desired_targets(self, phase)
        tracked, changes = _target_git(self.root, targets)
        if any(status[0] != " " for status in changes.values()):
            raise LocalReleaseError(
                "local-release-target-managed-files-staged"
            )
        if phase in self.journal.data.get("targets", {}):
            return
        observed = {
            path: _observed(path, preserve)
            for path, (_, preserve) in targets.items()
        }
        if self._known_delivery(phase, observed):
            return
        unchanged = tracked - changes.keys()
        runtime_targets = {
            self.runtime,
            self.root / ".anechoic_runtime/start_mcp.py",
        }
        for path, (incoming, _) in targets.items():
            if path in runtime_targets and not any(
                changed.is_relative_to(path) for changed in changes
            ):
                continue
            actual = observed[path] or {}
            for name, identity in actual.items():
                entry = path / name
                if entry not in unchanged and tuple(identity) != incoming.get(
                    name
                ):
                    raise LocalReleaseError(
                        "local-release-target-managed-files-changed"
                    )
            if any(
                path / name in changes and name not in actual
                for name in incoming
            ):
                raise LocalReleaseError(
                    "local-release-target-managed-files-changed"
                )

    def _known_delivery(self, phase, observed):
        data = self.journal.data
        prior = (data.get("delivery") or data["delivery_seen"]).get("run_id")
        if not isinstance(prior, str) or not _RUN_ID.fullmatch(prior):
            return False
        path = _project_path(
            self.root, _RUNS / prior / "state.json", label="resume-journal"
        )
        if not path.is_file():
            return False
        previous = _checked(_read(path), prior)
        if (
            phase not in previous["done"]
            or previous["binding"] != data["binding"]
        ):
            return False
        after = previous["targets"][phase]["after"]
        return all(
            identity == after.get(path.relative_to(self.root).as_posix())
            for path, identity in observed.items()
        )
