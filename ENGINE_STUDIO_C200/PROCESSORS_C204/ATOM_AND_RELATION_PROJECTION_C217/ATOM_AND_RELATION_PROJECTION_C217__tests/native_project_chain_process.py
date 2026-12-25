"""Native projection of the actual C00 → C14 → C200 → C201 chain and EP15."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from runtime_readiness_process import read_projection, setup

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.native_fixture import (
    drop_relay,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._capture import (
    _parse,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    StagedAtom,
)


def assert_publication(owner, grants, carriers):
    adapter = owner._adapter(grants.projection_ro)
    handle = adapter.open_read("verify-chain")

    def query(invocation, sql):
        return adapter.read_sql(
            handle, invocation, sql, context=grants.projection_read
        )["data"]["rows"]

    rows = query(
        "mrt-chain",
        'SELECT "Header.Identity.ID", "Header.Directive.Template", '
        '"Content.Formal Identity", "Content.Formal Solution" FROM atom_processor.mrt_atoms ORDER BY 1',
    )
    expected, expected_links = [], []
    for path in carriers:
        atom = _parse(path.read_bytes(), str(path))
        assert (
            isinstance(atom, StagedAtom)
            and isinstance(atom.header, dict)
            and isinstance(atom.content, dict)
        ), atom
        expected.append(
            [
                atom.header["atom_id"],
                atom.header["context"]["template"],
                atom.content["Formal Identity"],
                atom.content.get("Formal Solution"),
            ]
        )
        expected_links.append(
            [atom.header["atom_id"], atom.header["container"]["component"]]
        )
    assert rows == sorted(expected), [row[:2] for row in rows]
    links = query(
        "mrt-links",
        "SELECT source,target FROM atom_processor.int_parsed_atom_relations "
        "WHERE relation = 'IS_CONTAINED_BY' ORDER BY 1",
    )
    assert links == sorted(expected_links), links
    assert query(
        "mrt-issues",
        "SELECT count(*) FROM atom_processor.ops_parse_atom_issues",
    ) == [[0]]


def observe(owner, attempt, generation):
    deadline = monotonic() + 8
    while monotonic() < deadline:
        step = owner.poll_with_projection(attempt, generation, timeout=0.15)
        if step is not None:
            return step
    raise AssertionError(f"No regular watcher event for {attempt}")


def publish_observed_edit(owner, attempt, generation, prior):
    step = observe(owner, attempt, generation)
    reply = step.projection_reply
    if reply is None or reply.result is None:
        error = step.staging_reply.error
        raise AssertionError(f"{attempt}: {step}") from (
            error.cause if error is not None else None
        )
    result = reply.result
    assert (
        result.staged.request.previous_generation
        == prior.staged.request.generation
    )
    assert (
        result.job.model_basis == prior.job.model_basis
        and owner.readiness == result
    )
    assert result.database_commit.commit_id != prior.database_commit.commit_id
    return result


def check_regular(owner, grants, carriers, prior):
    runtime = next(p for p in carriers if p.name.startswith("AN-S-5308-"))
    body = runtime.read_text(encoding="utf-8")
    left, solution = body.split("## Formal Solution\n", 1)
    runtime.write_text(
        left
        + "## Formal Solution\n"
        + solution.replace("```lean\n", "```lean\n-- regular edit\n", 1),
        encoding="utf-8",
    )
    edited = publish_observed_edit(owner, "edited", "g2", prior)
    assert_publication(owner, grants, carriers)
    package = next(p for p in carriers if p.name.startswith("AN-S-5334-"))
    package.unlink()
    publish_observed_edit(owner, "removed", "g3", edited)
    assert_publication(owner, grants, [p for p in carriers if p != package])


def check(binary, image, root_carrier, project_carriers):
    with TemporaryDirectory(prefix="c217-chain-", dir="/tmp") as scratch:
        owner, grants, _ = setup(
            binary,
            Path(scratch).resolve(),
            image,
            "ready",
            root_carrier,
            project_carriers,
        )
        try:
            startup = owner.start_with_projection("fresh", "first", "g1")
            reply = startup.projection_reply
            assert startup.staging_reply.result and reply and reply.result, (
                startup.staging_reply,
                reply,
            )
            assert (
                len(reply.result.staged.request.changes) == 5
                and owner.readiness == reply.result
            )
            assert_publication(
                owner, grants, (root_carrier, *project_carriers)
            )
            live = [
                owner.admission.project_root / root_carrier.name,
                *(
                    owner.admission.control_root / path.name
                    for path in project_carriers
                ),
            ]
            check_regular(owner, grants, live, reply.result)
        finally:
            owner.stop()
    print(
        "PASS native g1 → g2 → g3: real Project chain, edited Formal Solution, and removed EP15 in mrt_atoms"
    )


def check_regular_lost_reply(binary, image, root_carrier, project_carriers):
    with TemporaryDirectory(
        prefix="c217-regular-lost-", dir="/tmp"
    ) as scratch:
        owner, grants, path = setup(
            binary,
            Path(scratch).resolve(),
            image,
            "lost",
            root_carrier,
            project_carriers,
        )
        assert path is not None
        with drop_relay(
            path,
            owner.admission.socket_path,
            "foreground-regular-removed/projection",
        ) as relay:
            try:
                startup = owner.start_with_projection("fresh", "first", "g1")
                assert (
                    startup.projection_reply
                    and startup.projection_reply.result
                ), startup
                package = next(
                    p
                    for p in project_carriers
                    if p.name.startswith("AN-S-5334-")
                )
                (owner.admission.control_root / package.name).unlink()
                step = observe(owner, "removed", "g2")
                assert (
                    step.projection_reply and step.projection_reply.is_unknown
                ), step
                assert (
                    owner.readiness is None
                    and owner.reserved_projection is not None
                    and owner.uncertain
                )
                assert (
                    read_projection(owner, grants) == [[4]] and relay.settled
                )
                try:
                    owner.poll_with_projection("again", "g3")
                except RuntimeError as error:
                    assert str(error) == (
                        "Foreground projection did not settle as Ready, or the regular projection is blocked"
                    ), error
                else:
                    raise AssertionError(
                        "The unavailable regular receipt did not block further dispatch"
                    )
                assert relay.forwards == 1, relay.forwards
            finally:
                owner.stop()
    print(
        "PASS regular lost reply: deletion committed, reservation retained, no replay or inferred readiness"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in (
        "binary",
        "model",
        "package",
        "lean",
        "formal_package",
        "rule_package",
        "root",
    ):
        parser.add_argument(field, type=Path)
    parser.add_argument("carriers", type=Path, nargs=4)
    args = parser.parse_args()
    if (Path(__file__).resolve().parents[4] / ".git").exists():
        parser.error("Run only in an isolated Git archive")
    image = ImageBasis(
        *(
            getattr(args, name).resolve(strict=True)
            for name in (
                "model",
                "package",
                "lean",
                "formal_package",
                "rule_package",
            )
        )
    )
    binary, root = (
        args.binary.resolve(strict=True),
        args.root.resolve(strict=True),
    )
    carriers = tuple(path.resolve(strict=True) for path in args.carriers)
    check(binary, image, root, carriers)
    check_regular_lost_reply(binary, image, root, carriers)
