"""Bind a Model instance check after its Python source has been reviewed."""

from collections.abc import Callable, Mapping
from hashlib import sha256
from types import MappingProxyType

from pydantic.dataclasses import dataclass

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.claims.claims__shared import (
    parse_native_model_claim,
)


@dataclass(frozen=True, slots=True)
class ViewpointValidationContext:
    """Admitted Viewpoint paths and expanded Project Viewpoint groups."""

    viewpoint_paths: frozenset[str]
    viewpoint_groups: Mapping[str, frozenset[str]]

    def __post_init__(self):
        object.__setattr__(self, "viewpoint_paths", frozenset(self.viewpoint_paths))
        groups = {
            name: frozenset(paths) for name, paths in self.viewpoint_groups.items()
        }
        object.__setattr__(self, "viewpoint_groups", MappingProxyType(groups))


def bind_reviewed_instance_check(
    claim: str,
    *,
    reference: str,
    reviewed_claim_sha256: str,
    model_types: Mapping[str, type],
) -> Callable[..., bool]:
    "Bind the exact reviewed Claim using Model types supplied by the Engine."
    if sha256(claim.encode("utf-8")).hexdigest() != reviewed_claim_sha256:
        raise ValueError(
            f"{reference}: Claim differs from the reviewed source"
        )
    declaration = parse_native_model_claim(claim)
    check = declaration and declaration.get("instance_check")
    if check is None:
        raise ValueError(f"{reference}: Claim has no instance check")
    model_name = check["parameter_type"]
    model_type = model_types.get(model_name)
    if not isinstance(model_type, type):
        raise ValueError(f"{reference}: unbound Model type {model_name}")

    contextual = "context_type" in check
    namespace = {model_name: model_type}
    if contextual:
        namespace["ViewpointValidationContext"] = ViewpointValidationContext
    exec(compile(check["source"], reference, "exec"), namespace)
    callback = namespace[check["name"]]

    def validate(
        instance: object, context: ViewpointValidationContext | None = None
    ) -> bool:
        if not isinstance(instance, model_type):
            raise TypeError(
                f"{reference}: instance check requires {model_name}"
            )
        if contextual and not isinstance(context, ViewpointValidationContext):
            raise TypeError(
                f"{reference}: check requires ViewpointValidationContext"
            )
        result = (
            callback(instance, context) if contextual else callback(instance)
        )
        if type(result) is not bool:
            raise TypeError(f"{reference}: instance check must return bool")
        return result

    return validate
