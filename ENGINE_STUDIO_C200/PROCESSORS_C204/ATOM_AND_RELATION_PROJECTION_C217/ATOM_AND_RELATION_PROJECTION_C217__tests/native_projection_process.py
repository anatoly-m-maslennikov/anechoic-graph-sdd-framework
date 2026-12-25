"""C211 retained rows to C217 publication through the real C202 process."""

import argparse
from dataclasses import replace
from pathlib import Path
from uuid import uuid4

from bootstrap_validation_process import INERT, populate

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.project_staging_runtime import (
    ProjectStagingBinding,
    ProjectStagingRuntime,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.native_fixture import (
    drop_relay,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.runtime_staging_process import (
    ObservedWatcher,
    await_batch,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
    ProjectionBinding,
    ProjectionJob,
    publish_atoms_and_relations,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.ATOM_AND_RELATION_PROJECTION_C217__tests.native_projection_fixture import (
    native_projection_project,
)


def stage(root, scope, grants, adapter):
    project = root / "project"
    atoms = project / "_anechoic"
    atoms.mkdir(parents=True)
    populate(atoms)
    rw = adapter(grants.writer)
    binding = ProjectStagingBinding(
        project,
        atoms,
        scope,
        rw,
        rw.open_write("loader"),
        grants.statement,
        grants.batch,
    )
    return (
        ProjectStagingRuntime(binding, _watcher_factory=ObservedWatcher),
        binding,
        atoms,
    )


def projection_binding(
    database, admitted_stage, grants, adapter, endpoint=None
):
    staging, confirmed = admitted_stage
    ro = adapter(grants.projection_ro)
    rw = adapter(grants.projection_rw, endpoint)
    reader, writer = (
        ro.open_read("projection-reader"),
        rw.open_write("projection-writer"),
    )
    return ProjectionBinding(
        database,
        staging.adapter,
        staging.writer,
        confirmed,
        ro,
        reader,
        rw,
        writer,
        grants.projection_read,
        grants.projection_batch,
        "C1",
    )


def read(binding, sql, parameters=()):
    reply = binding.reader_adapter.read_sql(
        binding.reader,
        f"verify-{uuid4().hex}",
        sql,
        parameters,
        context=binding.read_context,
    )
    return reply["data"]["rows"]


def read_publication(binding):
    atoms = read(
        binding,
        'SELECT "Header.Identity.ID", "Content.Formal Declaration", '
        '"Content.Decision" FROM atom_processor.mrt_atoms ORDER BY 1',
    )
    assert len(atoms) == 2 and [r[0] for r in atoms] == [
        "AN-S-100",
        "AN-S-101",
    ], atoms
    assert atoms[0][2] == "Use the resolver" and INERT in atoms[1][1], atoms
    links = read(
        binding,
        "SELECT source,source_version,relation,target FROM atom_processor.int_parsed_atom_relations ORDER BY 1",
    )
    assert links == [
        ["AN-S-100", 1, "IS_CONTAINED_BY", "C1"],
        ["AN-S-101", 1, "IS_CONTAINED_BY", "C1"],
    ], links
    issues = read(
        binding,
        "SELECT code,message FROM atom_processor.ops_parse_atom_issues ORDER BY path",
    )
    assert len(issues) == 4 and all(
        item[0] == "instance_invalid" for item in issues
    ), issues
    assert ["instance_invalid", "Extra: Undeclared section"] in issues, issues
    hashes = read(
        binding,
        "SELECT id,section,length(hash) FROM atom_processor.mrt_current_hashes",
    )
    assert hashes == [["AN-S-101", "formal_claim", 64]], hashes


def preflight_controls(binding, job, staged, image):
    forged = replace(
        staged.database_commit, commit_id="different-nonempty-commit"
    )
    cases = (
        (replace(job, model_basis="foreign"), staged, "verified image"),
        (
            job,
            replace(
                staged,
                database_commit=replace(
                    staged.database_commit, connection_id="foreign"
                ),
            ),
            "foreground C211 receipt",
        ),
        (
            job,
            replace(
                staged,
                database_commit=forged,
                confirmed_effects=(staged.confirmed_effects[0], forged),
            ),
            "owner-held foreground C211 receipt",
        ),
    )
    for rejected_job, rejected_stage, diagnostic in cases:
        result = publish_atoms_and_relations(
            binding, rejected_job, rejected_stage, image
        )
        assert (
            result.result is None
            and not result.is_unknown
            and result.error is not None
        ), result
        assert diagnostic in result.error, result
    assert read(
        binding,
        "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'atom_processor' "
        "AND table_name IN ('mrt_atoms', 'mrt_current_hashes')",
    ) == [[0]]


def check_publish(binary, image):
    with native_projection_project(binary, image.model) as (
        root,
        scope,
        _,
        grants,
        adapter,
    ):
        owner, staging, atoms = stage(root, scope, grants, adapter)
        try:
            staged = owner.start("initial", "g1").result
            assert staged is not None
            binding = projection_binding(
                root / "project.duckdb", (staging, staged), grants, adapter
            )
            path = atoms / "decision.md"
            path.write_text(
                path.read_text().replace(
                    "Use the resolver", "Newer, not selected"
                )
            )
            assert await_batch(owner, "later", "g2").result is not None
            job = ProjectionJob(
                "first", "fixture", "image-1", image.verify().basis
            )
            preflight_controls(binding, job, staged, image)
            published = publish_atoms_and_relations(
                binding, job, staged, image
            )
            assert published.result is not None, published
            assert published.result.staged.request.generation == "g1"
            assert (
                published.result.database_commit.transaction_id
                == "first/projection"
            )
            assert (
                published.result.database_commit.connection_id
                == binding.writer.connection_id
            )
            read_publication(binding)
        finally:
            owner.stop()


def check_lost_reply(binary, image):
    with native_projection_project(binary, image.model) as (
        root,
        scope,
        sock,
        grants,
        adapter,
    ):
        owner, staging, _ = stage(root, scope, grants, adapter)
        try:
            staged = owner.start("initial", "g1").result
            assert staged is not None
            with drop_relay(
                root / "relay.sock", sock, "uncertain/projection"
            ) as relay:
                binding = projection_binding(
                    root / "project.duckdb",
                    (staging, staged),
                    grants,
                    adapter,
                    root / "relay.sock",
                )
                job = ProjectionJob(
                    "uncertain", "fixture", "image-1", image.verify().basis
                )
                reply = publish_atoms_and_relations(
                    binding, job, staged, image
                )
                assert reply.is_unknown and reply.result is None, reply
                assert (
                    relay.settled
                    and relay.forwards == 1
                    and not relay.failures
                )
                read_publication(binding)
        finally:
            owner.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in (
        "binary",
        "model",
        "package",
        "lean",
        "formal_package",
        "rule_package",
    ):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if (Path(__file__).resolve().parents[4] / ".git").exists():
        parser.error("Run only from an isolated Git archive")
    image = ImageBasis(
        *(
            getattr(args, field).resolve(strict=True)
            for field in (
                "model",
                "package",
                "lean",
                "formal_package",
                "rule_package",
            )
        )
    )
    for test in (check_publish, check_lost_reply):
        test(args.binary.resolve(strict=True), image)
        print(f"PASS {test.__name__}", flush=True)


if __name__ == "__main__":
    main()
