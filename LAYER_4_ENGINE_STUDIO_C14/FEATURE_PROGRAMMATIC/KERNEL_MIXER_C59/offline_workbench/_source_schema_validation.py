import sys

from .source_capture.reader._package__shared import (
    _source_schema_validation as _module,
)

sys.modules[__name__] = _module
