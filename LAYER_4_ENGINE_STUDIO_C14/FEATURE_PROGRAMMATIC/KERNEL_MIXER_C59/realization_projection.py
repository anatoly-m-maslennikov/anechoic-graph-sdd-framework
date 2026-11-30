import sys
from .kernel_services.realization_audit.realization_audit__shared import (
    realization_projection as _module,
)

sys.modules[__name__] = _module
