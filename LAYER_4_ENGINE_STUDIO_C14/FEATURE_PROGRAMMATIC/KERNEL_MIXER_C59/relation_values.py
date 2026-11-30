import sys
from .kernel_runtime.relations_data.relations_data__shared import (
    relation_values as _module,
)

sys.modules[__name__] = _module
