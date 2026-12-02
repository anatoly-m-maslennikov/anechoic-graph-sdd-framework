"""Validated persistent Workspace documents."""

from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class WorkspaceView(BaseModel):
    model_config = ConfigDict(strict=True, extra="allow")

    id: str
    sql: str
    cursor_position: int
    revision: int
    name: str | None = None
    result: dict[str, Any] | None = None


class WorkspaceDocument(BaseModel):
    model_config = ConfigDict(strict=True, extra="allow")

    workspace_id: str
    project_root: str
    active_view_id: str
    views: list[WorkspaceView] = Field(min_length=1)
