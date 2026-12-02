"""Verify the Kernel accepts an explicit full Realization recovery."""

from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime import (
    native_query_projection as projection,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    GraphBasisRequest,
)


def test_empty_full_scope_requests_full_capture():
    owner = Mock()
    owner._realization_options = {"enabled": True}
    owner._realization_epoch = 4
    owner._changed_paths.return_value = set()
    with patch.object(
        projection.realization_projection,
        "graph_command",
        return_value={"operation": "prepare"},
    ) as command:
        result = projection.NativeQueryProjection.graph_basis(
            owner, GraphBasisRequest(events=[], full=True)
        )
    assert result == {"epoch": 4, "graph": {"operation": "prepare"}}
    assert command.call_args.kwargs["changes"] is None
    assert command.call_args.kwargs["structure_changed"] is True


def test_empty_full_publication_is_accepted():
    from types import SimpleNamespace
    import pytest

    owner = Mock()
    owner.selection.instance_id = "project-a"
    owner._inputs.model_generation = ("one", "two", "three")
    owner._realization_epoch = 4
    owner._realization_options = {"enabled": True}
    owner._changed_paths.return_value = set()
    owner._received_graph.return_value = {}
    submission = SimpleNamespace(
        instance_id="project-a",
        model_pin=("one", "two", "three"),
        epoch=4,
        events=[],
        full=False,
    )
    with pytest.raises(ValueError, match="scope is unavailable"):
        projection.NativeQueryProjection.publish_graph(owner, submission, {})
    submission.full = True
    with (
        patch.object(
            projection.realization_projection, "source_basis", return_value={}
        ),
        patch.object(
            projection.realization_projection,
            "prepared_graph",
            return_value=None,
        ),
    ):
        assert projection.NativeQueryProjection.publish_graph(
            owner, submission, {}
        ) == {"accepted": True, "epoch": 4}
