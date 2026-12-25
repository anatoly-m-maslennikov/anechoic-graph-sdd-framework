"""Decode the literal typed Studio EndpointIdentity without evaluating Lean."""

import re

OWNER = {
    "engineRuntime": "C201",
    "dbServer": "C202",
    "sourceLoaders": "C203",
    "processors": "C204",
    "apiBackend": "C206",
    "mcp": "C207",
    "dbAdapter": "C209",
    "fileAdapter": "C210",
    "anechoicLoader": "C211",
    "projectModel": "C213",
    "projectStructure": "C214",
    "atomProjection": "C217",
    "atomLifecycle": "C218",
    "workbench": "C221",
}
PREAMBLE = re.compile(
    r"(?:import|open) [A-Za-z][\w.]*(?: [A-Za-z][\w.]*)*(?: \([A-Za-z][\w.]*\))?"
)
IDENTITY = re.compile(
    r'def endpoint_identity : EndpointIdentity := ⟨\.(\w+), "([a-z][A-Za-z0-9_]*)", '
    r"(none|some \.(runtime_start_stop|background|end_user_request|service))⟩"
)
IDENTIFIER = re.compile(r'def endpoint_id : String := "(EP[0-9]+)"')


def decode_typed_endpoint(body: str, source: str) -> dict[str, str]:
    lines = [line for line in body.split("\n") if line]
    if len(lines) >= 5 and lines[0] == "```lean" and lines[-1] == "```":
        identity = IDENTITY.fullmatch(lines[-3])
        key = IDENTIFIER.fullmatch(lines[-2])
        if (
            identity
            and key
            and all(PREAMBLE.fullmatch(line) for line in lines[1:-3])
        ):
            owner = OWNER.get(identity[1])
            if owner is not None:
                fields = {"id": key[1], "name": identity[2], "owner": owner}
                if flow := identity[4]:
                    fields["flow"] = flow
                return fields
    raise ValueError(f"Unsupported C214 typed Endpoint Identity at {source}")
