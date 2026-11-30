import sys
from .kernel_services.kernel_services__shared import (
    component_projection as _module,
)

sys.modules[__name__] = _module
