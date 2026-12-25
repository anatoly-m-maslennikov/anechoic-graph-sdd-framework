"""Generate the closed native C201 startup release case from Active authority."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import yaml

_SCHEMA = "native-startup-release-cases/v1"
_RUNTIME_SPEC = (
    "_anechoic_anechoic/ENGINE_STUDIO_C200/_SWE/"
    "AN-S-5308-SWE-COMPONENT_DECLARATION--declare-engine-runtime.md"
)
_ENDPOINT_SPEC = (
    "_anechoic_anechoic/ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201/_SWE/"
    "AN-S-5330-SWE-DECLARED_PACKAGE--start-project.md"
)
_OWNER_CONTRACT = (
    "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN/"
    "programmatic-endpoints/OwnedSchemaSettlementChecks.lean"
)
_SIDECAR_CONTRACT = (
    "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN/"
    "programmatic-endpoints/C202C209SidecarChecks.lean"
)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source(root: Path, relative: str) -> dict[str, str]:
    path = root / relative
    if not path.is_file():
        raise ValueError(f"Active authority is unavailable: {relative}")
    return {"path": relative, "sha256": _digest(path)}


def _header(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    opening, marker, rest = text.partition("---\n")
    header, closing, _ = rest.partition("\n---\n")
    if opening or not marker or not closing:
        raise ValueError(f"Expected authored carrier header: {path}")
    try:
        value = yaml.safe_load(header)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid authored carrier header: {path}") from error
    if not isinstance(value, dict) or not isinstance(value.get("state"), dict):
        raise ValueError(f"Expected authored carrier state: {path}")
    return value


def _active(path: Path, atom_id: str, version: int) -> None:
    header = _header(path)
    state = header["state"]
    if (
        header.get("atom_id") != atom_id
        or state.get("status") != "active"
        or type(state.get("version")) is not int
        or state["version"] != version
    ):
        raise ValueError(f"Expected current Active authority {atom_id}@{version}: {path}")


def _binding_authority(root: Path, component: str, pin: str) -> dict[str, str]:
    atom_id, version = pin.split("@", 1)
    scope = root / "_anechoic_anechoic/ENGINE_STUDIO_C200" / component
    active = []
    for path in sorted(scope.rglob(f"{atom_id}[-@]*.md")):
        header = _header(path)
        if header.get("atom_id") == atom_id and header["state"]["status"] == "active":
            active.append(path)
    if len(active) != 1:
        raise ValueError(f"Expected exactly one Active carrier for {pin}")
    _active(active[0], atom_id, int(version))
    return _source(root, active[0].relative_to(root).as_posix())


def _owner_roster(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    match = re.search(
        r'#guard \["(?P<owners>C\d+", "C\d+", "C\d+)"\]\.all fun id =>',
        text,
    )
    if match is None:
        raise ValueError("The checked Lean schema-owner contract has no closed roster")
    owners = match.group("owners").split('", "')
    if len(set(owners)) != len(owners):
        raise ValueError("The checked Lean schema-owner roster is not unique")
    return owners


def _sidecar_bindings(root: Path, path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r'⟨\.(dbServer|dbAdapter), "([a-z_]+)", "(EP\d+)", "(AN-S-\d+@\d+)"⟩'
    )
    rows = pattern.findall(text)
    if len(rows) != 9 or len(set(rows)) != 9:
        raise ValueError("The checked Lean C202/C209 contract is not exactly nine bindings")
    bindings = []
    for component, name, endpoint_id, pin in rows:
        component_root = root / (
            "ENGINE_STUDIO_C200/DB_SERVER_C202/DB_KERNEL_C115/src/c202"
            if component == "dbServer"
            else "ENGINE_STUDIO_C200/LIBRARIES/DB_ADAPTER_C209"
        )
        candidates = [
            candidate
            for candidate in component_root.rglob(f"{name}__spec_bind.yaml")
            if f"- {pin}" in candidate.read_text(encoding="utf-8")
        ]
        if len(candidates) != 1:
            raise ValueError(f"Expected one checked binding carrier for {pin}")
        binding = candidates[0]
        expected_source = binding.parent / (
            "mod.rs" if component == "dbServer" else f"{name}__shared.py"
        )
        if not expected_source.is_file():
            raise ValueError(f"Checked carrier source is unavailable: {expected_source}")
        bindings.append(
            {
                "component": "C202" if component == "dbServer" else "C209",
                "endpoint": name,
                "endpoint_id": endpoint_id,
                "pin": pin,
                "active_authority": _binding_authority(
                    root,
                    "DB_SERVER_C202" if component == "dbServer" else "DB_ADAPTER_C209",
                    pin,
                ),
                "binding_path": str(binding.relative_to(root)),
                "binding_sha256": _digest(binding),
                "source_path": str(expected_source.relative_to(root)),
                "source_sha256": _digest(expected_source),
            }
        )
    return bindings


def generate(root: Path) -> dict:
    """Return the only native release case supported by checked Active authority."""
    root = root.resolve(strict=True)
    runtime = root / _RUNTIME_SPEC
    endpoint = root / _ENDPOINT_SPEC
    _active(runtime, "AN-S-5308", 9)
    _active(endpoint, "AN-S-5330", 2)
    owner_contract = root / _OWNER_CONTRACT
    sidecar_contract = root / _SIDECAR_CONTRACT
    owners = _owner_roster(owner_contract)
    if owners != ["C211", "C217", "C213"]:
        raise ValueError("Active C201 startup order disagrees with the checked Lean owner contract")
    runtime_text = runtime.read_text(encoding="utf-8")
    if 'setups.map (·.owner) != ["C211", "C217", "C213"]' not in runtime_text:
        raise ValueError("Active C201 authority does not preserve the checked owner roster")
    return {
        "schema": _SCHEMA,
        "cases": [
            {
                "case_id": "c201-issued-native-startup-grants",
                "command_module": (
                    "ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201."
                    "ENGINE_RUNTIME_C201__tests.native_startup_grants"
                ),
                "command_path": (
                    "ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201/"
                    "ENGINE_RUNTIME_C201__tests/native_startup_grants.py"
                ),
                "required_artifacts": ["c202_binary", "studio_atoms"],
                "authorities": [
                    _source(root, _RUNTIME_SPEC),
                    _source(root, _ENDPOINT_SPEC),
                    _source(root, _OWNER_CONTRACT),
                    _source(root, _SIDECAR_CONTRACT),
                ],
                "owner_roster": owners,
                "bindings": _sidecar_bindings(root, sidecar_contract),
            }
        ],
    }


def write_generated_case(root: Path, output: Path) -> None:
    output = output.resolve(strict=False)
    if output.exists():
        raise ValueError(f"Generated case artifact already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(generate(root), stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args(argv)
    try:
        write_generated_case(arguments.project_root, arguments.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
