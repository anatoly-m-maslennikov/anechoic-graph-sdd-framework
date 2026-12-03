"""Exercise selected Workbench publication through the owned fixtures."""

from unittest.mock import Mock
import pytest
from pydantic import BaseModel
from pydantic.dataclasses import dataclass
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client as kernel_module,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client import (
    kernel_client,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.selected_publication import (
    SelectedPublication,
    pin_selected_schema_mode,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


@dataclass(frozen=True)
class _Selection:
    parameters: dict


class _StartupBinding(BaseModel):
    selection: object
    model_pin: tuple[str, str, str]
    status_domains: object


def selected_mode_pins_current_default_and_effective_workbench_key():
    default = _Selection({})
    assert pin_selected_schema_mode(default).parameters == {
        "runtime": {"iwe_console": {"schema_mode": 2}}
    }
    assert default.parameters == {}
    explicit = _Selection(
        {
            "runtime": {
                "workbench": {"schema_mode": 1},
                "iwe_console": {"storage": "memory"},
            }
        }
    )
    assert pin_selected_schema_mode(explicit).parameters["runtime"] == {
        "workbench": {"schema_mode": 1},
        "iwe_console": {"storage": "memory", "schema_mode": 2},
    }


def selected_refuses_ineligible_header_before_runtime(mode, monkeypatch):
    selection = _Selection(
        parameters={"runtime": {"workbench": {"schema_mode": mode}}}
    )
    start = Mock()
    monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", "C115")
    monkeypatch.setattr(kernel_module, "reviewed_native_model", Mock())
    monkeypatch.setattr(
        kernel_module, "select_project", Mock(return_value=selection)
    )
    monkeypatch.setattr(kernel_module, "run_manifest_runtime", start)
    with pytest.raises(
        ValueError, match="requires observed Header schema mode 2"
    ):
        with kernel_client(
            Mock(default_workbench_storage=None, default_journal_storage=None)
        ):
            pytest.fail("Ineligible kernel reached startup")
    start.assert_not_called()


def startup_confirms_only_the_committed_c45_basis(
    precommit_code, postcommit_override, should_confirm, monkeypatch
):
    owner = _mock_startup_owner(
        precommit_code, postcommit_override, monkeypatch
    )
    process = Mock(poll=lambda: None)
    if should_confirm:
        owner.start(object(), process)
        owner._observations.confirm_continuation.assert_called_once_with()
        assert owner.committed_launch_id == "generation"
    else:
        with pytest.raises((KernelReadError, WorkbenchUnavailableError)):
            owner.start(object(), process)
        owner._observations.confirm_continuation.assert_not_called()
        assert not hasattr(owner, "committed_launch_id")
    scope = {"events": [], "directories": [], "full": False, "archive": False}
    calls = owner._basis.atom_basis.call_args_list
    assert all(call.args == (scope,) and not call.kwargs for call in calls)
    assert len(calls) == (1 if precommit_code == "forbidden" else 2)
    if precommit_code == "forbidden":
        owner._publish.assert_not_called()


def _mock_startup_owner(precommit_code, postcommit_override, monkeypatch):
    monkeypatch.setattr(
        "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.selected_publication.capture_request",
        Mock(return_value={}),
    )
    owner = object.__new__(SelectedPublication)
    owner.binding = _StartupBinding(
        selection=object(),
        model_pin=("dir", "fingerprint", "descriptor"),
        status_domains=object(),
    )
    owner.instance = "instance"
    owner.selection = {}
    owner.catalog = {}
    owner.catalog_id = "catalog"
    owner._continuation = object()
    owner._startup_generation = "generation"
    owner._observations = Mock()
    owner._basis = Mock()
    owner._publish = Mock(
        return_value={"catalog_generation": "catalog", "atom_epoch": 1}
    )
    owner._basis.atom_basis.side_effect = [
        KernelReadError("precommit", code=precommit_code),
        {
            "catalog_generation": "catalog",
            "atom_epoch": 1,
            "model_pin": list(owner.binding.model_pin),
            "capture": None,
            **postcommit_override,
        },
    ]
    return owner
