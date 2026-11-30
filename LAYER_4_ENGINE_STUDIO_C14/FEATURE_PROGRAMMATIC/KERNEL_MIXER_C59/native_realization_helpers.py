import sys
from .kernel_services.realization_audit.realization_audit__shared import (
    native_realization_helpers as _module,
)

sys.modules[__name__] = _module
