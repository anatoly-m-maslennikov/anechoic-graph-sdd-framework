import sys
from .kernel_services.kernel_services__shared import (
    service_interface as _module,
)

sys.modules[__name__] = _module
