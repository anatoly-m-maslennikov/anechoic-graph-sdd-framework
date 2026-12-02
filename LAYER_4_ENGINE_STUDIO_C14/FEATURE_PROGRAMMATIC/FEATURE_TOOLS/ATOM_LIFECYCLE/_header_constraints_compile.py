"""Compile authored Header property constraints."""

import re

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        GROUP_FIELDS,
        ROLE_FIELDS,
        iter_formal_claims,
        parse_native_model_claim,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.cardinality__pub import (
    cardinality_bounds,
)


_PATH = r"[A-Za-z][A-Za-z0-9_ ]*(?:\.[A-Za-z][A-Za-z0-9_ ]*)*"
_SELECTED = r'(?:"[^"\r\n]+"|[A-Za-z][A-Za-z0-9 &_-]*)'
_SELECTOR = (
    rf"(?:/\(\s*\.Header\.(?:Context\.)?(Role|Form)\s*"
    rf"((?::=|:)\s*{_SELECTED}|in\s*\(\s*{_SELECTED}\s*\))\s*\))?"
)


def _path(value):
    parts = [re.sub(r"\s+", "_", p.strip()).lower() for p in value.split(".")]
    if len(parts) > 1 and parts[0] in GROUP_FIELDS:
        group, leaf = parts[:2]
        if group == "identity" and leaf == "id":
            parts[:2] = ["atom_id"]
        elif leaf in GROUP_FIELDS[group]:
            parts.pop(0)
        elif (
            group == "context"
            and len(parts) > 2
            and parts[2] in ROLE_FIELDS.get(leaf, ())
        ):
            parts = parts[2:]
    parts[0] = {"id": "atom_id", "carrier_destination": "destination"}.get(
        parts[0], parts[0]
    )
    return ".".join(parts)


def _selected(value):
    if value is None:
        return ""
    text = (
        value.partition("(")[2][:-1]
        if value.startswith("in")
        else value.lstrip(":=")
    )
    return text.strip().strip('"')


def _native_header_target(args, source):
    if args.get("relation_name") != "IS_PROPERTY_OF":
        return None
    base, name = args.get("base_path"), args.get("entity_name")
    if not isinstance(base, str) or not isinstance(name, str):
        return None
    match = re.fullmatch(rf"Atom{_SELECTOR}\.Header(?:\.({_PATH}))?", base)
    if match is None:
        return None
    selector, selected, rest = match.groups()
    selector, selected = (
        (selector.lower(), _selected(selected)) if selector else ("", "")
    )
    roles = args.get("applies_to_entity_classes", ())
    if roles:
        if (
            len(roles) != 1
            or selector
            and (selector != "role" or selected != roles[0])
        ):
            raise ValueError(f"{source}: unsupported Header Entity selector")
        selector, selected = "role", roles[0]
    return (
        _path(".".join(part for part in (rest, name) if part)),
        selector,
        selected,
    )


def _native_header_records(code, source):
    declaration = parse_native_model_claim(code)
    if declaration is None or declaration["kind"] != "entity":
        return set()
    args = declaration["arguments"]
    target = _native_header_target(args, source)
    if target is None:
        return set()
    path, selector, selected = target
    records = set()
    if (occurrence := args.get("property_occurrence_cardinality")) in (0, 1):
        records.add(
            ("property", path, selector, selected, str(occurrence), source)
        )
    if (cardinality := args.get("value_cardinality")) is not None:
        records.add(
            (
                "value",
                path,
                selector,
                selected,
                cardinality_bounds(cardinality),
                source,
            )
        )
    _dependent_records(args, path, selector, selected, source, records)
    if path not in {"role", "form", "status"}:
        for value in args.get("allowed_values", ()):
            records.add(("domain", path, selector, selected, value, source))
    return records


def _dependent_records(args, path, selector, selected, source, records):
    if children := args.get("allowed_dependent_property_names"):
        low, high = cardinality_bounds(args["dependent_property_cardinality"])
        if high is not None:
            names = tuple(sorted(_path(child) for child in children))
            records.add(
                (
                    "children",
                    path,
                    selector,
                    selected,
                    (low, high, *names),
                    source,
                )
            )
    if (
        cardinality := args.get("dependent_property_value_cardinality")
    ) is not None:
        records.add(
            (
                "value",
                path + ".*",
                selector,
                selected,
                cardinality_bounds(cardinality),
                source,
            )
        )


def compile_header_constraints(rows):
    records = set()
    for row in rows:
        for block in iter_formal_claims(row["_content_bytes"].decode("utf-8")):
            records.update(_native_header_records(block, row["id"]))
    keys = ("kind", "path", "selector", "selected", "value", "source")
    return [
        dict(zip(keys, item, strict=False))
        for item in sorted(records, key=repr)
    ]
