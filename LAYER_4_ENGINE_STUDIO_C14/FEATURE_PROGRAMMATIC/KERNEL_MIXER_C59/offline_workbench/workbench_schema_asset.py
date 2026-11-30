import sys

from .source_capture.schema._package__shared import (
    workbench_schema_asset as _module,
)

sys.modules[__name__] = _module
