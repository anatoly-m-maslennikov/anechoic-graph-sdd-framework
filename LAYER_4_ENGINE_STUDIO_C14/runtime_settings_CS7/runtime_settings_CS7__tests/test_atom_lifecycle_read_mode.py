import pytest

from runtime_settings_CS7.runtime_settings_CS7__public import (
    atom_lifecycle_read_mode,
    parse_container_settings,
)


def test_atom_lifecycle_read_mode_is_global_and_defaults_to_filesystem():
    container = {"http_port": 7777, "mode": "projects"}
    default = parse_container_settings({"container": container})
    assert atom_lifecycle_read_mode(settings=default) == "filesystem"
    configured = parse_container_settings(
        {"container": container, "atom_lifecycle": {"read_mode": "database"}}
    )
    assert atom_lifecycle_read_mode(settings=configured) == "database"


def test_invalid_atom_lifecycle_read_mode_is_rejected():
    with pytest.raises(ValueError, match="read_mode"):
        parse_container_settings(
            {
                "container": {"http_port": 7777},
                "atom_lifecycle": {"read_mode": "other"},
            }
        )
