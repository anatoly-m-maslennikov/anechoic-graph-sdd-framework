"""Read the authored Studio Component and its optional literal Endpoint roster."""

import json
import re
from typing import Any

from .typed_endpoint_identity import OWNER

_PREAMBLE = (
    "```lean\nimport StudioComponentIdentity\n\nopen Anechoic.Programmatic"
)
_ROSTER_IMPORT = "\nopen Anechoic.Programmatic.Endpoint (EndpointIdentity)"
_COMPONENT = re.compile(
    r"\ndef componentIdentity : AuthoredComponentIdentity where\n"
    r'  component_id := "(C[0-9]+)"\n'
    r'  parent := "(C[0-9]+)"\n'
    r'  name := ("(?:[^"\\\n]|\\.)*")\n'
    r"  ordered := (true|false)\n"
    r"  layer := (?:none|some [0-9]+)\n"
    r"  viewpoint_whitelist := (\[[^\n]*\])"
    r'(?:\n  order_number := some (-?[0-9]+)\n  execution := some "(In-Process|Process|Multi-Process)")?'
)
_ROSTER_HEADER = (
    "\ndef direct_endpoints : List (String × EndpointIdentity) :=\n"
)
_MEMBER = re.compile(
    r'\("(EP[0-9]+)", ⟨\.([A-Za-z][A-Za-z0-9]*), "([a-z][A-Za-z0-9_]*)", '
    r"(?:none|some \.(runtime_start_stop|background|end_user_request|service))⟩\)"
)


def _decode_roster(
    suffix: str, component: str, source: str
) -> list[dict[str, str]]:
    if not suffix.startswith(_ROSTER_HEADER):
        raise ValueError(
            f"Expected a typed Component Endpoint roster at {source}"
        )
    text = suffix[len(_ROSTER_HEADER) :].strip()
    if not (text.startswith("[") and text.endswith("]")):
        raise ValueError(f"Expected a literal Endpoint roster at {source}")
    entries = text[1:-1].strip()
    if not entries:
        return []
    members = []
    for entry in re.split(r"(?<=\)),\s*(?=\()", entries):
        match = _MEMBER.fullmatch(entry)
        if match is None or OWNER.get(match[2]) != component:
            raise ValueError(
                f"Invalid direct Endpoint identity or owner at {source}"
            )
        member = {"id": match[1], "name": match[3]}
        if flow := match[4]:
            member["flow"] = flow
        members.append(member)
    return members


def decode_typed_component(
    body: str, source: str
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    if not body.startswith(_PREAMBLE) or not body.endswith("\n```"):
        raise ValueError(
            f"Unsupported C214 typed Component Identity at {source}"
        )
    payload = body[len(_PREAMBLE) : -4]
    has_roster = payload.startswith(_ROSTER_IMPORT)
    if has_roster:
        payload = payload[len(_ROSTER_IMPORT) :]
    identity = _COMPONENT.match(payload.removeprefix("\n"))
    if identity is None:
        raise ValueError(
            f"Invalid literal typed Component Identity at {source}"
        )
    component, parent, name, ordered, flags, order_number, execution = (
        identity.groups()
    )
    try:
        name = json.loads(name)
        whitelist = json.loads(flags)
    except (UnicodeError, ValueError) as error:
        raise ValueError(
            f"Invalid typed Component literal at {source}"
        ) from error
    if not isinstance(whitelist, list) or not all(
        isinstance(flag, str) for flag in whitelist
    ):
        raise ValueError(f"Invalid typed Component viewpoint list at {source}")
    suffix = payload.removeprefix("\n")[identity.end() :]
    if not has_roster and suffix:
        raise ValueError(
            f"Unexpected text after typed Component Identity at {source}"
        )
    direct = _decode_roster(suffix, component, source) if has_roster else []
    order: dict[str, bool | int] = {"ordered": ordered == "true"}
    parameters: dict[str, Any] = {"order": order}
    if order_number is not None:
        order["number"] = int(order_number)
        parameters["execution"] = execution
    return {
        "id": component,
        "parent": parent,
        "name": name,
        "parameters": parameters,
    }, direct
