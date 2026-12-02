"""Replay the installed Framework upgrade and Current status authority."""

from hashlib import sha256
from pathlib import Path
from shutil import copy2, copytree

import pytest
import yaml
from LAYER_1_BUILD_IMAGE_C81.input_selection.input_selection__shared import (
    read_release_selection,
)
from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    LocalReleaseError,
    _file_identity,
)
from LAYER_2_LOCAL_RELEASE_C63.release_preparation.local_release_package_phases import (
    copy_product,
    stage_active_sources,
)

from test_an_t_4191_current_status import _change, _draft, _prepare

pytest_plugins = ("test_an_t_4191_current_status",)

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "_anechoic_anechoic"
INSTALLED = PROJECT / "000_ANECHOIC_framework"
SPECS = {
    "AN-S-4914": ("LAYER_1_META_ONTOLOGY_C9", "CONTINUANT_PITCHFORK_C9", 5, 6),
    "AN-S-1604": ("LAYER_2_META_METHODOLOGY_C58", "OCCURRENT_METRONOME_C58", 40, 41),
    "AN-S-1831": ("LAYER_2_META_METHODOLOGY_C58", "OCCURRENT_METRONOME_C58", 2, 3),
}


def _version(path):
    return yaml.safe_load(path.read_text().split("---", 2)[1])["state"]["version"]


def _one(root, atom, suffix="-*.md"):
    (path,) = root.rglob(atom + suffix)
    return path


def _upgrade(project, tmp_path):
    installed = project.control_root / "000_ANECHOIC_framework"
    installed.mkdir()
    for layer in ("LAYER_1_META_ONTOLOGY_C9", "LAYER_2_META_METHODOLOGY_C58"):
        copytree(INSTALLED / layer, installed / layer)
    (installed / "config.toml").write_text("owned project config\n")
    (installed / "applicable_methodology").mkdir()
    (installed / "applicable_methodology/owned.md").write_text("owned content\n")
    (project.control_root / "owned.md").write_text("project carrier\n")

    archives = {}
    for atom, (layer, component, previous, current) in SPECS.items():
        old = _one(installed / layer, atom)
        assert _version(old) == previous
        source = _one(project.control_root / component, atom)
        assert _version(source) == current
        archived = _one(
            PROJECT / "ONTOLOGY_SCORE_C82" / component / "09_archived",
            atom,
            f"@{previous}-*.md",
        )
        target = project.control_root / component / "09_archived" / archived.name
        target.parent.mkdir(parents=True, exist_ok=True)
        copy2(archived, target)
        archives[target] = target.read_bytes()

    selection = read_release_selection(project.root)
    staged = tmp_path / "prepared-product"
    staged.mkdir()
    identity = stage_active_sources(project.root, selection, staged)
    package = tmp_path / "prepared-package"
    package.mkdir()
    (package / "manifest.md").write_bytes(project.manifest_path.read_bytes())
    package_identity = {"manifest.md": _file_identity(package / "manifest.md")}
    candidate = _one(staged / "LAYER_2_META_METHODOLOGY_C58", "AN-S-1604")
    candidate_bytes = candidate.read_bytes()
    candidate.write_bytes(candidate_bytes + b"altered")
    before_refusal = {
        path: path.read_bytes() for path in installed.rglob("*") if path.is_file()
    }
    with pytest.raises(LocalReleaseError, match="package-verification-failed"):
        copy_product(
            project.root,
            selection,
            None,
            package,
            package_identity,
            staged,
            identity,
            installed,
        )
    assert before_refusal == {
        path: path.read_bytes() for path in installed.rglob("*") if path.is_file()
    }
    candidate.write_bytes(candidate_bytes)
    copy_product(
        project.root,
        selection,
        None,
        package,
        package_identity,
        staged,
        identity,
        installed,
    )

    for atom, (layer, component, previous, current) in SPECS.items():
        delivered = _one(installed / layer, atom)
        canonical = _one(project.control_root / component, atom)
        assert _version(delivered) == current
        assert (
            sha256(delivered.read_bytes()).digest()
            == sha256(canonical.read_bytes()).digest()
        )
    for atom in ("AN-S-2125", "AN-S-4913"):
        delivered = _one(installed / "LAYER_1_META_ONTOLOGY_C9", atom)
        canonical = _one(project.control_root / "CONTINUANT_PITCHFORK_C9", atom)
        assert delivered.read_bytes() == canonical.read_bytes()
    assert all(path.read_bytes() == raw for path, raw in archives.items())
    assert (installed / "config.toml").read_text() == "owned project config\n"
    assert (
        installed / "applicable_methodology/owned.md"
    ).read_text() == "owned content\n"
    assert (project.control_root / "owned.md").read_text() == "project carrier\n"
    return installed


@pytest.mark.parametrize(
    "case", ["accepted", "missing", "changed", "stale", "wrong_project"]
)
def test_upgrade_and_current_authority(admitted, tmp_path, monkeypatch, case):
    project, socket, publish_sources = admitted
    _upgrade(project, tmp_path)
    draft = _draft(project, socket)
    if case in {"missing", "changed"}:
        source = _one(project.control_root / "OCCURRENT_METRONOME_C58", "AN-S-1604")
        if case == "missing":
            source.unlink()
        else:
            source.write_bytes(source.read_bytes() + b"\n")
    if case == "stale":
        publish_sources(model_sha256="0" * 64)
    original_project = project
    if case == "wrong_project":
        project = _prepare(tmp_path / "other")
        assert project.manifest_sha256 == original_project.manifest_sha256
        original = original_project.root / draft["path"]
        other = project.root / draft["path"]
        other.parent.mkdir(parents=True, exist_ok=True)
        other.write_bytes(original.read_bytes())
    before = {
        p.relative_to(project.root): p.read_bytes() for p in project.root.rglob("*.md")
    }
    reply = _change(project, socket, draft, bound_instance=original_project.instance_id)
    if case == "accepted":
        assert "error" not in reply, reply
        saved = reply["result"]["value"]["source"]["saved"]
        assert saved["status"] == "ready"
        assert (project.root / saved["path"]).is_file()
    else:
        expected = {
            "missing": "pinned Current Status Specification is missing",
            "changed": "changed or is invalid",
            "stale": "Current Status authority is missing or stale",
            "wrong_project": "differs from the Project binding",
        }
        assert expected[case] in reply.get("error", {}).get("message", ""), reply
        assert before == {
            p.relative_to(project.root): p.read_bytes()
            for p in project.root.rglob("*.md")
        }
