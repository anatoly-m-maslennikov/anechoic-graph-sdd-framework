"""Decode the Header and Content of a native Markdown carrier."""

import re

import yaml
from yaml.events import AliasEvent, CollectionEndEvent, CollectionStartEvent


_SafeLoader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


class _HeaderLoader(_SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise ValueError("Header mappings require unique string keys")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def parse_carrier(raw, path):
    try:
        text = raw.decode()
        match = re.match(r"\A---\r?\n(.*?)^---\r?\n", text, re.M | re.S)
        if match is None or match.end() > 1024 * 1024:
            raise ValueError("Missing or oversized carrier Header")
        frontmatter = match[1]
        _check_yaml(frontmatter)
        header = yaml.load(frontmatter, Loader=_HeaderLoader)
        if not isinstance(header, dict):
            raise ValueError("Carrier Header must be a mapping")
    except (ValueError, yaml.YAMLError) as error:
        raise ValueError(f"Invalid Atom carrier {path}: {error}") from error
    return header, text[match.end() :]


def _check_yaml(frontmatter):
    depth = 0
    for event in yaml.parse(frontmatter, Loader=_SafeLoader):
        if isinstance(event, AliasEvent):
            raise ValueError("Carrier Header cannot use YAML aliases")
        if isinstance(event, CollectionStartEvent):
            depth += 1
        elif isinstance(event, CollectionEndEvent):
            depth -= 1
        if depth > 64:
            raise ValueError("Carrier Header exceeds the YAML nesting limit")
