"""Collect source-layer files for runtime image admission."""

import os
from pathlib import Path

from .runtime_images_common import _excluded_file

_SOURCE_LAYERS = ("LAYER_1_META_ONTOLOGY_C9", "LAYER_2_META_METHODOLOGY_C58")


class ImageSourceLayers:
    def _source_layer_files(self, root, selected, unavailable):
        for layer in _SOURCE_LAYERS:
            source = root / layer
            if source.is_symlink() or not source.is_dir():
                raise self._input_error()
            count = 0
            for current, directories, names in os.walk(
                source, followlinks=False, onerror=unavailable
            ):
                for name in directories:
                    path = Path(current) / name
                    if path.is_symlink() or not path.is_dir():
                        raise self._input_error()
                for name in names:
                    if _excluded_file(name):
                        continue
                    path = Path(current) / name
                    if (
                        path.is_symlink()
                        or not path.is_file()
                        or path.suffix != ".md"
                    ):
                        raise self._input_error()
                    selected.add(path)
                    count += 1
            if not count:
                raise self._input_error()
