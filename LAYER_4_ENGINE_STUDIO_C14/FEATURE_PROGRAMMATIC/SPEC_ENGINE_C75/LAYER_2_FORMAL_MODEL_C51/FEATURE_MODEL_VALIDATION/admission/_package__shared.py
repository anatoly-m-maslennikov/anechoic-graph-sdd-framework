"""Model admission interfaces."""

from .bound_native_model import (
    BoundNativeModel as BoundNativeModel,
    is_reviewed_claim as is_reviewed_claim,
    normalize_reviewed_claim as normalize_reviewed_claim,
)
from .reviewed_instance_check import (
    bind_reviewed_instance_check as bind_reviewed_instance_check,
)
