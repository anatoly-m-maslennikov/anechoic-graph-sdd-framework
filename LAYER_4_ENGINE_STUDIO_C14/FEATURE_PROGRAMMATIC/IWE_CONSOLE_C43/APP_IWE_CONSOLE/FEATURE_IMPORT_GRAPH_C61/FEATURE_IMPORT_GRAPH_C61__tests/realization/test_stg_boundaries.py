"""Keep the authored declarations and both findings on the same snapshot."""

from unittest import TestCase
from unittest.mock import NonCallableMock, patch

from ...stg_boundaries import prepare_boundaries


_BOUNDARIES = prepare_boundaries.__module__


class BoundaryPreparationTests(TestCase):
    def test_analysis_receives_same_ownership_as_access_check(self):
        snapshot = NonCallableMock(
            spec_set=["components", "packages"], components={}, packages={}
        )
        sources, ownership, expected = (
            {"a.py": object()},
            object(),
            [("finding",)],
        )
        with (
            patch(
                f"{_BOUNDARIES}.code_access_occurrences",
                return_value=(set(), []),
            ),
            patch(
                f"{_BOUNDARIES}.build_code_access_ownership",
                return_value=ownership,
            ) as build,
            patch(
                f"{_BOUNDARIES}.check_realization_access", return_value=[]
            ) as check,
            patch(
                f"{_BOUNDARIES}.analyze_state", return_value=expected
            ) as analyze,
        ):
            result = prepare_boundaries(
                "root", "control", snapshot, sources, [], None, {}
            )
        self.assertEqual(([], [], expected), result)
        build.assert_called_once()
        check.assert_called_once_with(
            ownership, sources, []
        )
        analyze.assert_called_once_with("root", sources, ownership=ownership)

    def test_analysis_runs_without_structure(self):
        sources = {"a.py": object()}
        with patch(
            f"{_BOUNDARIES}.analyze_state", return_value=[]
        ) as analyze:
            declarations, findings, state = prepare_boundaries(
                "root", "control", None, sources, [], None, {}
            )
        self.assertEqual(([], []), (declarations, state))
        self.assertEqual(
            [
                (
                    "module:a.py",
                    "a.py",
                    None,
                    None,
                    "Package entry",
                    "denied",
                    "Expected one __shared or __public entry in ., found 0",
                )
            ],
            findings,
        )
        analyze.assert_called_once_with("root", sources, ownership=None)
