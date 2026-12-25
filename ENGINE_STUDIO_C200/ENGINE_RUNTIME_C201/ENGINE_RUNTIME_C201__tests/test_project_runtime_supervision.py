"""Direct fake coverage for C201 Project Runtime supervision boundaries."""

from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import cast
from unittest import TestCase
from unittest.mock import patch

from ..foreground_projection import ForegroundStart
from ..project_discovery import ProjectSelection
from ..project_runtime_supervision import (
    ProjectRuntime,
    supervise_enabled_projects,
)


class FakeProject:
    def __init__(self, selected, instance, events, *, ready=True):
        self.admission = SimpleNamespace(
            project_root=selected.root,
            control_root=selected.control,
            project_declaration=selected.declaration,
            database_path=Path(f"/private/{instance}.duckdb"),
            socket_path=Path(f"/private/{instance}.sock"),
            server_instance=f"server-{instance}",
            scope=SimpleNamespace(instance_id=instance),
        )
        self.readiness = object() if ready else None
        self._events = events
        self.instance = instance

    def stop(self):
        self._events.append(("stop", self.instance))


def selected(name):
    root = Path(f"/Projects/{name}")
    return ProjectSelection(
        root, root / "_anechoic_project", root / "project.md", name, "AN"
    )


class ProjectRuntimeSupervisionTests(TestCase):
    def test_projects_settle_before_one_shared_launch_and_stop_in_reverse(self):
        events = []
        selections = (selected("one"), selected("two"))
        owners = tuple(
            FakeProject(selection, f"instance-{index}", events)
            for index, selection in enumerate(selections, 1)
        )

        def admit(selection: ProjectSelection) -> ProjectRuntime:
            return cast(ProjectRuntime, owners[selections.index(selection)])

        def start(owner: ProjectRuntime) -> ForegroundStart:
            events.append(("start", cast(FakeProject, owner).instance))
            return cast(ForegroundStart, object())

        @contextmanager
        def launch(owner, **kwargs):
            events.append(
                (
                    "launch",
                    owner.instance,
                    tuple(project.instance for project, _ in kwargs["project_bindings"]),
                )
            )
            yield ("backend", "mcp")

        with (
            patch(
                "ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201."
                "project_runtime_supervision.discover_enabled_projects",
                return_value=selections,
            ),
            patch(
                "ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201."
                "project_runtime_supervision.foreground_start_failure",
                side_effect=lambda step, *, ready: None if step and ready else "not ready",
            ),
            supervise_enabled_projects(
                object(),
                admit_project=admit,
                start_project=start,
                launch_services=launch,
            ) as (returned, bindings, children),
        ):
            self.assertEqual(returned, owners)
            self.assertEqual(len(bindings), 2)
            self.assertEqual(children, ("backend", "mcp"))
            self.assertEqual(
                events,
                [
                    ("start", "instance-1"),
                    ("start", "instance-2"),
                    ("launch", "instance-1", ("instance-1", "instance-2")),
                ],
            )
        self.assertEqual(events[-2:], [("stop", "instance-2"), ("stop", "instance-1")])

    def test_refused_ready_settlement_never_launches_shared_services(self):
        events = []
        selection = selected("one")
        owner = FakeProject(selection, "instance-1", events, ready=False)

        with (
            patch(
                "ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201."
                "project_runtime_supervision.discover_enabled_projects",
                return_value=(selection,),
            ),
            patch(
                "ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201."
                "project_runtime_supervision.foreground_start_failure",
                return_value="foreground readiness unavailable",
            ),
            self.assertRaisesRegex(RuntimeError, "did not confirm readiness"),
            supervise_enabled_projects(
                object(),
                admit_project=lambda _selection: cast(ProjectRuntime, owner),
                start_project=lambda _owner: cast(ForegroundStart, object()),
                launch_services=lambda *_args, **_kwargs: self.fail("must not launch"),
            ),
        ):
            self.fail("refused settlement entered the context")
        self.assertEqual(events, [("stop", "instance-1")])
