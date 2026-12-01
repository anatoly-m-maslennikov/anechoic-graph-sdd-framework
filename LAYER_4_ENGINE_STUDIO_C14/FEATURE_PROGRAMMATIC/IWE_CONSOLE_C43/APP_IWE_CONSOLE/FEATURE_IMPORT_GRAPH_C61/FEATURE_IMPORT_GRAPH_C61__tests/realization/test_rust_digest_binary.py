from hashlib import sha256
import os

import pytest

from ... import stg_projection__pub as projection


@pytest.mark.skipif(
    not os.environ.get("ANECHOIC_C61_CAPTURE_BIN"),
    reason="requires a Rust capture binary with digest support",
)
def test_rust_digest_is_from_parser_input(tmp_path):
    inputs = {
        "main.py": b"import os\n",
        "main.rs": b"use std::io;\nfn main() {}\n",
    }
    for path, data in inputs.items():
        (tmp_path / path).write_bytes(data)
    result = projection._prepare(
        tmp_path,
        {
            "previous": {},
            "changes": None,
            "rebuild": False,
            "force_parse": False,
            "options": [None, [], []],
            "control_root": str(tmp_path),
            "structure_snapshot": None,
        },
    )
    for path, data in inputs.items():
        row = result["capture"]["sources"][path]
        assert row["source"]["status"] == "parsed"
        assert row["sha256"] == sha256(data).hexdigest()
    assert result["capture"]["hashes_complete"]
