"""Change the Status scalar in one carrier without reserializing it."""

import re

import yaml
from yaml.nodes import MappingNode, ScalarNode


def renamed_status_bytes(raw, old, new):
    text = raw.decode()
    front = re.match(r"\A---\r?\n(.*?)^---\r?\n", text, re.M | re.S)
    if front is None:
        raise ValueError("Ticket migration requires a carrier Header")
    node = _value(
        _value(yaml.compose(front[1], Loader=yaml.SafeLoader), "state"),
        "status",
    )
    if not isinstance(node, ScalarNode) or node.value != old:
        raise ValueError("Ticket Status changed after selection")
    start = front.start(1) + node.start_mark.index
    finish = front.start(1) + node.end_mark.index
    style = node.style if node.style in {"'", '"'} else ""
    return (text[:start] + style + new + style + text[finish:]).encode()


def _value(mapping, key):
    if isinstance(mapping, MappingNode):
        matches = [value for name, value in mapping.value if name.value == key]
        if len(matches) == 1:
            return matches[0]
    raise ValueError(f"Ticket carrier requires exactly one {key} field")
