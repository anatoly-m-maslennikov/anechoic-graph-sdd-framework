import sys
from .kernel_services.native_projection.native_projection__shared import (
    native_projection_relations as _module,
)

sys.modules[__name__] = _module
