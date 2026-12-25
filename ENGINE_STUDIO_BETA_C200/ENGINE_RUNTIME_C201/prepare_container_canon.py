"""Build the named beta_canon Docker context with Linux Lean inside OrbStack."""

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

STUDIO = Path("ENGINE_STUDIO_BETA_C200")
BLUEPRINT = Path(
    "_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/_SPEC/FORMAL_LEAN"
)
IMPORT = re.compile(r"^(?:(?:public|meta)\s+)*import\s+(\S+)", re.MULTILINE)
SCHEMA_ATOMS = (
    "5853",
    "5855",
    "5865",
    "5880",
    "5881",
    "5882",
    "5884",
    "5885",
    "5886",
    "5887",
    "5888",
    "5908",
    "5909",
    "5910",
)
NON_ACTIVE_FOLDERS = {"01_draft", "02_ready", "09_archived"}
STATUS = re.compile(r"^  status: ([a-z_]+)$", re.MULTILINE | re.IGNORECASE)


def run(*argv, **options):
    env = dict(options.pop("env", os.environ))
    env.pop("ANECHOIC_BETA_INCLUDE_DRAFTS", None)
    subprocess.run(argv, check=True, env=env, **options)


def build_formal(studio_formal, studio_atoms, lean, rules, model, out, work):
    endpoints, spec = (
        studio_formal / name
        for name in ("programmatic-beta-endpoints", "programmatic-beta-spec")
    )
    generated = work / "CurrentFormalHashesDDL.lean"
    with generated.open("w", encoding="utf-8") as stream:
        run(
            sys.executable,
            "-B",
            endpoints / "stage_one_ddl.py",
            studio_atoms,
            "--hash-view",
            stdout=stream,
        )
    out.mkdir()
    env = {
        **os.environ,
        "LEAN_PATH": os.pathsep.join(map(str, (out, rules, model))),
        "LEAN_ABORT_ON_PANIC": "1",
    }
    done = set()
    visiting = set()

    def compile_module(name):
        if name in done:
            return
        if name in visiting:
            raise ValueError(f"Circular formal import: {name}")
        relative = Path(*name.split("."))
        candidates = (
            (generated,)
            if name == "CurrentFormalHashesDDL"
            else tuple(
                base / relative.with_suffix(".lean")
                for base in (endpoints, spec)
            )
        )
        available = [path for path in candidates if path.is_file()]
        if not available:
            return
        (path,) = available
        visiting.add(name)
        for imported in IMPORT.findall(path.read_text(encoding="utf-8")):
            compile_module(imported)
        target = out / relative.with_suffix(".olean")
        target.parent.mkdir(parents=True, exist_ok=True)
        root = next(
            base
            for base in (endpoints, spec, work)
            if path.is_relative_to(base)
        )
        run(
            lean,
            f"--root={root}",
            "-DwarningAsError=true",
            "-o",
            target,
            path,
            env=env,
        )
        visiting.remove(name)
        done.add(name)

    compile_module("AtomProjectionScoped")
    print(f"PASS built {len(done)} Linux C217 formal modules", flush=True)


def hash_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def is_active_schema_atom(path, studio):
    if (
        NON_ACTIVE_FOLDERS.intersection(path.relative_to(studio).parts[:-1])
        or path.is_symlink()
    ):
        return False
    front, delimiter, _ = path.read_text(encoding="utf-8").partition("\n---\n")
    return bool(
        delimiter
        and front.startswith("---\n")
        and STATUS.findall(front) == ["active"]
    )


def stage_schema(studio, destination):
    for number in SCHEMA_ATOMS:
        candidates = [
            path
            for path in studio.rglob(f"AN-S-{number}-SWE-TABLE_DDL--*.md")
            if is_active_schema_atom(path, studio)
        ]
        if len(candidates) != 1:
            raise ValueError(
                f"Expected one Active table declaration AN-S-{number}, found {len(candidates)}"
            )
        (path,) = candidates
        target = destination / path.relative_to(studio)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


def prepare(repo, lean_root, output, work, *, verified_model=None):
    lean = lean_root / "bin/lean"
    run(lean, "--version")
    studio = repo / "_anechoic_anechoic" / STUDIO
    formal = studio / "_SPEC/FORMAL_LEAN"
    engine = repo / STUDIO / "PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine"
    work.mkdir()
    output.mkdir()
    model, model_package = output / "model.json", output / "model-package"
    if verified_model is None:
        run(
            sys.executable,
            "-B",
            engine / "verify.py",
            lean,
            model,
            "--blueprint",
            repo / BLUEPRINT,
            "--package-dir",
            model_package,
            "--compile-only",
        )
    else:
        shutil.copy2(
            verified_model / "model.json", model, follow_symlinks=False
        )
        shutil.copytree(
            verified_model / "model-package", model_package, symlinks=True
        )
        if (
            model.is_symlink()
            or (model_package / "effective_project_model.olean").exists()
        ):
            raise ValueError("Expected a regular Canonical Model export")
        run(
            sys.executable,
            "-B",
            "-c",
            "import subprocess, sys; from pathlib import Path; from model_build_receipt import require_model_build; "
            "model, package, lean = map(Path, sys.argv[1:]); "
            'print(require_model_build(model, package, subprocess.check_output([lean, "--version"], text=True).strip()))',
            model,
            model_package,
            lean,
            cwd=engine,
        )
    rule_logs = work / "rules"
    run(
        sys.executable,
        "-B",
        formal / "policy-library/verify.py",
        lean,
        "--report-dir",
        rule_logs,
    )
    rules = output / "rule-package"
    baseline = rule_logs / "runs/baseline"
    for path in sorted(baseline.rglob("*.olean")):
        target = rules / path.relative_to(baseline)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    build_formal(
        formal,
        studio,
        lean,
        rules,
        model_package,
        output / "formal-package",
        work,
    )
    stage_schema(studio, output / "atoms")
    shutil.copytree(
        lean_root,
        output / "lean",
        symlinks=True,
        ignore=shutil.ignore_patterns(".DS_Store"),
    )
    inventory = [
        f"{hash_file(path)}  {path.relative_to(output)}"
        for path in sorted(output.rglob("*"))
        if path.is_file() and path.name != ".DS_Store"
    ]
    (output / "SHA256SUMS").write_text(
        "\n".join(inventory) + "\n", encoding="utf-8"
    )
    print(f"PASS prepared context: {len(inventory)} hashed files", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("repo", "lean_root", "output", "work"):
        parser.add_argument(argument, type=Path)
    parser.add_argument(
        "--verified-model",
        type=Path,
        help="Reuse an existing Linux C213 export with an exact matching receipt",
    )
    args = parser.parse_args()
    prepare(
        args.repo.resolve(strict=True),
        args.lean_root.resolve(strict=True),
        args.output.resolve(),
        args.work.resolve(),
        verified_model=args.verified_model.resolve(strict=True)
        if args.verified_model
        else None,
    )
