"""Compile placement declarations into normalized Role and Status records."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        canonical_role_name,
        named_value_token,
        role_folders_from_orders,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.placement_claim__pub \
    import parse_placement_claim  # fmt: skip


def _name(value):
    token = (
        named_value_token(canonical_role_name(value))
        if isinstance(value, str)
        else None
    )
    if not token:
        raise ValueError("Invalid placement Role or Status name")
    return token.casefold()


def _declared_orders(requirement_rows):
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
        import iter_formal_claims  # fmt: skip
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
        import parse_native_model_claim  # fmt: skip

    role_orders, status_folders, status_numbers = [], {}, set()
    for row in requirement_rows:
        source = row["id"]
        for code in iter_formal_claims(row["_content_bytes"].decode("utf-8")):
            claim = parse_native_model_claim(code)
            if not claim or claim["kind"] != "entity":
                continue
            args = claim["arguments"]
            if (
                args.get("qualification_property_path")
                == "Atom.Header.Context.Role"
            ):
                order = args.get("axes", {}).get("Role Order Number")
                if order is not None:
                    role_orders.append((args["entity_name"], order, source))
            for name, order in args.get("status_order_numbers", {}).items():
                status = _name(name)
                if status in status_folders or order in status_numbers:
                    raise ValueError(
                        f"{source}: ambiguous Status order binding"
                    )
                status_folders[status] = (f"{order:03d}_{status}", source)
                status_numbers.add(order)
    return role_folders_from_orders(role_orders), status_folders


def _compile_placement_records(
    folders,
    rules,
    sources,
    requirement_rows,
    required_statuses,
    status_folders,
):
    records = []
    by_id = {row["id"]: row for row in requirement_rows}
    for role, entry in folders.items():
        statuses = _role_statuses(role, entry, rules, required_statuses)
        for status in sorted(statuses):
            binding = rules.get((role, status), rules.get((None, status)))
            if binding is None and status not in {"draft", "archived"}:
                binding = rules.get((None, "*"))
            if binding is None:
                raise ValueError(
                    f"{entry['role']}: Status placement is missing"
                )
            base, folder, source = binding
            if folder == "<status folder>":
                if status not in status_folders:
                    raise ValueError(
                        f"{entry['role']}: Status order is missing "
                        f"for {status}"
                    )
                folder, order_source = status_folders[status]
                sources[order_source] = by_id[order_source]
            records.append(
                {
                    "role": entry["role"],
                    "status": status,
                    "base": base,
                    "folder": folder,
                    "source": source,
                }
            )
    return records


def _role_statuses(role, entry, rules, required_statuses):
    statuses = {
        status
        for selected_role, status in rules
        if selected_role in (None, role)
    }
    expected = (
        {_name(status) for status in required_statuses.get(role, ())}
        if required_statuses is not None
        else set()
    )
    if (None, "*") in rules and rules[(None, "*")][1] == "<status folder>":
        if not expected:
            raise ValueError(
                f"{entry['role']}: Current Status domain is missing"
            )
        statuses.remove("*")
        statuses.update(expected - {"draft", "archived"})
    if (
        required_statuses is not None
        and "*" not in statuses
        and (not expected or not expected.issubset(statuses))
    ):
        raise ValueError(
            f"{entry['role']}: incomplete Status placement declarations"
        )
    return statuses


def _placement_bindings(rows, rules, sources):
    generic_source = None
    for row in rows:
        body = row["_content_bytes"].decode("utf-8")
        for rule in parse_placement_claim(body) or ():
            source = row["id"]
            if rule["kind"] == "role_root":
                if generic_source is not None:
                    raise ValueError(
                        "Duplicate generic Role placement template"
                    )
                generic_source = source
                sources[source] = row
                continue
            role = None if rule["role"] is None else _name(rule["role"])
            status = "*" if rule["status"] == "*" else _name(rule["status"])
            if (role, status) in rules:
                raise ValueError(f"{source}: duplicate placement binding")
            rules[(role, status)] = (rule["base"], rule["folder"], source)
            sources[source] = row
    return generic_source


def _role_folders(
    generic_source, role_folders, declared_roles, requirement_rows, sources
):
    folders = {}
    if generic_source is not None:
        if not role_folders or (
            declared_roles is not None
            and {_name(role) for role in role_folders}
            != {_name(role) for role in declared_roles}
        ):
            raise ValueError("Role order declarations are incomplete")
        by_id = {row["id"]: row for row in requirement_rows}
        for role, (folder, source) in role_folders.items():
            folders[_name(role)] = {
                "role": role,
                "folder": folder,
                "source": source,
            }
            sources[source] = by_id[source]
    elif role_folders:
        raise ValueError("Generic Role placement template is missing")
    return folders
