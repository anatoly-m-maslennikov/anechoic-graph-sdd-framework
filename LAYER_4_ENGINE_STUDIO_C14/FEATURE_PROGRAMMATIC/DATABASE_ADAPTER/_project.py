"""Programmatic L0 Adapter for reading admitted Project facts."""

from pathlib import Path

from ._read import KernelReadError
from ._catalog import (
    component_directory,
    find_atom_path,
    read_catalog,
)


class DatabaseReader:
    def __init__(self, read_template, read_component, find_atom=None):
        self._read_template = read_template
        self._read_component = read_component
        self._find_atom = find_atom

    def template_validator(self, family, template):
        validator = self._read_template(family, template)
        if not callable(validator):
            raise ValueError(
                f"Current Template schema unavailable: {family}/{template}"
            )
        return validator

    def component_directory(self, component_id):
        directory = self._read_component(component_id)
        if directory is None:
            raise ValueError(f"Current Component unavailable: {component_id}")
        return directory

    def atom_path(self, reference):
        """Return the unique projected path if coverage can be established."""
        if self._find_atom is None:
            return None
        return self._find_atom(reference)


def project_catalog(kernel, binding, validate, *, typed):
    catalog = (
        read_catalog(kernel, typed=True) if typed else read_catalog(kernel)
    )
    if (
        catalog.components.get("C00", {}).get("sha256")
        != binding["manifest_sha256"]
    ):
        raise KernelReadError(
            "Project Manifest changed before the lifecycle check"
        )
    control = Path(binding["control_root"])
    lookup = {"project_root": Path(binding["root"])} if typed else {}
    return DatabaseReader(
        lambda *_: lambda header, body: validate(catalog.model, header, body),
        lambda owner: component_directory(catalog, control, owner),
        lambda reference: find_atom_path(
            kernel,
            catalog.generation,
            control,
            reference,
            **lookup,
        ),
    ), catalog
