"""Call the reviewed Project admission CLI over a bounded process."""

from pydantic import BaseModel, ConfigDict, ValidationError
from pydantic.dataclasses import dataclass
from pathlib import Path
from typing import Literal


from .json_line_client import JsonLineClient

PROJECT_ADMISSION_MODULE = (
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_MOD"
    "EL_VALIDATION.project_admission__pub"
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectBinding:
    root: Path
    control_root: Path
    control_relative: Path
    instance_id: str
    project_name: str
    project_prefix: str
    manifest_path: Path
    manifest_ref: str
    manifest_sha256: str
    parameters: dict
    host_root: Path | None
    tool_blacklist: tuple
    release_workflows_enabled: bool


class _WireBinding(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    root: str
    control_root: str
    control_relative: str
    instance_id: str
    project_name: str
    project_prefix: str
    manifest_path: str
    manifest_ref: str
    manifest_sha256: str
    parameters: dict
    host_root: str | None
    tool_blacklist: list[str]
    release_workflows_enabled: bool

    def binding(self):
        data = self.model_dump()
        for key in (
            "root",
            "control_root",
            "control_relative",
            "manifest_path",
            "host_root",
        ):
            if data[key] is not None:
                data[key] = Path(data[key])
        data["tool_blacklist"] = tuple(data["tool_blacklist"])
        return ProjectBinding(**data)


class _AdmissionResult(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    result: _WireBinding


class _AdmissionFailure(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    code: Literal["project_selection_error"]
    message: str


class _AdmissionError(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    error: _AdmissionFailure


def _selection(response):
    if isinstance(response, dict) and set(response) == {"error"}:
        try:
            failure = _AdmissionError.model_validate(response)
        except ValidationError:
            pass
        else:
            raise ValueError(failure.error.message)
    try:
        return _AdmissionResult.model_validate(response).result.binding()
    except ValidationError:
        raise RuntimeError("Invalid Project admission response") from None


class AdmissionClient(JsonLineClient):
    """Call the Spec Engine's Project admission contract."""

    def __init__(self):
        super().__init__(PROJECT_ADMISSION_MODULE, name="Project admission")

    def __call__(
        self,
        project_root,
        control_root=None,
        *,
        instance_id=None,
        host_root=None,
    ):
        request = {
            "project_root": str(project_root),
            "control_root": str(control_root)
            if control_root is not None
            else None,
            "instance_id": instance_id,
            "host_root": str(host_root) if host_root is not None else None,
        }
        selection = self.request(request)
        with self._owner:
            if self._stopping:
                raise self._unavailable()
        if isinstance(selection, ValueError):
            raise selection
        return selection

    def _read_response(self, read_stream, copy_response):
        """Read a selection while keeping the service open after a valid refusal.

        The service can still admit another Project after a valid refusal.
        """
        response = super()._read_response(read_stream, copy_response)
        try:
            return _selection(response)
        except ValueError as refusal:
            return refusal

    def _terminal_close(self):
        self._interrupt()
        self._dispose()
