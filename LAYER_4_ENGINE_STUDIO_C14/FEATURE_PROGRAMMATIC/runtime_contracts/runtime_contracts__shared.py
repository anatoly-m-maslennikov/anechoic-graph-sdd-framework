"""Shared command contracts and clients for Studio runtime boundaries."""

from .code_access_client import (
    check_realization_access as check_realization_access,
    code_access_identity as code_access_identity,
)

from .formal_spec_client import formal_spec_request as formal_spec_request

from .json_line_client import (
    JsonLineClient as JsonLineClient,
)

from .lean_values import lean_string as lean_string

from .lifecycle_contract import (
    LIFECYCLE_TOOLS as LIFECYCLE_TOOLS,
    LIFECYCLE_WORKER as LIFECYCLE_WORKER,
)

from .model_runtime_client import (
    open_model_binding as open_model_binding,
    open_serialized_model_binding as open_serialized_model_binding,
)

from .project_admission_client import (
    AdmissionClient as AdmissionClient,
    PROJECT_ADMISSION_MODULE as PROJECT_ADMISSION_MODULE,
    ProjectBinding as ProjectBinding,
    _selection as _selection,
)

from .runtime_failure import (
    ExplicitBlockingRuntimeFailure as ExplicitBlockingRuntimeFailure,
)
from .source_socket import (
    SOURCE_SOCKET_NAME as SOURCE_SOCKET_NAME,
    SourceSocket as SourceSocket,
)
