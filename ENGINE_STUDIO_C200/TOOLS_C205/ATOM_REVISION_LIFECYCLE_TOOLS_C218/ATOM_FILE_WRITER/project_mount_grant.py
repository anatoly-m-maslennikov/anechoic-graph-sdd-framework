"""Bind Atom write effects to the selected Project mount."""

from pathlib import Path

from pydantic.dataclasses import dataclass


class ProjectWriteDenied(ValueError):
    """A proposed effect falls outside the admitted Project write grant."""


@dataclass(frozen=True)
class ProjectWriteGrant:
    component: str
    channel: str
    root: Path
    instance: str
    manifest_sha256: str
    operation: str
    scopes: tuple[Path, ...]

    def authorize(self, binding, instance, operation):
        root = Path(binding["root"])
        if (
            self.component != "C111"
            or self.channel != "PROJECT_MOUNT"
            or self.root != root
            or not root.is_absolute()
            or root.resolve(strict=True) != root
            or self.instance != instance
            or self.manifest_sha256 != binding["manifest_sha256"]
            or self.operation != operation
            or not self.scopes
            or any(
                not scope.is_relative_to(root) or scope.resolve() != scope
                for scope in self.scopes
            )
        ):
            raise ProjectWriteDenied(
                "Atom write grant does not match this Project or operation"
            )

    def check_path(self, path):
        if not any(path.is_relative_to(scope) for scope in self.scopes):
            raise ProjectWriteDenied(
                "Atom write path is outside its Project mount grant"
            )


def require_project_grant(grant, binding, instance, operation):
    if not isinstance(grant, ProjectWriteGrant):
        raise ProjectWriteDenied("Atom write requires a Project mount grant")
    grant.authorize(binding, instance, operation)
