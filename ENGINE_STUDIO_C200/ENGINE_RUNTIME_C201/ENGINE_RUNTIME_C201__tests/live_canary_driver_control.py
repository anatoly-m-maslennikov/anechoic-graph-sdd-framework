"""No-live disposable controls for the private live-canary driver."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from . import live_canary_driver as driver

_IMAGE = "sha256:" + "a" * 64


def _expect(error, action, text):
    try:
        action()
    except error as caught:
        if text not in str(caught):
            raise AssertionError(f"Expected {text!r}, got {caught!s}") from caught
    else:
        raise AssertionError(f"Expected {error.__name__}")


def _scope(root):
    project = root / "project"
    control = project / "_anechoic_project"
    component = control / "C14"
    for directory in (component / "01_draft", component / "02_ready"):
        directory.mkdir(parents=True)
    (component / "component.md").write_text("published\n", encoding="utf-8")
    return project.resolve(), control.resolve(), component.resolve()


def check_explicit_scope_and_ports():
    with TemporaryDirectory(prefix="studio-live-canary-driver-") as temporary:
        root = Path(temporary)
        project, control, component = _scope(root)
        assert driver._validate_scope(project, control, component) == (
            project,
            control,
            component,
        )
        _expect(
            driver.CanaryDriverError,
            lambda: driver._validate_scope(project, control, control),
            "must not be the control",
        )
        _expect(
            driver.CanaryDriverError,
            lambda: driver._port(0, "candidate port"),
            "between 1 and 65535",
        )
        _expect(
            driver.CanaryDriverError,
            lambda: driver._exact_iid("anechoic-studio:latest"),
            "full immutable IID",
        )


def check_candidate_command_is_scoped():
    with TemporaryDirectory(prefix="studio-live-canary-driver-") as temporary:
        root = Path(temporary)
        project, _, _ = _scope(root)
        settings, state = root / "settings.toml", root / "state"
        state.mkdir()
        command = driver._launch_command(
            "studio-live-canary-control", _IMAGE, project, settings, state, 18870
        )
        assert command[:5] == (
            "run",
            "-d",
            "--name",
            "studio-live-canary-control",
            "-p",
        )
        assert "127.0.0.1:18870:8000" in command
        assert f"type=bind,source={project},target=/project" in command
        assert (
            f"type=bind,source={settings},target=/etc/anechoic/settings.toml,readonly"
            in command
        )
        assert f"type=bind,source={state},target=/var/lib/anechoic" in command
        assert _IMAGE in command
        assert command[-2:] == ("--listen", str(driver.IPv4Address(0)))


def check_session_requires_complete_selected_project():
    complete = {
        "projects": [
            {
                "root": "/project",
                "instance": "instance",
                "token": "secret-not-printed",
                "model_basis": "basis",
                "staging_commit": "staged",
                "projection_commit": "projected",
            }
        ]
    }
    assert driver._selected_binding(complete)["root"] == "/project"
    _expect(
        driver.CanaryDriverError,
        lambda: driver._selected_binding({"projects": []}),
        "exactly the selected Project",
    )
    incomplete = {"projects": [{**complete["projects"][0], "token": ""}]}
    _expect(
        driver.CanaryDriverError,
        lambda: driver._selected_binding(incomplete),
        "lacks complete",
    )


def _component_request(component_id, source):
    payload = {
        "result": {
            "isError": False,
            "structuredContent": {
                "has_more": False,
                "column_count": 2,
                "rows": [[component_id, source]],
            },
        }
    }
    def request(method, *, number, params):
        assert method == "tools/call" and number == 6
        assert params["name"] == "query_run"
        assert params["arguments"]["sql"].endswith(f"WHERE c.id = '{component_id}'")
        return SimpleNamespace(json=lambda: payload)

    return request


def _files(project, component):
    def expected_path(atom_id, version, status):
        directory = "02_ready" if status == "ready" else "01_draft"
        ref = atom_id if status == "ready" else f"{atom_id}@{version}-draft"
        return component / directory / f"{ref}-SPEC-DECISION--canary.md"

    return SimpleNamespace(
        expected_path=expected_path,
        evidence=SimpleNamespace(record=lambda *_args, **_kwargs: None),
    )


def check_published_component_mismatch_blocks_effects():
    with TemporaryDirectory(prefix="studio-live-canary-driver-") as temporary:
        root = Path(temporary)
        project, _, component = _scope(root)
        binding = {"model_basis": "basis"}
        files = _files(project, component)
        _expect(
            driver.CanaryDriverError,
            lambda: driver._verify_admitted_component(
                _component_request(
                    "C14", "/project/_anechoic_project/other/component.md"
                ),
                binding,
                project,
                component,
                "C14",
                files,
            ),
            "differs from published C214 placement",
        )


def check_required_teardown_failure_blocks_acceptance():
    calls = []

    def failed_stop(*arguments, capture=False):
        calls.append(arguments)
        if arguments[0] == "inspect":
            return "true"
        if arguments[0] == "stop":
            raise subprocess.CalledProcessError(1, arguments)
        return ""

    with patch.object(driver, "_docker", side_effect=failed_stop):
        _expect(
            driver.CanaryDriverError,
            lambda: driver._teardown_candidate("canary", required=True),
            "teardown did not settle",
        )
    assert any(call[0] == "rm" for call in calls)


def check_driver_does_not_repeat_failed_teardown():
    with TemporaryDirectory(prefix="studio-live-canary-driver-") as temporary:
        root = Path(temporary)
        project, control, component = _scope(root)
        cases = SimpleNamespace(plan_sha256="plan", complete=lambda: None)
        receipts = SimpleNamespace(image_id=_IMAGE, stage1_cases_sha256="plan")
        log = MagicMock()
        teardown = MagicMock(side_effect=driver.CanaryDriverError("teardown did not settle"))
        with (
            patch.object(driver, "verify_receipts", return_value=receipts),
            patch.object(driver.Stage1EffectCases, "load", return_value=cases),
            patch.object(driver, "_inspect_candidate"),
            patch.object(driver, "_docker", return_value="candidate-id"),
            patch.object(driver, "_session"),
            patch.object(driver, "_selected_binding"),
            patch.object(driver, "Evidence", return_value=log),
            patch.object(driver, "CanaryFiles"),
            patch.object(driver, "ConfirmedQueryFileCleanup"),
            patch.object(driver, "check_session"),
            patch.object(driver, "_teardown_candidate", teardown),
        ):
            _expect(
                driver.CanaryDriverError,
                lambda: driver.run(root, root, root, project, control, "C14", component, 18870, 8000),
                "teardown did not settle",
            )
        assert teardown.call_count == 1 and teardown.call_args.kwargs == {"required": True}
        log.__enter__.return_value.record.assert_not_called()


def check_absent_receipts_never_reach_docker():
    with TemporaryDirectory(prefix="studio-live-canary-driver-") as temporary:
        root = Path(temporary)
        project, control, component = _scope(root)
        build, smoke = root / "build", root / "smoke"
        build.mkdir()
        smoke.mkdir()
        with patch.object(driver, "_inspect_candidate") as inspect:
            _expect(
                Exception,
                lambda: driver.run(
                    build,
                    smoke,
                    root,
                    project,
                    control,
                    "C14",
                    component,
                    18870,
                    8000,
                ),
                "source.revision",
            )
            inspect.assert_not_called()


def main():
    for check in (
        check_explicit_scope_and_ports,
        check_candidate_command_is_scoped,
        check_session_requires_complete_selected_project,
        check_published_component_mismatch_blocks_effects,
        check_required_teardown_failure_blocks_acceptance,
        check_driver_does_not_repeat_failed_teardown,
        check_absent_receipts_never_reach_docker,
    ):
        check()
        print(f"PASS {check.__name__}", flush=True)
    print("PASS disposable live-canary driver controls; no Docker or live MCP used")


if __name__ == "__main__":
    main()
