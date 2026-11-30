import sys
from .kernel_runtime.query_services.query_services__shared import (
    native_service_owner as _module,
)

sys.modules[__name__] = _module
