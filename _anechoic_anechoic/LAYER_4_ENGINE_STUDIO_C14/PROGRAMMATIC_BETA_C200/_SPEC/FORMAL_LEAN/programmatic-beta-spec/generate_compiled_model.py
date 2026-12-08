"""Emit Lean declarations from a C75 compiled Model descriptor."""

import argparse
import ast
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path


# Each Lean implementation is paired with the source of its C75 check.
CHECKS = {
    ("Atom", "check_atom_identity"): "ef9bdad6088ec9dfc0fa994f88d86bad9eed02e5eafed6af4a65dc232867c0cb",
    ("ProjectManifest", "check_project_manifest"): "0758b3a329575235a081709eba281599085edd97c7f7931d9f73dc9ea648954d",
    ("Purpose", "check_purpose"): "95131f235543159de2c967fc9ffd5ea53136bada60ca04a309d00d52e1970167",
    ("Contract", "check_contract"): "799c61d11b471b0fdb38d1c86056cf6fb06bacfa5f13ce23f642b9d87721a7b7",
    ("ComponentSeedManifest", "check_component_seed_manifest"): "d3412d209a9015e63d94738d98a54498e1ff9f728e4819930c14820dc123e41a",
    ("ComponentManifest", "check_component_manifest"): "9ff79b528dc15d0598bb47b4d83c1e83cf88b042b0991c45775722c8b7f19a5d",
}


def lean_string(value):
    if any(ord(char) < 32 and char not in "\t\n\r" or 0xD800 <= ord(char) <= 0xDFFF
           for char in value):
        points = ", ".join(f"Char.ofNat {ord(char)}" for char in value)
        return f"(String.ofList [{points}])"
    return json.dumps(value, ensure_ascii=False)


def json_term(value):
    if value is None:
        return ".null"
    if isinstance(value, bool):
        return f'.bool {"true" if value else "false"}'
    if isinstance(value, str):
        return f".str {lean_string(value)}"
    if isinstance(value, (int, Decimal)):
        sign, digits, exponent = Decimal(value).as_tuple()
        mantissa = (-1 if sign else 1) * int("".join(map(str, digits)))
        if exponent > 0:
            mantissa *= 10**exponent
        return f".num ⟨{mantissa}, {max(0, -exponent)}⟩"
    if isinstance(value, list):
        return ".arr #[" + ", ".join(map(json_term, value)) + "]"
    if isinstance(value, dict):
        return "Json.mkObj [" + ", ".join(map(json_field, value.items())) + "]"
    raise ValueError(f"Unsupported descriptor value of type {type(value).__name__}")


def json_field(entry):
    key, value = entry
    return f"({lean_string(key)}, {json_term(value)})"


def declaration_row(row):
    subject, binding = row
    kind = binding["kind"]
    if kind == "entity":
        arguments = binding["arguments"]
        if arguments.get("entity_kind") == "Property" or arguments.get("relation_name") == "IS_PROPERTY_OF":
            kind = "property"
        else:
            kind = "node"
    elif kind != "relation":
        raise ValueError(f"Unsupported declaration kind {kind!r} at {subject}")
    return f"⟨{lean_string(subject)}, .{kind}, {json_term(binding)}⟩"


def relation_row(entry):
    name, (arguments, reversed_direction) = entry
    if not isinstance(reversed_direction, bool):
        raise ValueError(f"Invalid relation direction for {name}")
    reversed_term = "true" if reversed_direction else "false"
    return f"⟨{lean_string(name)}, {json_term(arguments)}, {reversed_term}⟩"


def instance_check(row):
    entity, name, subject, source = row
    definitions = [node for node in ast.parse(source).body
                   if isinstance(node, ast.FunctionDef) and node.name == name]
    if len(definitions) != 1:
        raise ValueError(f"{entity}.{name} requires one verification function")
    function_source = ast.get_source_segment(source, definitions[0])
    digest = sha256(function_source.encode("utf-8")).hexdigest()
    if digest != CHECKS.get((entity, name)):
        raise ValueError(f"{entity}.{name} needs a Lean implementation for source {digest}")
    fields = ", ".join(map(lean_string, (entity, name, subject, source)))
    return f"⟨{fields}, CurrentChecks.{name}⟩"


def rows(values, render):
    return ",\n    ".join(map(render, values))


def array_chunks(name, term_type, values, render):
    definitions = []
    names = []
    for index in range(0, len(values), 32):
        chunk = f"{name}_{index // 32}"
        names.append(chunk)
        terms = rows(values[index:index + 32], render)
        definitions.append(f"private def {chunk} : Array {term_type} := #[\n    {terms}]")
    return definitions, " ++ ".join(names) or "#[]"


def generate(descriptor):
    model = json.loads(descriptor, parse_float=Decimal)
    bindings = model.pop("bindings")
    if model["binding_schema"] != 1 or set(bindings) != {"declarations", "endpoints", "checks"}:
        raise ValueError("Unsupported compiled Model binding schema")

    source_defs, source_rows = array_chunks("source_rows", "Json", model.pop("declarations"), json_term)
    declaration_defs, declarations = array_chunks(
        "declaration_rows", "Declaration", bindings["declarations"], declaration_row
    )
    relation_defs, relations = array_chunks(
        "relation_rows", "RelationBinding", list(bindings["endpoints"].items()), relation_row
    )
    definitions = "\n\n".join(source_defs + declaration_defs + relation_defs)
    descriptor_fields = rows(model.items(), json_field)
    return f"""-- Generated by generate_compiled_model.py from the C75 descriptor.
import anechoic_model

namespace Anechoic.Programmatic.Model

open Lean

set_option maxRecDepth 8192
set_option maxHeartbeats 8000000

{definitions}

def compiled_model : CompiledModel := {{
  descriptor_sha256 := "{sha256(descriptor).hexdigest()}"
  fields := [
    {descriptor_fields},
    ("declarations", .arr ({source_rows}))]
  declarations := {declarations}
  relations := {relations}
  checks := #[
    {rows(bindings["checks"], instance_check)}] }}

end Anechoic.Programmatic.Model
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("descriptor", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(generate(args.descriptor.read_bytes()), encoding="utf-8")


if __name__ == "__main__":
    main()
