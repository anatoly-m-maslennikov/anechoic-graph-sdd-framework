"""Extract the actual Python Code Units in the Canon verification slice."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
from random import Random

from PROJECT_STRUCTURE_C214.structure_engine__shared import _stable_id


def source_bindings():
    base = Path(__file__).resolve().parent
    targets = (
        (
            "C213",
            "build_model",
            "PROJECT_MODEL_C213",
            "lean_engine/verify.py",
            "verify",
        ),
        (
            "C214",
            "compileStructure",
            "PROJECT_STRUCTURE_C214",
            "structure_engine__shared.py",
            "compile_structure",
        ),
        (
            "C215",
            "publishToBeGraph",
            "ARCHITECTURE_C215",
            "formal_spec_engine__shared.py",
            "compile_formal_specs",
        ),
    )
    rows = []
    for component, endpoint, folder, module, symbol in targets:
        relative = Path(folder, module)
        source = (base / relative).read_bytes()
        matches = [
            unit
            for unit in ast.parse(source, filename=str(relative)).body
            if isinstance(unit, ast.FunctionDef) and unit.name == symbol
        ]
        (unit,) = matches
        module_name = ".".join(Path(module).with_suffix("").parts)
        rows.append(
            {
                "component": component,
                "formal_endpoint": endpoint,
                "endpoint_id": None,
                "folder": folder,
                "path": relative.as_posix(),
                "module": module_name,
                "qualified_unit": symbol,
                "line": unit.lineno,
                "end_line": unit.end_lineno,
                "source_sha256": hashlib.sha256(source).hexdigest(),
                "evidence": "compiler Code Unit located",
            }
        )
    return rows


def identity_id_observations(seed=214):
    random = Random(seed)
    for prefix in ("C", "EP"):
        for _ in range(16):
            digits = str(random.getrandbits(32))
            for identifier in (
                prefix + digits,
                prefix,
                prefix + digits + "x",
                prefix + "١",
            ):
                yield prefix, identifier, _stable_id(identifier, prefix)


def lean_checks():
    print("import RealizationConformance\nopen RealizationConformance")
    for row in source_bindings():
        owner, folder, module, unit = (
            json.dumps(row[key])
            for key in (
                "component",
                "folder",
                "module",
                "qualified_unit",
            )
        )
        path = json.dumps(row["path"].split("/"))
        print(
            f"#guard let unit : CodeUnit := ⟨{path}, {module}, {unit}, {row['line']}, {row['end_line']}⟩;"
        )
        print(
            f'  matching_code_unit [⟨{owner}, [{folder}]⟩] [unit] ⟨"", {owner}, unit⟩'
        )
    observations = [
        f"({json.dumps(prefix)}, {json.dumps(identifier, ensure_ascii=False)}, {str(accepted).lower()})"
        for prefix, identifier, accepted in identity_id_observations()
    ]
    print(
        "#guard (["
        + ",\n  ".join(observations)
        + "]).all fun (stem, identifier, accepted) =>"
    )
    print("  StructureBuilder.valid_identity_id stem identifier == accepted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", action="store_true")
    if parser.parse_args().lean:
        lean_checks()
    else:
        print(json.dumps(source_bindings(), indent=2))
