"""Bind a Model export and a compiled C213 package from one verifier run."""

import hashlib
import json

RECEIPT = "model-build-receipt.json"
SCHEMA = "c213-model-build/v1"


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def package_hashes(package):
    files = {}
    for path in sorted(package.rglob("*")):
        if path.is_symlink():
            raise ValueError(
                f"C213 package contains a symlink: {path.relative_to(package)}"
            )
        if path.is_dir() or path == package / RECEIPT:
            continue
        if not path.is_file():
            raise ValueError(
                f"C213 package contains a non-file: {path.relative_to(package)}"
            )
        files[path.relative_to(package).as_posix()] = sha256(path)
    if "C213.olean" not in files:
        raise ValueError("C213 package is missing C213.olean")
    return files


def record_model_build(model, package, lean_version):
    """Called by the Model verifier only after export and package checks pass."""
    receipt = {
        "schema": SCHEMA,
        "lean_version": lean_version,
        "model_sha256": sha256(model),
        "package_files": package_hashes(package),
    }
    with (package / RECEIPT).open("x", encoding="utf-8") as output:
        json.dump(receipt, output, indent=2, sort_keys=True)
        output.write("\n")


def require_model_build(model, package, lean_version):
    path = package / RECEIPT
    if not path.is_file() or path.is_symlink():
        raise ValueError(
            "Missing C213 build receipt; export --package-dir and Model JSON in one verify.py run"
        )
    receipt = json.loads(path.read_text(encoding="utf-8"))
    if receipt.get("schema") != SCHEMA:
        raise ValueError("Unknown C213 build receipt schema")
    if receipt.get("lean_version") != lean_version:
        raise ValueError(
            "C213 package compiler differs from this Lean executable"
        )
    if receipt.get("model_sha256") != sha256(model):
        raise ValueError("Model JSON does not match the C213 build receipt")
    if receipt.get("package_files") != package_hashes(package):
        raise ValueError(
            "Compiled C213 package does not match its build receipt"
        )
    return {
        "build_receipt_sha256": sha256(path),
        "model_json_sha256": receipt["model_sha256"],
        "c213_entry_sha256": receipt["package_files"]["C213.olean"],
        "package_file_count": len(receipt["package_files"]),
    }
