"""Reconcile one pending Component folder rename under a Project write guard."""

import re
from pydantic.dataclasses import dataclass
from pathlib import PurePosixPath

from .directory_writer import ComponentDirectoryGrant, ComponentDirectoryWriter


@dataclass(frozen=True)
class ComponentRename:
    project: str
    component_id: str
    source: PurePosixPath
    destination: PurePosixPath
    witness: str
    requires_realization: bool = True
    realization_paths: tuple[PurePosixPath, ...] = ()

    def __post_init__(self):
        for path in (self.source, self.destination, *self.realization_paths):
            if (
                not isinstance(path, PurePosixPath)
                or (not path.parts and path in (self.source, self.destination))
                or path.is_absolute()
                or ".." in path.parts
                or any("\x00" in part for part in path.parts)
            ):
                raise ValueError(
                    "Component rename needs Project-relative paths"
                )
        if (
            not self.project
            or not re.fullmatch(r"C[0-9]+", self.component_id)
            or self.component_id == "C00"
            or not self.witness
            or self.source.is_relative_to(self.destination)
            or self.destination.is_relative_to(self.source)
        ):
            raise ValueError("Invalid Component rename")


def component_rename_plan(
    selection, component_id, prior, candidate, witness, *, realization_paths=()
):
    """Plan a move from the previous binding to the admitted destination."""
    source = prior.get("spec_directory")
    destination = candidate.get("intended_spec_directory")
    if not destination or not source or source == destination:
        return None
    if candidate.get("fields", {}).get(
        "component_id"
    ) != component_id or candidate.get("spec_directory") not in (
        source,
        destination,
    ):
        raise ValueError(
            "Component rename could not be bound to the candidate"
        )
    control = PurePosixPath(selection.control_relative.as_posix())
    return ComponentRename(
        selection.instance_id,
        component_id,
        control / source,
        control / destination,
        witness,
        realization_paths=realization_paths,
    )


@dataclass(frozen=True)
class ComponentRenameReceipt:
    plan: ComponentRename
    basis: tuple[str, str]


def rename_component_directory(plan, basis, *, grant, selection):
    """Call only the Component directory operation admitted by C114."""
    if isinstance(grant, tuple):
        grant = ComponentDirectoryGrant(*grant)
        plan = ComponentRename(
            plan.project,
            plan.component_id,
            plan.source,
            plan.destination,
            plan.witness,
            plan.requires_realization,
            plan.realization_paths,
        )
    writer = ComponentDirectoryWriter(grant, selection, plan, basis)
    return rename_component(plan, basis, directory_writer=writer)


def rename_component(plan, basis, *, directory_writer):
    """Use the bound writer's guard and its verified directory witnesses."""
    receipt = ComponentRenameReceipt(plan, basis)
    with directory_writer.guard(plan.project):
        source = directory_writer.witness(plan.source)
        destination = directory_writer.witness(plan.destination)
        if source is None and destination == plan.witness:
            return receipt
        if source != plan.witness or destination is not None:
            raise ValueError("Component rename source or destination changed")
        directory_writer.move(plan.source, plan.destination, plan.witness)
        if (
            directory_writer.witness(plan.source) is not None
            or directory_writer.witness(plan.destination) != plan.witness
        ):
            raise ValueError("Component rename readback differs from the plan")
        return receipt
