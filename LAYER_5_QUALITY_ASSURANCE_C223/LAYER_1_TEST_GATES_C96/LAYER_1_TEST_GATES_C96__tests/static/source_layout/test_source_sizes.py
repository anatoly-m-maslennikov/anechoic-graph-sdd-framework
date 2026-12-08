"""Test formatting-independent size metrics and warning behavior."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import unittest
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96.source_inventory import (
    source_sizes,
)


class SourceSizeTests(unittest.TestCase):
    def test_python_module_counts_nested_statements_once(self):
        source = (
            '"""Module documentation."""\n'
            "import sys\n"
            "def outer(value):\n"
            '    """Function documentation."""\n'
            "    def inner(other):\n"
            "        return other\n"
            "    if value:\n"
            "        return inner(value)\n"
            "    return None\n"
        )
        module, functions = source_sizes.python_size("example.py", source)
        self.assertEqual(7, module)
        self.assertEqual(
            [(3, "outer", 4, 1, 1), (5, "inner", 1, 0, 1)], functions
        )

    def test_names_and_line_wrapping_do_not_change_size(self):
        compact = "def choose(x):\n    return combine(x, 1)\n"
        wrapped = (
            "def choose(descriptive_value):\n"
            "    return combine(\n"
            "        descriptive_value,\n"
            "        1,\n"
            "    )\n"
        )
        self.assertEqual(
            source_sizes.python_size("example.py", compact),
            source_sizes.python_size("example.py", wrapped),
        )

    def test_python_receivers_and_declared_parameters(self):
        source = (
            "class Example:\n"
            "    def run(receiver, value, /, *extra, flag=False, **options):\n"
            "        return value\n"
            "    @classmethod\n"
            "    def make(cls, value, *, flag=False):\n"
            "        return value\n"
            "    @staticmethod\n"
            "    def read(value, extra):\n"
            "        return value\n"
        )
        _, functions = source_sizes.python_size("example.py", source)
        self.assertEqual(
            {"run": 4, "make": 2, "read": 2},
            {name: count for _, name, _, _, count in functions},
        )

    def test_web_statements_and_svelte_script_positions(self):
        source = (
            "function run(this: object, value: number, ...rest: number[]) {\n"
            "  if (value) { return rest.length; }\n"
            "  return 0;\n"
            "}\n"
            "const compact = (value: number) => value;\n"
        )
        probe = {"path": "example.ts", "source": source}
        svelte = {
            "path": "Example.svelte",
            "source": '<script lang="ts">\n' + source + "</script>",
        }
        typescript, component = source_sizes.web_sizes(
            source_sizes.sources.ROOT, [probe, svelte]
        )
        self.assertEqual(
            (6, [(1, "run", 3, 1, 2), (5, "compact", 1, 0, 1)]), typescript
        )
        self.assertEqual(
            (6, [(2, "run", 3, 1, 2), (6, "compact", 1, 0, 1)]), component
        )

    def test_limits_pass_at_threshold_and_report_above(self):
        metrics = tuple(source_sizes.LIMITS.values())
        modes = dict.fromkeys(source_sizes.LIMITS, "warning")
        with (
            redirect_stderr(StringIO()) as output,
            patch.object(source_sizes, "_measurements") as measurements,
        ):
            measurements.return_value = [
                ("example.py", (metrics[0], [(1, "exact", *metrics[1:])]))
            ]
            self.assertEqual(0, source_sizes.check(Path(), modes))
            self.assertEqual("", output.getvalue())
            measurements.return_value = [
                ("example.py", (151, [(1, "over", 26, 5, 6)]))
            ]
            self.assertEqual(0, source_sizes.check(Path(), modes))
            self.assertEqual(4, output.getvalue().count(": warning:"))
            self.assertEqual(
                1, source_sizes.check(Path(), modes | {"nesting": "error"})
            )
            measurements.reset_mock()
            self.assertEqual(
                0, source_sizes.check(Path(), dict.fromkeys(modes, "off"))
            )
            measurements.assert_not_called()


if __name__ == "__main__":
    unittest.main()
