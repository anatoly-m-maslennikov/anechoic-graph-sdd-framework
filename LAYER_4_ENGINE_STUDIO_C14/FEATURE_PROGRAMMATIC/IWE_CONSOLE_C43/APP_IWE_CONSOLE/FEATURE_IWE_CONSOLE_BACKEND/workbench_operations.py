import sys

from .workbench_queries.execution._package__shared import (
    workbench_operations as _module,
)

sys.modules[__name__] = _module
