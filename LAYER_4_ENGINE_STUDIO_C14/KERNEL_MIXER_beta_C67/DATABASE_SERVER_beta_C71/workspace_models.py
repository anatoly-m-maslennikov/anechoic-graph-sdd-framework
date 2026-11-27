"""Validate persisted Workspace and View documents."""

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


def _text(value, field, *, nonempty=False):
    if not isinstance(value, str) or (nonempty and not value.strip()):
        kind = "a non-empty string" if nonempty else "a string"
        raise ValueError(f"{field} must be {kind}")
    try:
        value.encode("utf-8")
    except UnicodeError as error:
        raise ValueError(f"{field} must be valid UTF-8") from error
    return value


def _nonnegative(value, field):
    if type(value) is not int or value < 0:
        raise ValueError(f"{field} must be a non-negative integer")
    return value


class _View(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    id: str
    sql: str
    cursor_position: int = Field(ge=0)
    revision: int = Field(ge=0)
    name: str | None = None

    @field_validator("id", "sql", "name", mode="before")
    @classmethod
    def validate_text(cls, value, info):
        return _text(
            value,
            "view_id" if info.field_name == "id" else info.field_name,
            nonempty=info.field_name != "sql",
        )


class _Workspace(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    workspace_id: str
    project_root: str
    active_view_id: str
    views: list[_View] = Field(min_length=1)

    @field_validator("workspace_id", mode="before")
    @classmethod
    def validate_id(cls, value):
        return _text(value, "workspace_id", nonempty=True)

    @model_validator(mode="after")
    def validate_binding(self):
        ids = {view.id for view in self.views}
        if len(ids) != len(self.views) or self.active_view_id not in ids:
            raise ValueError("invalid workspace view binding")
        return self
