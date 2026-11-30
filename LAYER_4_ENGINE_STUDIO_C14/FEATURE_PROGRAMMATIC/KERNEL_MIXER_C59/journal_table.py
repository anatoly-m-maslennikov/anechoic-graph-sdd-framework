import sys
from .kernel_graph.projection_rows.projection_rows__shared import (
    journal_table as _module,
)

sys.modules[__name__] = _module
