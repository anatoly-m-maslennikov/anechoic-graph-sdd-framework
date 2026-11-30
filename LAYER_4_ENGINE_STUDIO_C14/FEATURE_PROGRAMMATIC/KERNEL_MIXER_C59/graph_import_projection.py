import sys
from .kernel_model.audit_ingest.audit_ingest__shared import (
    graph_import_projection as _module,
)

sys.modules[__name__] = _module
