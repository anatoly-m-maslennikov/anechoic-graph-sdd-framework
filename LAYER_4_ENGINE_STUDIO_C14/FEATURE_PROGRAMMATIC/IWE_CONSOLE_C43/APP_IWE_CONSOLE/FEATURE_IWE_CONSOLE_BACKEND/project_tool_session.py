import sys

from .workbench_queries.sessions._package__shared import (
    project_tool_session as _module,
)

sys.modules[__name__] = _module
