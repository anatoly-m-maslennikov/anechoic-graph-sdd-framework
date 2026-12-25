"""C201 supervision of admitted Project Runtime startup and shared services."""

from collections.abc import Callable
from contextlib import AbstractContextManager, ExitStack, contextmanager
from secrets import token_urlsafe
from typing import Protocol, TypeVar
from uuid import uuid4

from .foreground_projection import ForegroundStart, foreground_start_failure
from .project_discovery import ProjectSelection, discover_enabled_projects


class ProjectScope(Protocol):
    @property
    def instance_id(self) -> str: ...


class ProjectAdmission(Protocol):
    @property
    def project_root(self) -> object: ...

    @property
    def control_root(self) -> object: ...

    @property
    def project_declaration(self) -> object: ...

    @property
    def database_path(self) -> object: ...

    @property
    def socket_path(self) -> object: ...

    @property
    def server_instance(self) -> object: ...

    @property
    def scope(self) -> ProjectScope: ...


class ProjectRuntime(Protocol):
    @property
    def admission(self) -> ProjectAdmission: ...

    @property
    def readiness(self) -> object: ...

    def stop(self) -> object: ...


ProjectOwner = TypeVar("ProjectOwner", bound=ProjectRuntime)
ServiceLauncher = Callable[..., AbstractContextManager]


def check_project_bindings(selections, owners) -> None:
    """Require each issued Runtime to retain its exact discovered identity."""
    if len(selections) != len(owners):
        raise ValueError("Every discovered Project requires one Runtime admission")
    identities = {
        (selected.root, selected.control, selected.declaration)
        for selected in selections
    }
    if len(identities) != len(selections):
        raise ValueError("Enabled Projects require distinct exact identities")
    admissions = [owner.admission for owner in owners]
    for selected, admission in zip(selections, admissions, strict=True):
        if (
            admission.project_root,
            admission.control_root,
            admission.project_declaration,
        ) != (selected.root, selected.control, selected.declaration):
            raise ValueError(
                "Issued Runtime admission does not match the discovered Project"
            )
    for key in ("database_path", "socket_path", "server_instance"):
        if len({getattr(admission, key) for admission in admissions}) != len(
            admissions
        ):
            raise ValueError(
                "Enabled Projects require distinct native bindings"
            )
    if len({admission.scope.instance_id for admission in admissions}) != len(
        admissions
    ):
        raise ValueError("Enabled Projects require distinct instances")


@contextmanager
def supervise_enabled_projects(
    settings_file,
    *,
    admit_project: Callable[[ProjectSelection], ProjectOwner],
    start_project: Callable[[ProjectOwner], ForegroundStart],
    launch_services: ServiceLauncher,
    mcp_host="127.0.0.1",
    mcp_port=0,
    bind_tools: Callable[[ProjectOwner], object | None] | None = None,
):
    """Start each admitted Project to Ready, then launch shared services once."""
    from .startup_diagnostics import startup_step

    run_id = uuid4().hex
    with startup_step("discover_projects", run_id):
        selections = discover_enabled_projects(settings_file)
    with startup_step("admit_projects", run_id):
        owners = tuple(admit_project(selected) for selected in selections)
        check_project_bindings(selections, owners)
    if not owners:
        yield (), (), None
        return
    with ExitStack() as stack:
        tools = {}
        for ordinal, (selected, owner) in enumerate(
            zip(selections, owners, strict=True), 1
        ):
            stack.callback(owner.stop)
            with startup_step(
                "start_project",
                run_id,
                project_prefix=selected.prefix,
                project_ordinal=ordinal,
            ):
                started = start_project(owner)
                if failure := foreground_start_failure(
                    started, ready=owner.readiness is not None
                ):
                    raise RuntimeError(
                        f"Enabled Project startup did not confirm readiness: {failure}"
                    )
                if bind_tools is not None and (port := bind_tools(owner)) is not None:
                    tools[owner.admission.scope.instance_id] = port
        with startup_step("start_shared_services", run_id):
            bindings = tuple((owner, token_urlsafe(32)) for owner in owners)
            children = stack.enter_context(
                launch_services(
                    owners[0],
                    project_bindings=bindings,
                    mcp_host=mcp_host,
                    mcp_port=mcp_port,
                    tools=tools,
                )
            )
        yield owners, bindings, children
