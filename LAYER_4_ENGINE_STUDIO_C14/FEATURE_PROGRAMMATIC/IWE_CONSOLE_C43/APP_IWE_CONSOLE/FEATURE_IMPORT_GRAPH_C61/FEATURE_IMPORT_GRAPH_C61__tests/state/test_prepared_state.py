"""The deferred state checker uses only the captured source facts."""

import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.STATE_ANALYSIS import (
    STATE_ANALYSIS__shared as state,
)


class PreparedStateTest(unittest.TestCase):
    def test_round_trip_keeps_cases_when_source_changes(self):
        source = SimpleNamespace(language="python", status="ok")
        text = {"action.py": "def action():\n    return 1\n"}
        inputs = state.prepare_state_inputs(
            {"action.py": source}, None, text.__getitem__, code_units=[]
        )
        inputs = json.loads(json.dumps(inputs))
        text.clear()
        checked = []

        def verify(_lean, actions):
            checked.extend(actions)
            return [
                {"status": "hasEffects", "events": [], "violations": []}
                for _ in actions
            ]

        with (
            patch.object(state, "_find_lean", return_value="lean"),
            patch.object(state, "_check_actions", side_effect=verify),
        ):
            findings = state.check_state_inputs(inputs)
        self.assertTrue(checked)
        self.assertEqual("action.py", findings[0][1])
        self.assertEqual("python", findings[0][2])

    def test_missing_lean_remains_unresolved(self):
        inputs = {
            "languages": {"action.py": "python"},
            "problems": {},
            "actions": [],
            "graph_mode": True,
        }
        with patch.object(state, "_find_lean", return_value=None):
            (finding,) = state.check_state_inputs(inputs)
        self.assertEqual("unresolved", finding[6])


if __name__ == "__main__":
    unittest.main()
