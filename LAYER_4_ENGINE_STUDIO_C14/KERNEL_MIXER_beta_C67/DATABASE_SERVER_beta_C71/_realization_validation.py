"""Validate Realization Graph findings."""

import json


def state_json(inputs, events, violations, status, nodes, reject_constant):
    try:
        decoded = [
            json.loads(value, parse_constant=reject_constant)
            if value is not None
            else None
            for value in (inputs, events, violations)
        ]
    except ValueError, TypeError:
        raise ValueError("Invalid state finding JSON") from None
    witness, events, violations = decoded
    if (
        (witness is not None and not isinstance(witness, dict))
        or not isinstance(events, list)
        or not isinstance(violations, list)
        or (status in ("unresolved", "unreachable") and violations)
    ):
        raise ValueError("Invalid state finding JSON shape")
    if status in ("declaredNoOp", "deadEnd", "hasEffects") and witness is None:
        raise ValueError("Missing state finding witness")
    _validate_events(events, nodes)
    _validate_violations(violations, events)


def _validate_events(events, nodes):
    for event in events:
        if (
            not isinstance(event, dict)
            or set(event)
            not in (
                {"kind", "target", "name", "line"},
                {"kind", "target", "name", "line", "sourcePath"},
            )
            or (
                "sourcePath" in event
                and (
                    not isinstance(event["sourcePath"], str)
                    or not event["sourcePath"]
                    or (node := nodes.get("module:" + event["sourcePath"]))
                    is None
                    or node[1] != "module"
                    or node[3] != event["sourcePath"]
                )
            )
            or type(event["line"]) is not int
            or event["line"] < 1
            or not isinstance(event["name"], str)
            or not isinstance(event["target"], str)
            or not (
                (
                    event["kind"] == "output"
                    and event["target"] == event["name"] == ""
                )
                or (
                    event["kind"] in ("read", "write")
                    and event["target"] in ("local", "ambient")
                    and event["name"]
                )
            )
        ):
            raise ValueError("Invalid state event")


def _validate_violations(violations, events):
    for violation in violations:
        if (
            not isinstance(violation, dict)
            or set(violation)
            not in (
                {"index", "kind", "target", "name", "line"},
                {"index", "kind", "target", "name", "line", "sourcePath"},
            )
            or type(violation["index"]) is not int
            or not 0 <= violation["index"] < len(events)
            or {
                key: value
                for key, value in violation.items()
                if key != "index"
            }
            != events[violation["index"]]
        ):
            raise ValueError("Invalid state violation")


def _validate_units(graph, nodes):
    units = {row[0]: row for row in graph["code_units"]}
    if len(units) != len(graph["code_units"]) or len(
        {tuple(row) for row in graph["code_unit_calls"]}
    ) != len(graph["code_unit_calls"]):
        raise ValueError("Duplicate code unit identity")
    for key, module, kind, name, line, column in units.values():
        if (
            not key
            or module not in nodes
            or nodes[module][1] != "module"
            or kind not in ("class", "function", "method")
            or not name
            or line < 1
            or column < 0
        ):
            raise ValueError("Invalid code unit")
    for source, target, line, column in graph["code_unit_calls"]:
        if (
            source not in units
            or target not in units
            or units[source][2] not in ("function", "method")
            or units[target][2] not in ("function", "method")
            or line < 1
            or column < 0
        ):
            raise ValueError("Invalid code unit call")


def _validate_access(graph, nodes):
    for source, path, line, column, _written, status, _reason in graph[
        "code_access_findings"
    ]:
        node = nodes.get(source)
        if (
            node is None
            or node[1] != "module"
            or source != "module:" + path
            or node[3] != path
            or (line is not None and line < 1)
            or (column is not None and column < 0)
            or status
            not in (
                "denied",
                "uncertain",
                "declared_bypass",
                "undeclared_bypass",
            )
        ):
            raise ValueError("Invalid code access finding endpoint or value")


def _validate_antipatterns(graph, nodes):
    for path, line, column, rule, status, _detail in graph[
        "antipattern_findings"
    ]:
        node = nodes.get("module:" + path)
        if (
            node is None
            or node[1] != "module"
            or node[3] != path
            or line < 1
            or column < 0
            or rule
            not in (
                "python_import_order",
                "python_context_restoration",
                "web_module_evaluation",
                "typescript_runtime_import",
                "web_exported_state",
            )
            or status not in ("confirmed", "unresolved")
        ):
            raise ValueError("Invalid anti-pattern finding")


def _validate_state(graph, nodes, state_json):
    for row in graph["state_effect_findings"]:
        (
            source,
            path,
            language,
            action,
            line,
            inputs,
            status,
            dead_end,
            events,
            violations,
            _,
        ) = row
        node = nodes.get(source)
        if (
            node is None
            or node[1] != "module"
            or source != "module:" + path
            or node[3] != path
            or node[2] != language
            or language not in ("python", "javascript", "typescript")
            or not action
            or line < 1
            or status
            not in (
                "unresolved",
                "unreachable",
                "declaredNoOp",
                "deadEnd",
                "hasEffects",
            )
            or dead_end != (status == "deadEnd")
        ):
            raise ValueError("Invalid state finding endpoint or value")
        state_json(inputs, events, violations, status, nodes)


def validate_findings(graph, nodes, state_json):
    _validate_access(graph, nodes)
    _validate_antipatterns(graph, nodes)
    _validate_state(graph, nodes, state_json)


def _validate_endpoints(graph, nodes, occurrences, components):
    for node in nodes.values():
        if (
            not node[0]
            or node[6] not in (None, "Test Package")
            or (node[6] and node[1] != "package")
        ):
            raise ValueError("Invalid graph node")
        if node[5] is not None and (
            node[5] not in nodes or nodes[node[5]][1] != "package"
        ):
            raise ValueError("Missing package node")
    for row in occurrences.values():
        if (
            not row[0]
            or row[1] not in nodes
            or (row[2] is not None and row[2] not in nodes)
        ):
            raise ValueError("Missing occurrence endpoint")
    for source, target, occurrence, _ in graph["edges"]:
        if (
            source not in nodes
            or target not in nodes
            or occurrence not in occurrences
        ):
            raise ValueError("Missing import edge endpoint")
    for source, target in graph["test_edges"]:
        if (
            source not in nodes
            or nodes[source][1] != "package"
            or (
                target not in components
                and (target not in nodes or nodes[target][1] != "package")
            )
        ):
            raise ValueError("Missing test edge endpoint")
