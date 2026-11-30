import sys
from .kernel_graph.query_audit.query_audit__shared import (
    watcher_change_log as _module,
)

sys.modules[__name__] = _module
