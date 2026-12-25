"""Parse TOML settings without choosing a schema or read policy."""

import tomllib
from typing import Any


def parse_settings_carrier(raw: bytes) -> dict[str, Any]:
    return tomllib.loads(raw.decode("utf-8"))
