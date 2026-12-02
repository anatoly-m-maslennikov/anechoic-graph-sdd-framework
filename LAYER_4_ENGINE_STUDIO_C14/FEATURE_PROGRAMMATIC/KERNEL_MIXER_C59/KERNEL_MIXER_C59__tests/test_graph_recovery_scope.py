"""Verify the Kernel accepts an explicit full Realization recovery."""

from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (
    NativeQueryOwner,
)

_GRAPH = (
    "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime."
    "native_query_projection.realization_projection."
)


def test_empty_full_scope_requests_full_capture():
    owner = Mock()
    owner._realization_options = {"enabled": True}
    owner._realization_epoch = 4
    owner._changed_paths.return_value = set()
    with patch(
        _GRAPH + "graph_command",
        return_value={"operation": "prepare"},
    ) as command:
        result = NativeQueryOwner.graph_basis(
            owner, Mock(events=[], full=True)
        )
    assert result == {"epoch": 4, "graph": {"operation": "prepare"}}
    assert command.call_args.kwargs["changes"] is None
    assert command.call_args.kwargs["structure_changed"] is True


def test_explicit_rebuild_requests_deferred_analysis():
    owner = Mock()
    owner._rebuild_scope.return_value = (
        "realization_graph",
        "realization",
        set(),
    )
    owner._realization_options = {"enabled": True}
    owner._inputs.model_generation = ("directory", "model", "descriptor")
    owner.selection.structure_snapshot = "structure.json"
    with patch(
        "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime."
        "native_query_rebuild.realization_projection.graph_command",
        return_value={"operation": "prepare"},
    ) as command:
        result = NativeQueryOwner.rebuild_basis(owner, "realization_graph")
    assert result["graph"] == {"operation": "prepare"}
    assert command.call_args.kwargs["defer_analysis"] is True


def test_empty_full_publication_is_accepted():
    import pytest

    owner = Mock()
    owner.selection.instance_id = "project-a"
    owner._inputs.model_generation = ("one", "two", "three")
    owner._realization_epoch = 4
    owner._realization_options = {"enabled": True}
    owner._changed_paths.return_value = set()
    owner._received_graph.return_value = {}
    submission = Mock(
        instance_id="project-a",
        model_pin=("one", "two", "three"),
        epoch=4,
        events=[],
        full=False,
    )
    with pytest.raises(ValueError, match="scope is unavailable"):
        NativeQueryOwner.publish_graph(owner, submission, {})
    submission.full = True
    with (
        patch(_GRAPH + "source_basis", return_value={}),
        patch(
            _GRAPH + "prepared_graph",
            return_value=None,
        ),
    ):
        assert NativeQueryOwner.publish_graph(owner, submission, {}) == {
            "accepted": True,
            "epoch": 4,
        }


def test_full_recovery_reprojects_only_when_structure_differs(tmp_path):
    from threading import RLock

    import duckdb

    connection = duckdb.connect(":memory:")
    try:
        snapshot = tmp_path / "structure.json"
        snapshot.write_text('{"version":1}', encoding="utf-8")
        store = Mock()
        store._connection = connection
        store._lock = RLock()
        owner = Mock()
        owner._owner.return_value = store
        owner.selection.instance_id = "project-a"
        owner.selection.structure_snapshot = snapshot
        owner.selection.manifest_ref = "AN-S-1@1"
        owner.selection.manifest_sha256 = "manifest"
        owner._inputs.model_generation = ("one", "two", "three")
        owner._realization_epoch = 4
        owner._realization_options = {"enabled": True}
        owner._changed_paths.return_value = set()
        owner._received_graph.return_value = {}
        prepared = object()
        submission = Mock(
            instance_id="project-a",
            model_pin=("one", "two", "three"),
            epoch=4,
            events=[],
            full=True,
        )

        def publish():
            with (
                patch(_GRAPH + "source_basis", return_value={}),
                patch(_GRAPH + "prepared_graph", return_value=prepared),
            ):
                NativeQueryOwner.publish_graph(owner, submission, {})
            return owner._publish_watched_graph.call_args.args[2]

        assert publish() is True
        connection.execute(
            "CREATE SCHEMA ontology; "
            "CREATE TABLE ontology.applicable_model "
            "(structure VARCHAR, instance_id VARCHAR, manifest_ref VARCHAR, manifest_sha256 VARCHAR); "
            "CREATE VIEW main.int_lifecycle_generation AS SELECT structure FROM ontology.applicable_model"
        )

        def add_catalog(instance="project-a"):
            connection.execute(
                "INSERT INTO ontology.applicable_model VALUES (?, ?, 'AN-S-1@1', 'manifest')",
                [snapshot.read_text(encoding="utf-8"), instance],
            )

        add_catalog()
        owner._realization_epoch = 4
        owner._structure_changed.return_value = True
        assert publish() is False
        add_catalog()
        owner._realization_epoch = 4
        assert publish() is True
        connection.execute("DELETE FROM ontology.applicable_model")
        add_catalog("other-project")
        owner._realization_epoch = 4
        assert publish() is True
        connection.execute("DELETE FROM ontology.applicable_model")
        add_catalog()
        snapshot.write_text('{"version":2}', encoding="utf-8")
        owner._realization_epoch = 4
        assert publish() is True
        snapshot.unlink()
        owner._realization_epoch = 4
        assert publish() is True
    finally:
        connection.close()


def test_unchanged_structure_still_publishes_full_graph():
    from contextlib import nullcontext
    from threading import RLock

    store = Mock()
    store._lock = RLock()
    store._result_sessions.publish.side_effect = lambda call: call()
    owner = Mock()
    owner._transaction.return_value = nullcontext()
    owner._stage_graph_results.return_value = {}
    prepared = object()
    with patch(_GRAPH + "publish", return_value="bindings") as publish:
        NativeQueryOwner._publish_watched_graph(owner, store, prepared, False)
    publish.assert_called_once()
    owner._project.assert_not_called()
    owner._publish_realization_metadata.assert_called_once()
    owner._stage_graph_results.assert_called_once_with(
        store, structure_changed=False
    )
