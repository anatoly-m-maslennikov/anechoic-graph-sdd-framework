"""Publish a Project-only Atom using a separately verified effective C213 package.

This starts from an already built package; it is not the live C213 cutover test.
"""

import argparse
import json
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from native_formal_spec_handoff import all_grants
from native_structure_handoff import open_store
from runtime_readiness_process import setup

from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
    publish_atoms_and_relations,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213.regular_model import (
    ModelCommit,
    ModelStore,
)

CARRIER = """---
atom_family: SPEC
atom_id: AN-S-9102
container: {component: C00}
tier: 2
context: {template: project_axiom, viewpoint: SWE}
state: {status: draft, version: 1}
---

## Summary

A Project Axiom

## Project Axiom Text

Only this Project declares this Template.
"""


def check(binary, image, root_carrier):
    with TemporaryDirectory(prefix="c217-effective-", dir="/tmp") as scratch:
        root = Path(scratch).resolve()
        carrier = (
            root / "AN-S-9102@1-draft-SWE-PROJECT_AXIOM--a-project-axiom.md"
        )
        carrier.write_text(CARRIER, encoding="utf-8")
        owner, grants, _ = setup(
            binary, root, image, "ready", root_carrier, (carrier,)
        )
        try:
            start = owner.start_with_projection("fresh", "initial", "g1")
            assert start.staging_reply.result is not None, start.staging_reply
            assert start.projection_reply and start.projection_reply.result, (
                start.projection_reply
            )
            assert owner.readiness == start.projection_reply.result
            adapter = owner._adapter(grants.projection_ro)
            reader = adapter.open_read("effective-readback")
            rows = adapter.read_sql(
                reader,
                "project-axiom",
                """
                SELECT "Header.Directive.Template", "Content.Project Axiom Text"
                FROM atom_processor.mrt_atoms WHERE "Header.Identity.ID" = ?""",
                ["AN-S-9102"],
                context=grants.projection_read,
            )["data"]["rows"]
            assert rows == [
                ["project_axiom", "Only this Project declares this Template."]
            ], rows
        finally:
            owner.stop()
    print(
        "PASS native C211 → C217 for a Project-only Template and its derived MRT column"
    )


def fixture_model_commit(owner, previous_basis, effective):
    """Exercise C217 against a native receipt, not the C213 compiler/input cutover."""
    store = open_store(
        owner.admission.scope,
        owner._adapter,
        "C213",
        "build_model",
        ModelStore,
    )
    store.verify()
    pin = effective.verify()
    statements = [
        ("DELETE FROM canon.mrt_resolved_templates", []),
        ("DELETE FROM canon.mrt_model", []),
        (
            "INSERT INTO canon.mrt_model (basis,model) VALUES (?,?::JSON)",
            [pin.basis, effective.model.read_text(encoding="utf-8")],
        ),
    ]
    statements.extend(
        (
            "INSERT INTO canon.mrt_resolved_templates (id,basis,template) VALUES (?,?,?::JSON)",
            [row["id"], pin.basis, json.dumps(row)],
        )
        for row in pin.document["templates"]
    )
    transaction = "fixture-transition/model"
    outcome = store.writer_adapter.write_sql(
        store.writer,
        transaction,
        transaction,
        statements=statements,
        batch_context=store.publish,
    )["outcome"]
    return ModelCommit(
        pin.basis,
        previous_basis,
        transaction,
        store.writer,
        store.writer_adapter._server_instance,
        outcome["commit_id"],
        pin.package_receipt,
    )


def check_replacement(binary, canonical, effective, root_carrier):
    with TemporaryDirectory(prefix="c217-layout-", dir="/tmp") as scratch:
        root = Path(scratch).resolve()
        original = CARRIER.replace("project_axiom", "decision").replace(
            "## Project Axiom Text", "## Decision"
        )
        original += (
            "\n## Details\n\nRetain this exact carrier through refresh.\n"
        )
        carrier = root / "AN-S-9102@1-draft-SWE-DECISION--a-project-axiom.md"
        carrier.write_text(original, encoding="utf-8")
        owner, _, _ = setup(
            binary,
            root,
            canonical,
            "ready",
            root_carrier,
            (carrier,),
            extra_grants=all_grants,
        )
        try:
            start = owner.start_with_projection("fresh", "initial", "g1")
            prior, binding = owner.readiness, owner._published_binding
            assert (
                prior is not None
                and prior.layout is not None
                and binding is not None
            ), start
            assert "Content.Project Axiom Text" not in prior.layout.table_sql
            hashes = "SELECT id, version, section, hash FROM atom_processor.mrt_current_hashes ORDER BY id, version, section"
            expected = binding.reader_adapter.read_sql(
                binding.reader,
                "hashes-before",
                hashes,
                context=binding.read_context,
            )["data"]["rows"]
            model = fixture_model_commit(
                owner, prior.job.model_basis, effective
            )
            assert model.basis != model.previous_basis
            bound = replace(
                binding, prior_publication=prior, canon_model_commit=model
            )
            job = replace(
                prior.job, job_id="layout-refresh", model_basis=model.basis
            )
            reply = publish_atoms_and_relations(
                bound, job, prior.staged, effective
            )
            current = reply.result
            assert (
                current and current.layout and current.staged == prior.staged
            ), reply
            assert "Content.Project Axiom Text" in current.layout.table_sql
            assert current.layout.view_sql == prior.layout.view_sql
            rows = bound.reader_adapter.read_sql(
                bound.reader,
                "replacement-readback",
                """
                SELECT "Content.Project Axiom Text", "Content.Decision"
                FROM atom_processor.mrt_atoms WHERE "Header.Identity.ID" = ?""",
                ["AN-S-9102"],
                context=bound.read_context,
            )["data"]["rows"]
            assert rows == [
                [None, "Only this Project declares this Template."]
            ], rows
            actual = bound.reader_adapter.read_sql(
                bound.reader,
                "hashes-after",
                hashes,
                context=bound.read_context,
            )["data"]["rows"]
            assert expected and actual == expected, (expected, actual)
        finally:
            owner.stop()
    print(
        "PASS changed Model replaces the C217 layout and hash view on the exact retained g1"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    names = ("model", "package", "lean", "formal_package", "rule_package")
    for name in ("binary", *names, "root"):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--canonical", nargs=2, type=Path, metavar=("MODEL", "PACKAGE")
    )
    args = parser.parse_args()
    image = ImageBasis(
        *(getattr(args, name).resolve(strict=True) for name in names),
        effective_project_model=True,
    )
    binary, root = (
        args.binary.resolve(strict=True),
        args.root.resolve(strict=True),
    )
    check(binary, image, root)
    if args.canonical is not None:
        model, package = (path.resolve(strict=True) for path in args.canonical)
        canonical = replace(
            image, model=model, package=package, effective_project_model=False
        )
        check_replacement(binary, canonical, image, root)


if __name__ == "__main__":
    main()
