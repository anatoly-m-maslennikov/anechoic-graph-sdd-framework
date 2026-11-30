import sys

from .workbench_queries.execution._package__shared import (
    _workbench_limit as _module,
)

sys.modules[__name__] = _module
