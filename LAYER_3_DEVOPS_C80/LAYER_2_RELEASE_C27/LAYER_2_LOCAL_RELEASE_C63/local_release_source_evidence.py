"""Hash the source inputs and environment for Local Release gate proofs."""

import json
import os
import sys
from hashlib import sha256
from pathlib import Path

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    _LAYER_NAMES,
    _file_identity,
    _walk_regular_files,
)

_OWNED = (*map(Path, _LAYER_NAMES), Path(".agents/skills/ane"))
_EXCLUDED = frozenset(
    {
        ".git",
        ".anechoic_runtime",
        ".anechoic_tmp",
        ".anechoic_install",
        "000_anechoic_framework",
        ".venv",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "__pycache__",
        "node_modules",
        ".vite",
    }
)


def source_identity(root, runner_root, *, external=True):
    digest = sha256()
    _hash_tree(digest, root)
    if external and runner_root != root:
        _hash_tree(digest, runner_root)
    digest.update(json.dumps(test_environment()).encode())
    return digest.hexdigest()


def test_environment():
    image_fanout = os.environ.get("ANECHOIC_TEST_IMAGE_FANOUT")
    return (
        sys.platform,
        os.uname().machine,
        sys.version,
        os.environ.get("PATH"),
        os.environ.get("DOCKER_HOST"),
        os.environ.get("DOCKER_CONTEXT"),
        os.environ.get("ANECHOIC_TEST_IMAGE_DEADLINES"),
        os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"),
        os.environ.get("ANECHOIC_TEST_FANOUT"),
        os.environ.get("PLAYWRIGHT_BROWSERS_PATH"),
        *((image_fanout,) if image_fanout is not None else ()),
    )


def _hash_tree(digest, root):
    digest.update(str(root).encode())
    files = _walk_regular_files(
        root,
        excluded_directories=_EXCLUDED,
        excluded_root_directories=frozenset(
            name.casefold() for name in _LAYER_NAMES
        ),
    )
    for path in files:
        relative = path.relative_to(root)
        if any(relative.is_relative_to(owned) for owned in _OWNED):
            continue
        encoded = json.dumps(
            (relative.as_posix(), _file_identity(path)), ensure_ascii=True
        )
        digest.update(encoded.encode())
