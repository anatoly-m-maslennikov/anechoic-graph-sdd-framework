"""Compare a bounded SPEC activation source projection with Lean endpoints."""

import argparse
import ast
import json
import os
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


LIFECYCLE = (
    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/"
    "FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates"
)
ARCHIVE = Path(LIFECYCLE, "replacement/native_replacement_promotion.py")
ACTIVATION = Path(LIFECYCLE, "spec/native_spec_activation.py")


def function(root, path, name):
    tree = ast.parse((root / path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise ValueError(f"{path} has no {name}")


def project(node, calls, reviewed_shape):
    """Bind the actual target expressions and require the reviewed flow."""
    effects = []
    for call in (
        item for item in ast.walk(node) if isinstance(item, ast.Call)
    ):
        action = calls.get(ast.unparse(call.func))
        if action is None or len(call.args) < 2:
            continue
        effects.append((call.lineno, action, ast.unparse(call.args[1])))
        call.args[1] = ast.Constant(None)
    if (
        sha256(ast.dump(node, show_empty=True).encode()).hexdigest()
        != reviewed_shape
    ):
        raise ValueError(f"{node.name} has unsupported control flow")
    return sorted(effects)


def bind(effects, roles, path):
    for line, action, expression in effects:
        if expression not in roles:
            raise ValueError(f"{path}:{line} unresolved target {expression}")
        yield f".{action} {roles[expression]}", f"{path}:{line}"


def activation_steps(root):
    archive = function(root, ARCHIVE, "_archive_replacements")
    activation = function(root, ACTIVATION, "_write_activation")
    archive_effects = project(
        archive,
        {"common.write_destination": "create", "effects.remove": "remove"},
        "2842bee64b17682dd36be55667446d2b67105ab83f8396d426693354c3944855",
    )
    activation_effects = project(
        activation,
        {
            "host.common.write_destination": "create",
            "host.effects.remove": "remove",
        },
        "7cb6991c5eea7e7d5110fd7d6c3f27d0739c6c0ad14fd35f04e33a573020e39a",
    )
    # The case supplies two distinct admitted predecessors. The archive
    # helper revalidates each predecessor before its filesystem effects.
    for index in range(2):
        yield ".check", f"{ARCHIVE}:{archive.lineno} predecessor {index}"
        yield from bind(
            archive_effects,
            {
                "path": f"(.predecessor {index})",
                "archive_path": f"(.archive {index})",
                "selection.manifest_path": ".unrelated",
            },
            ARCHIVE,
        )
    yield from bind(
        activation_effects,
        {
            "path": ".source",
            "destination": ".destination",
            "selection.manifest_path": ".unrelated",
        },
        ACTIVATION,
    )


def lean_report(lean, steps):
    endpoint = (
        Path(__file__).with_name("Promotion.lean").read_text(encoding="utf-8")
    )
    definition = "def implementation : List Step := [" + ", ".join(steps) + "]"
    with TemporaryDirectory() as folder:
        source = Path(folder, "Compare.lean")
        source.write_text(
            endpoint
            + "\n"
            + definition
            + "\n"
            + "#eval IO.println (report implementation).compress\n",
            encoding="utf-8",
        )
        run = subprocess.run(
            [lean, str(source)],
            capture_output=True,
            text=True,
            check=True,
            timeout=runtime_timeout("build"),
        )
    return json.loads(run.stdout)


def compare(root, lean):
    actions, locations = zip(*activation_steps(root), strict=True)
    report = lean_report(lean, actions)
    return {
        name: [
            {
                "step": index + 1,
                "action": actions[index],
                "path": locations[index],
            }
            for index in indices
        ]
        for name, indices in report.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--lean", default=os.environ.get("LEAN_BIN") or "lean")
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.checkout, args.lean), indent=2))
    except subprocess.CalledProcessError as error:
        parser.exit(
            2, f"Lean comparison unverified: {error.stdout}{error.stderr}"
        )
    except (
        OSError,
        ValueError,
        SyntaxError,
        subprocess.SubprocessError,
    ) as error:
        parser.exit(2, f"Promotion comparison unverified: {error}\n")


if __name__ == "__main__":
    main()
