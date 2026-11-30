import sys

from .workbench_queries.sessions._package__shared import (
    shared_tool_contract as _module,
)

sys.modules[__name__] = _module
