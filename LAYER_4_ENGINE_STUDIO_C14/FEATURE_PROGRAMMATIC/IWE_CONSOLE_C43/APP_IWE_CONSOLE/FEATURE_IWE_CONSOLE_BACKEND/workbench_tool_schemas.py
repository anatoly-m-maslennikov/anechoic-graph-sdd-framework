import sys

from .workbench_queries._package__shared import (
    workbench_tool_schemas as _module,
)

sys.modules[__name__] = _module
