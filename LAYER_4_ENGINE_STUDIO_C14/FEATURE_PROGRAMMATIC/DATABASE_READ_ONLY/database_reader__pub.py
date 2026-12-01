"""Programmatic L0 Adapter for reading admitted Project facts."""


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
