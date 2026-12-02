"""Validate the wire descriptor shared by Model producers and stores."""

from pathlib import Path
import re


def validate_binding_descriptor(descriptor, modules):
    if not isinstance(descriptor, dict):
        raise ValueError("invalid Model descriptor")
    fingerprint = descriptor.get("model_sha256")
    order = descriptor.get("module_order")
    classes = descriptor.get("class_modules")
    if (
        not isinstance(fingerprint, str)
        or not re.fullmatch(r"[0-9a-f]{64}", fingerprint)
        or descriptor.get("binding_schema") != 1
        or not isinstance(order, list)
        or any(not isinstance(item, str) for item in order)
        or len(order) != len(modules) - 1
        or set(order) != modules.keys() - {"__init__.py"}
        or not isinstance(classes, dict)
        or any(
            not isinstance(name, str)
            or not name.isidentifier()
            or not isinstance(module, str)
            or module not in {Path(item).stem for item in order}
            for name, module in classes.items()
        )
        or not isinstance(descriptor.get("bindings"), dict)
    ):
        raise ValueError("invalid runtime Model binding descriptor")
    return fingerprint, order, classes
