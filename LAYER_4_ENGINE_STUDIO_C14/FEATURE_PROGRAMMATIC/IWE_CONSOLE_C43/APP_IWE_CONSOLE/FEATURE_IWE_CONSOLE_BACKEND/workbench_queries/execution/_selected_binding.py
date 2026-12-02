"""Verify the selected kernel's Model and continuity binding."""

import json
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    PROJECT_SELECTION,
    WorkbenchUnavailableError,
)


def _catalog(binding):
    directory, fingerprint, digest = binding.model_pin
    root = Path(directory)
    model = (root / "model.json").read_bytes()
    structure = binding.selection.structure_snapshot.read_bytes()
    descriptor = json.loads(model)
    if (
        sha256(model).hexdigest() != digest
        or descriptor["model_sha256"] != fingerprint
    ):
        raise ValueError("Lifecycle Model descriptor differs from Runtime pin")
    modules = {}
    if "module_sources" not in descriptor:
        for name, expected in descriptor["modules"].items():
            if Path(name).name != name or not name.endswith(".py"):
                raise ValueError("Invalid lifecycle Model module name")
            raw = (root / "anechoic_runtime_model" / name).read_bytes()
            if sha256(raw).hexdigest() != expected:
                raise ValueError(
                    "Lifecycle Model module differs from Runtime pin"
                )
            modules[name] = raw.decode("utf-8")
    return {
        "model": model.decode("utf-8"),
        "structure": structure.decode("utf-8"),
        "modules": modules,
    }


def _continuation_selection(selection):
    record = PROJECT_SELECTION.dump_python(selection, mode="json")
    return {**record, "structure_snapshot": None}


class SelectedContinuity:
    def __init__(self, predecessor, expected, root_identity):
        if predecessor.committed_launch_id is None:
            raise WorkbenchUnavailableError(
                "Predecessor startup is unconfirmed"
            )
        self._observations = predecessor._observations
        self.authority = self._observations.continuity_handle
        self._expected = _continuation_selection(expected)
        self._root_identity = root_identity
        self._predecessor_catalog = predecessor.catalog_id
        self._predecessor_launch = predecessor.committed_launch_id
        self._handoff_id = str(uuid4())
        self._record = None

    def status(self):
        return self._observations.continuity_status()["state"]

    def bind(self, binding, catalog_id, structure):
        root = binding.selection.root
        info = root.stat()
        selected = _continuation_selection(binding.selection)
        if (
            selected != self._expected
            or root.resolve(strict=True) != root
            or (info.st_dev, info.st_ino) != self._root_identity
        ):
            raise WorkbenchUnavailableError(
                "Selected successor binding changed"
            )
        encoded = json.dumps(
            selected,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        ).encode("utf-8")
        successor = {
            "selection_sha256": sha256(encoded).hexdigest(),
            "manifest_sha256": binding.selection.manifest_sha256,
            "model_fingerprint": binding.model_pin[1],
            "model_descriptor_sha256": binding.model_pin[2],
            "structure_sha256": sha256(structure).hexdigest(),
            "catalog_generation": catalog_id,
            "root_device": info.st_dev,
            "root_inode": info.st_ino,
        }
        if self._record is not None:
            if (
                self.status() != "pending"
                or self._record["successor"] != successor
            ):
                raise WorkbenchUnavailableError(
                    "Selected handoff cannot be reused"
                )
            return self._record
        witness = self._observations.seal_continuation(
            self._handoff_id, successor
        )
        self._record = {
            "handoff_id": self._handoff_id,
            "predecessor_catalog": self._predecessor_catalog,
            "predecessor_launch_id": self._predecessor_launch,
            "successor": successor,
            "witness": witness,
        }
        return self._record
