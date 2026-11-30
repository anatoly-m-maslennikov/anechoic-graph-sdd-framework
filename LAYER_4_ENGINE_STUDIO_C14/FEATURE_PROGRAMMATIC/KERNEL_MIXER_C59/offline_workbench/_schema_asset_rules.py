import sys

from .source_capture.schema._package__shared import (
    _schema_asset_rules as _module,
)

sys.modules[__name__] = _module
