"""Decode an authored ImportIdentity without loading the imported module."""

import json
import re

_STRING = r'"(?:[^"\\\n]|\\.)*"'
_DECLARATION = re.compile(
    r"```lean\nimport ImportManifest\n\nopen FormalSpec\n\n"
    r"namespace (?P<namespace>[A-Za-z][\w.]*)\n\n"
    r"def identity : ImportIdentity where\n"
    r"  registry := \.(?P<registry>npm|cratesIo|duckdbCommunity)\n"
    rf"  package := (?P<package>{_STRING})\n"
    rf"  moduleName := (?P<module>{_STRING})\n\n"
    r"end (?P=namespace)\n```"
)


def decode_typed_import(
    body: str, owner: str | None, source: str
) -> dict[str, str]:
    match = _DECLARATION.fullmatch(body)
    if (
        match is None
        or not isinstance(owner, str)
        or not re.fullmatch(r"C[0-9]+", owner)
    ):
        raise ValueError(
            f"Unsupported C214 typed Import Identity or owner at {source}"
        )
    try:
        package = json.loads(match["package"])
        module = json.loads(match["module"])
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid C214 Import literal at {source}") from error
    if not package.strip() or not module.strip():
        raise ValueError(f"Missing C214 Import package or module at {source}")
    return {
        "owner": owner,
        "registry": match["registry"],
        "package": package,
        "module_name": module,
    }
