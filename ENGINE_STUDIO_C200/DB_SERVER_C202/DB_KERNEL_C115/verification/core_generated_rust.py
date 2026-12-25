"""Extract the live C202 arity rule and generate native/Aeneas oracle tests."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

CRATE = Path(__file__).resolve().parents[1]
STUDIO = CRATE.parents[1]
FORMAL = (
    STUDIO.parent / "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN"
)
AUTOFORM_PIN = "2aea8bee73d176b659c1f77e70e8de6799abec76"
MODULE = "CoreGeneratedArity"


def run(argv, *, cwd=None, env=None, allow_failure=False, timeout=300):
    result = subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        timeout=timeout,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if not allow_failure and result.returncode:
        raise RuntimeError(
            f"{argv[0]} exited {result.returncode}:\n{result.stdout}"
        )
    return result


def required_directory(name):
    if not os.environ.get(name):
        raise ValueError(f"Rust translation blocked: set {name}")
    path = Path(os.environ[name]).resolve(strict=True)
    if not path.is_dir():
        raise ValueError(f"{name} must be a directory")
    return path


def join_paths(*paths):
    return os.pathsep.join(str(path) for path in paths if path)


def compile_db_spec(lean, package, overlay, env):
    # Rebuild the checked rule and its Beta dependencies from the candidate,
    # not from a previous Stage 1 scratch directory. C213 remains the pin.
    roots = [
        FORMAL / name
        for name in ("programmatic-spec", "programmatic-endpoints")
    ]
    built, visiting = set(), set()
    env = {**env, "LEAN_PATH": join_paths(overlay, package)}

    def compile_module(module):
        if module in visiting:
            raise ValueError(f"Cycle in DB spec imports: {module}")
        relative = Path(*module.split(".")).with_suffix(".lean")
        root = next(
            (root for root in roots if (root / relative).is_file()), None
        )
        if module in built or root is None:
            return  # Lean resolves non-Beta dependencies from the C213 package.
        visiting.add(module)
        for line in (root / relative).read_text(encoding="utf-8").splitlines():
            match = re.fullmatch(r"import ([A-Za-z0-9_.]+)", line)
            if match:
                compile_module(match[1])
        output = (overlay / relative).with_suffix(".olean")
        output.parent.mkdir(parents=True, exist_ok=True)
        run(
            [lean, "-DwarningAsError=true", "-o", output, relative],
            cwd=root,
            env=env,
        )
        visiting.remove(module)
        built.add(module)

    compile_module("DbAdapter")


def verify(lean, package, work):
    autoform = required_directory("AUTOFORM_HOME")
    project = required_directory("AUTOFORM_RUST_LEAN_PROJECT")
    aeneas = required_directory("AENEAS_HOME")
    if (
        run(["git", "-C", autoform, "rev-parse", "HEAD"]).stdout.strip()
        != AUTOFORM_PIN
    ):
        raise ValueError(
            "Rust translation requires the pinned Autoform checkout"
        )
    if run(
        ["git", "-C", autoform, "diff", "--quiet", "HEAD"], allow_failure=True
    ).returncode:
        raise ValueError("Pinned Autoform checkout has modified tracked files")
    env = {
        **os.environ,
        "PATH": join_paths(lean.parent, aeneas, os.environ.get("PATH")),
        "PYTHONPATH": str(autoform / "src"),
    }
    env.pop("LEAN_PATH", None)
    library = work / "source"
    (library / "src").mkdir(parents=True)
    source = CRATE / "src/c202/execute_query/write_statement_count.rs"
    payload = source.read_bytes()
    (library / "src/lib.rs").write_bytes(payload)
    (library / "Cargo.toml").write_text(
        '[package]\nname = "c202_write_statement_count"\n'
        'version = "0.1.0"\nedition = "2024"\n',
        encoding="utf-8",
    )
    workspace = work / "autoform"
    result = run(
        [
            sys.executable,
            "-B",
            "-m",
            "autoform",
            "--workspace",
            workspace,
            "source",
            library,
            MODULE,
            "--lang",
            "rust",
            "--rust-lean-project",
            project,
        ],
        env=env,
    )
    print(result.stdout, end="")
    evidence = workspace / "artifacts/pipeline" / MODULE
    conformance = json.loads((evidence / "conformance.json").read_text())
    ledger = json.loads((evidence / f"ledger-{MODULE}.json").read_text())
    pins = json.loads((evidence / "rust-provenance.json").read_text())[
        "matches_pins"
    ]
    checked = conformance["kernel_checked"]
    if (
        not pins
        or not all(pins.values())
        or ledger["holes"] != 0
        or ledger["holeFree"] != 1
        or conformance["agree"] != conformance["total"]
        or conformance["total"] <= 0
        or conformance["divergences"] != 0
        or conformance["inconclusive"] != 0
        or checked["proved"] != checked["emitted"]
        or checked["proved"] <= 0
    ):
        raise ValueError(
            "Rust generated conformance had unpinned tools, holes, divergences, or unproved cases"
        )

    overlay = work / "lean"
    overlay.mkdir()
    compile_db_spec(lean, package, overlay, env)
    model = overlay / "AutoformRust/C202WriteStatementCount.lean"
    model.parent.mkdir()
    shutil.copyfile(evidence / f"aeneas-{MODULE}.lean", model)
    lake_path = run(
        [lean.with_name("lake"), "env", "printenv", "LEAN_PATH"],
        cwd=project,
        env=env,
    ).stdout.strip()
    proof_env = {**env, "LEAN_PATH": join_paths(overlay, package, lake_path)}
    run(
        [
            lean,
            "--root=" + str(overlay),
            "-DwarningAsError=true",
            "-o",
            model.with_suffix(".olean"),
            model,
        ],
        cwd=overlay,
        env=proof_env,
    )
    proof = CRATE / "verification/WriteStatementCountComparison.lean"
    checked_proof = run(
        [lean, "-DwarningAsError=true", proof], cwd=overlay, env=proof_env
    )
    if "sorryAx" in checked_proof.stdout:
        raise ValueError("Unexpected sorry in the universal Rust arity proof")
    # A wrong two-statement ordinary verdict must fail against the same fresh
    # translation. Reject a proof failure, not an import or setup failure.
    old = "write_statement_count_allowed 2#u32 false = .ok false"
    text = proof.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise ValueError("Rust negative control requires one boundary example")
    wrong = work / "WrongArity.lean"
    wrong.write_text(
        text.replace(
            old, "write_statement_count_allowed 2#u32 false = .ok true"
        ),
        encoding="utf-8",
    )
    rejected = run(
        [lean, "-DwarningAsError=true", wrong],
        cwd=overlay,
        env=proof_env,
        allow_failure=True,
    )
    if rejected.returncode <= 0 or not all(
        marker in rejected.stdout
        for marker in (
            "Tactic `rfl` failed",
            "writeStatementCountAllowed",
            "Result.ok true",
        )
    ):
        raise RuntimeError(
            f"Rust arity validator did not reject the wrong expected result:\n{rejected.stdout}"
        )
    return {
        "engine": "Charon/Aeneas",
        "source_sha256": hashlib.sha256(payload).hexdigest(),
        "autoform": AUTOFORM_PIN,
        "pins": pins,
        "seed": conformance["seed"],
        "generated_agreements": conformance["agree"],
        "kernel_checked_cases": checked["proved"],
        "universal_helper_proof": True,
        "negative_controls": ["ordinary_two_statement_allowed"],
        "scope": "C202 pure u32 arity helper; not grant authentication, SQL or server behavior",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lean", type=Path, required=True)
    parser.add_argument(
        "--package", type=Path, required=True, help="verified C213 package"
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(
        prefix="core-rust-translation-"
    ) as temporary:
        evidence = verify(
            args.lean.resolve(strict=True),
            args.package.resolve(strict=True),
            Path(temporary).resolve(),
        )
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(evidence, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(
        f"PASS {evidence['generated_agreements']} Rust/Aeneas cases and a universal arity proof"
    )


if __name__ == "__main__":
    main()
