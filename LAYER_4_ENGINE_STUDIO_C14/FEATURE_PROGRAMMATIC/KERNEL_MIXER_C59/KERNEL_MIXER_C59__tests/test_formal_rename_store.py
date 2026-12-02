"""Exercise the Current owner's durable rename intent and publication gates."""

from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_rebuild_store import (
    read_formal_rename,
    remember_formal_rename,
)

from ._formal_rename_storage import (
    STRUCTURE,
    database,
    open_database,
    pending,
    publish,
    stage,
    transaction,
)


class FormalRenameStoreTests(TestCase):
    def test_reopen_preserves_intent_until_exact_publication(self):
        path = database(Path(self.enterContext(TemporaryDirectory())))
        plan = Mock(
            project="first",
            component_id="C14",
            source=PurePosixPath("control/OLD_C14"),
            destination=PurePosixPath("control/NEW_C14"),
            witness="inode",
            requires_realization=True,
            realization_paths=(PurePosixPath("code/C14"),),
        )
        with open_database(path) as connection:
            stage(connection, [(*STRUCTURE, "old")])
            assert publish(
                connection, pending(connection)[0], "prior structure"
            )
            stage(connection, [(*STRUCTURE, "new")], basis="2")
            (before,) = pending(connection)
            with transaction(connection):
                assert remember_formal_rename(connection, before, plan)
            intent = (
                before.digest,
                str(plan.source),
                str(plan.destination),
                plan.witness,
                True,
                ["code/C14"],
                "2",
            )
            assert not publish(connection, before, "same basis")

        with open_database(path) as connection:
            assert read_formal_rename(connection, "first", "C14") == intent
            assert not publish(connection, before, "same basis")
            self._check_refusals(connection, before, intent)
            (current,) = pending(connection)
            assert publish(
                connection,
                current,
                "after move",
                realization_generation="realization",
            )
            assert pending(connection) == []
            assert read_formal_rename(connection, "first", "C14") is None
            assert connection.execute(
                "SELECT value FROM fixture_output"
            ).fetchall() == [("after move",)]
            assert connection.execute(
                "SELECT digest, source_generation, prior_catalog_generation, "
                "catalog_generation, candidate_sha256 "
                "FROM ops.formal_publication_receipts"
            ).fetchall() == [
                (current.digest, *current.basis, current.basis[1], "0" * 64)
            ]

    def _check_refusals(self, connection, before, intent):
        def refused(generation="realization"):
            assert not publish(
                connection,
                pending(connection)[0],
                "refused",
                realization_generation=generation,
            )

        stage(connection, [(*STRUCTURE, "new")], basis="3")
        assert not publish(
            connection,
            before,
            "stale basis",
            realization_generation="realization",
        )
        refused()
        connection.execute(
            "INSERT INTO ops.realization_source_generation "
            "VALUES ('realization', 'realization', 'first', 'first', 'model', ['.'], ['code/C14'])"
        )
        refused()
        connection.execute(
            "UPDATE ops.realization_source_generation SET incomplete = []"
        )
        refused("stale-realization")
        refused(None)
        connection.execute(
            "UPDATE ops.source_generations SET deferred = ['control/NEW_C14/09_archived']"
        )
        refused()
        stage(connection, [(*STRUCTURE, "newer")], basis="4")
        refused()
        stage(connection, [(*STRUCTURE, "new")], basis="5")
        connection.execute(
            "INSERT INTO src.atom_carriers VALUES ('control/OLD_C14/pin.md')"
        )
        refused()
        connection.execute("DELETE FROM src.atom_carriers")
        assert read_formal_rename(connection, "first", "C14") == intent
        assert connection.execute(
            "SELECT value FROM fixture_output"
        ).fetchall() == [("prior structure",)]
