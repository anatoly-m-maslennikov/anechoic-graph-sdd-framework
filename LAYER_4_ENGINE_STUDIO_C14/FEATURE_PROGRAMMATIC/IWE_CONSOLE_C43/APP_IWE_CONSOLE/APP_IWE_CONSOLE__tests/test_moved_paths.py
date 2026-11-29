"""Check paths used by the relocated Workbench in a checkout or image."""

from pathlib import Path
import unittest

APP = Path(__file__).resolve().parents[1]
STUDIO = APP.parents[1]


class MovedPathsTests(unittest.TestCase):
    def test_checkout_paths(self):
        self.assertEqual(
            APP,
            STUDIO / "FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE",
        )
        self.assertTrue(
            (STUDIO / "FEATURE_PROGRAMMATIC/FEATURE_TOOLS").is_dir()
        )
        self.assertTrue(
            (
                STUDIO / "FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP"
            ).is_dir()
        )
        self.assertTrue(
            (APP / "FEATURE_IWE_CONSOLE_FRONTEND/package.json").is_file()
        )


if __name__ == "__main__":
    unittest.main()
