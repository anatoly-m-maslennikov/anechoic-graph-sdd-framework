import sys
from .kernel_services.realization_audit.realization_audit__shared import (
    package_audit as _module,
)

sys.modules[__name__] = _module
