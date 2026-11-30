import sys
from .kernel_runtime.query_services.query_services__shared import (
    relation_declarations as _module,
)

sys.modules[__name__] = _module
