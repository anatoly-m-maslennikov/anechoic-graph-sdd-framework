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
