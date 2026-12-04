"""Qualify C45 publication against the sealed C115 process over its UDS."""

import pytest

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query import (
    _selected_atom_cases,
    _selected_audit_cases,
    _selected_startup_cases,
    _selected_watcher_cases,
    _selected_workbench_cases,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query._selected_publication_fixtures import (
    sealed as sealed,
)


def test_selected_mode_pins_current_default_and_effective_workbench_key():
    _selected_startup_cases.selected_mode_pins_current_default_and_effective_workbench_key()


@pytest.mark.parametrize("mode", [1, True, "2"])
def test_selected_refuses_ineligible_header_before_runtime(mode, monkeypatch):
    _selected_startup_cases.selected_refuses_ineligible_header_before_runtime(
        mode, monkeypatch
    )


@pytest.mark.parametrize(
    ("precommit_code", "postcommit_override", "should_confirm"),
    [
        ("workbench_unavailable", {}, True),
        ("forbidden", {}, False),
        ("workbench_unavailable", {"atom_epoch": 2}, False),
        ("workbench_unavailable", {"model_pin": ["foreign"]}, False),
        ("workbench_unavailable", {"capture": {}}, False),
        ("workbench_unavailable", {"catalog_generation": "foreign"}, False),
    ],
)
def test_startup_confirms_only_the_committed_c45_basis(
    precommit_code, postcommit_override, should_confirm, monkeypatch
):
    _selected_startup_cases.startup_confirms_only_the_committed_c45_basis(
        precommit_code, postcommit_override, should_confirm, monkeypatch
    )


def test_selected_observation_coverage_and_watch_retry(tmp_path):
    _selected_watcher_cases.selected_observation_coverage_and_watch_retry(
        tmp_path
    )


def test_watcher_commit_checks_same_upload_after_transport_failure():
    _selected_watcher_cases.watcher_commit_checks_same_upload_after_transport_failure()


def test_unconfirmed_watcher_remains_fenced(tmp_path):
    _selected_watcher_cases.unconfirmed_watcher_remains_fenced(tmp_path)


def test_selected_and_default_route_real_c111_status_change(
    tmp_path, sealed, monkeypatch
):
    _selected_atom_cases.selected_and_default_route_real_c111_status_change(
        tmp_path, sealed, monkeypatch
    )


def test_commit_refusal_preserves_reads_and_retries_on_fresh_basis(
    tmp_path, sealed, monkeypatch
):
    _selected_atom_cases.commit_refusal_preserves_reads_and_retries_on_fresh_basis(
        tmp_path, sealed, monkeypatch
    )


def test_partial_direct_effect_reaches_the_tool_receipt():
    _selected_watcher_cases.partial_direct_effect_reaches_the_tool_receipt()


def test_public_c116_native_audits_and_summary(tmp_path, sealed, monkeypatch):
    _selected_audit_cases.public_c116_native_audits_and_summary(
        tmp_path, sealed, monkeypatch
    )


def test_public_c116_workbench_selected_and_current(
    tmp_path, sealed, monkeypatch
):
    _selected_workbench_cases.public_c116_workbench_selected_and_current(
        tmp_path, sealed, monkeypatch
    )


def test_public_c116_disabled_graph(tmp_path, sealed, monkeypatch):
    _selected_audit_cases.public_c116_disabled_graph(
        tmp_path, sealed, monkeypatch
    )


def test_continuation_refuses_unknown_publication_before_watcher_ack():
    _selected_watcher_cases.continuation_refuses_unknown_publication_before_watcher_ack()
