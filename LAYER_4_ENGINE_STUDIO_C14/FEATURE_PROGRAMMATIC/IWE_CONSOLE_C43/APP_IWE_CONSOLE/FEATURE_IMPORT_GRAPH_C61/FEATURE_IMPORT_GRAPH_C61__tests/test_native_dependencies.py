"""Check static dependency facts through the normal C61 Graph build."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61 import (
    realization_graph_cli,
    source,
)

_FIXTURES = {
    "Cargo.toml": '[package]\nname = "fixture"\n[dependencies]\nserde = "1"\n',
    "rust/lib.rs": (
        "mod helper;\nuse crate::helper::{work, task as alias};\n"
        "use helper::work as local_work;\n"
        "use serde::Serialize;\n"
    ),
    "rust/helper.rs": "pub fn work() {}\npub fn task() {}\n",
    "shell/main.sh": '#!/bin/bash\nsource "./helpers.sh"\n. "$dynamic"\n',
    "shell/helpers.sh": "echo fixture\n",
    "go.mod": "module example.net/fixture\nrequire example.org/lib v1.0.0\n",
    "app.go": (
        'package app\nimport (\n"example.net/fixture/pkg"\n'
        '"example.org/lib/x"\n)\n'
    ),
    "pkg/helper.go": "package pkg\n",
    "app/Main.java": (
        "package app;\nimport library.Helper;\n"
        "import static library.Helper.action;\n"
    ),
    "library/Helper.java": "package library;\nclass Helper {}\n",
    "app/Main.cs": "using Library.Tools;\nnamespace App;\nclass Main {}\n",
    "library/Tools.cs": "namespace Library.Tools;\nclass Tools {}\n",
    "php/main.php": "<?php\nuse Library\\Helper;\nrequire './helper.php';\n",
    "php/helper.php": "<?php\nnamespace Library;\nclass Helper {}\n",
    "infra/main.tf": (
        'module "local" {\n source = "./db"\n}\n'
        'module "remote" {\n source = "example/db/aws"\n}\n'
    ),
    "infra/db/main.tf": 'resource "test" "local" {}\n',
    "cpp/main.cpp": (
        '#include "helper.hpp"\n#include <vector>\nimport helpers;\n'
    ),
    "cpp/helper.hpp": "class Helper {};\n",
    "cpp/module.cpp": "module helpers;\n",
}

_BROKEN = {
    "broken.sh": "if true; then\n",
    "broken.rs": "mod ;\n",
    "broken.go": "package\n",
    "broken.java": "import ;\n",
    "broken.cs": "using ;\n",
    "broken.php": "<?php function (\n",
    "broken.tf": 'module "local" {\n',
    "broken.cpp": "int main( {\n",
}


class NativeDependencyTests(unittest.TestCase):
    def setUp(self):
        if source._rust_binary() is None:
            self.skipTest("set ANECHOIC_C61_CAPTURE_BIN for native parsers")
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()

    def test_builds_module_import_rows_for_all_native_grammars(self):
        for path, content in (_FIXTURES | _BROKEN).items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        graph = realization_graph_cli._build(
            {"root": str(self.root), "config": {"python_roots": ["."]}}
        )
        findings = {
            (row[1], row[3]): (row[2], row[6]) for row in graph["occurrences"]
        }
        fixtures = {
            ("shell/main.sh", "./helpers.sh"): "module:shell/helpers.sh",
            ("rust/lib.rs", "helper"): "module:rust/helper.rs",
            ("rust/lib.rs", "crate::helper::work"): "module:rust/helper.rs",
            ("rust/lib.rs", "helper::work"): "module:rust/helper.rs",
            ("rust/lib.rs", "crate::helper::task"): "module:rust/helper.rs",
            ("app.go", "example.net/fixture/pkg"): "package:local:pkg",
            ("app/Main.java", "library.Helper"): "module:library/Helper.java",
            ("app/Main.java", "library.Helper.action"): (
                "module:library/Helper.java"
            ),
            ("app/Main.cs", "Library.Tools"): "package:local:library",
            ("php/main.php", "Library\\Helper"): "module:php/helper.php",
            ("php/main.php", "./helper.php"): "module:php/helper.php",
            ("infra/main.tf", "./db"): "package:local:infra/db",
            ("cpp/main.cpp", "helper.hpp"): "module:cpp/helper.hpp",
            ("cpp/main.cpp", "helpers"): "module:cpp/module.cpp",
        }
        for (path, written), target in fixtures.items():
            with self.subTest(path=path, written=written):
                self.assertEqual(
                    (target, "internal"),
                    findings.get((f"module:{path}", written)),
                )
        for path, written in (
            ("rust/lib.rs", "serde::Serialize"),
            ("app.go", "example.org/lib/x"),
            ("infra/main.tf", "example/db/aws"),
            ("cpp/main.cpp", "<vector>"),
        ):
            with self.subTest(path=path, written=written):
                target, status = findings[(f"module:{path}", written)]
                self.assertEqual("external", status)
                self.assertTrue(target.startswith("package:external:"))
        self.assertEqual(
            (None, "unresolved"),
            findings["module:shell/main.sh", '"$dynamic"'],
        )
        statuses = {row[3]: row[4] for row in graph["nodes"]}
        for path in _BROKEN:
            with self.subTest(path=path):
                self.assertEqual("parse_error", statuses[path])
