"""MCP feature family interface."""

from pathlib import Path
import sys

_MCP = str(Path(__file__).resolve().parents[3])
if _MCP not in sys.path:
    sys.path.insert(0, _MCP)

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.http_paths import (  # noqa: E402
    HEALTH_PATH as HEALTH_PATH,
    MCP_PATH as MCP_PATH,
    WORKBENCH_PATH as WORKBENCH_PATH,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.health_observations import (  # noqa: E402
    HealthObservations,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.health_page import (  # noqa: E402
    render_health_page,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.mcp_startup_boundary import (  # noqa: E402
    ExplicitStartupFailure,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.native_startup import (  # noqa: E402
    ProjectAdmissionError,
    ProjectBinding,
    project_admission,
    select_runtime_project,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.project_tool_context import (  # noqa: E402
    native_arguments,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.runtime_stack import (  # noqa: E402
    runtime_stack,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.\
    runtime_request_context import (  # noqa: E402
    RuntimeRequestContext,
    bind_request_context,
    current_request_context,
)  # fmt: skip


from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.backend_client import (  # noqa: E402
    BackendClient,
    ToolProtocolError,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.direct_gateway import (  # noqa: E402
    DirectGateway,
    native_project_gateway,
    native_runtime_gateway,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.shared_backend import (  # noqa: E402
    SharedBackendGateway,
    SharedGatewayRefusal,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.http_server import (  # noqa: E402
    create_app as create_http_app,
    main as http_main,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.server import (  # noqa: E402
    main as server_main,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.shared_http_server import (  # noqa: E402
    create_app as create_shared_http_app,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.workbench_web import (  # noqa: E402
    routes as workbench_routes,
)


__all__ = [
    "BackendClient",
    "DirectGateway",
    "ExplicitStartupFailure",
    "HEALTH_PATH",
    "HealthObservations",
    "MCP_PATH",
    "ProjectAdmissionError",
    "ProjectBinding",
    "RuntimeRequestContext",
    "SharedBackendGateway",
    "SharedGatewayRefusal",
    "ToolProtocolError",
    "WORKBENCH_PATH",
    "bind_request_context",
    "create_http_app",
    "create_shared_http_app",
    "current_request_context",
    "http_main",
    "native_arguments",
    "native_project_gateway",
    "native_runtime_gateway",
    "project_admission",
    "render_health_page",
    "runtime_stack",
    "select_runtime_project",
    "server_main",
    "workbench_routes",
]
