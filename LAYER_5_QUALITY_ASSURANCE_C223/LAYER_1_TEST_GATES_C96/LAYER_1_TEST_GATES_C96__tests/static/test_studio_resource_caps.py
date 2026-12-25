"""Check the Beta Static rule without launching the runtime."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from LAYER_1_TEST_GATES_C96.language_checks.studio_resource_caps import (
    BETA,
    NATIVE,
    PRIVATE_BOUNDS,
    PROJECTION,
    findings,
)


class BetaResourceCaps(unittest.TestCase):
    def test_reports_counters_and_quota_controls_but_not_control_framing(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for path in PRIVATE_BOUNDS:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text('', encoding='utf-8')
            native = root / NATIVE / 'c202.rs'
            native.write_text('const CONTROL_LIMIT: usize = 4096;\n', encoding='utf-8')
            self.assertEqual(list(findings(root)), [])
            native.write_text('const EXECUTE_LIMIT: usize = 160 * 1024 * 1024;\n', encoding='utf-8')
            (root / PROJECTION / 'BuildNativeProjection.lean').write_text(
                'unless staged.byteSize ≤ 16777216 do throw e\n', encoding='utf-8',
            )
            (root / BETA / 'launch.sh').write_text('    --cpus=2\n', encoding='utf-8')
            self.assertEqual(len(list(findings(root))), 3)


if __name__ == '__main__':
    unittest.main()
