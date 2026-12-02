"""Reconcile one pending Component folder rename under a Project write guard."""

import re
from dataclasses import dataclass
from pathlib import PurePosixPath


@dataclass(frozen=True)
class ComponentRename:
    project: str
    component_id: str
    source: PurePosixPath
    destination: PurePosixPath
    witness: str

    def __post_init__(self):
        for path in (self.source, self.destination):
            if (
                not isinstance(path, PurePosixPath)
                or not path.parts
                or path.is_absolute()
                or ".." in path.parts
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


def rename_component(plan, *, directory_writer):
    """Use the bound writer's guard and its verified directory witnesses."""
    with directory_writer.guard(plan.project):
        source = directory_writer.witness(plan.source)
        destination = directory_writer.witness(plan.destination)
        if source is None and destination == plan.witness:
            return plan
        if source != plan.witness or destination is not None:
            raise ValueError("Component rename source or destination changed")
        directory_writer.move(plan.source, plan.destination, plan.witness)
        if (
            directory_writer.witness(plan.source) is not None
            or directory_writer.witness(plan.destination) != plan.witness
        ):
            raise ValueError("Component rename readback differs from the plan")
        return plan
