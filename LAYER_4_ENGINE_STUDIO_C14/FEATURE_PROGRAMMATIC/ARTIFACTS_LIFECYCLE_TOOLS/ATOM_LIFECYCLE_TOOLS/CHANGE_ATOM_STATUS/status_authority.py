"""Bind the Current Status decision to the Project catalog and its carriers."""

from pathlib import Path

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    formal_spec_request,
)

from .status_policy import check_transition, exact_reference, status


_OWNERS = {
    "AN-S-1604": ("C58", "DOM/MTD"),
    "AN-S-1831": ("C58", "DOM/MTD"),
    "AN-S-2125": ("C9", "DOM/CONT"),
    "AN-S-4913": ("C9", "DOM/CONT"),
    "AN-S-4914": ("C9", "DOM/CONT"),
}
_STATUS_SUBJECTS = {
    "AN-S-2125": "/Atom.Header.State.Status",
    "AN-S-4913": "//Specification.Header.State.Status",
    "AN-S-4914": "//Ticket.Header.State.Status",
}
_FAMILIES = {"SPEC": "AN-S-4913", "TKT": "AN-S-4914"}


class StatusAuthority:
    def __init__(self, catalog, binding, instance, reader, read_catalog):
        self._catalog = catalog
        self._reader = reader
        self._read_catalog = read_catalog
        self._pins = {}
        self._statuses = {}
        self._binding = authority = self._authority(catalog)
        control = reader.control_root.relative_to(reader.root)
        manifest = reader.root / binding["manifest_path"]
        if (
            authority["instance"] != instance
            or str(reader.root)
            not in (authority["root"], authority["host_root"])
            or authority["control"] != control.as_posix()
            or reader.root / authority["manifest_path"] != manifest
            or authority["manifest_sha256"] != binding["manifest_sha256"]
            or authority["manifest_ref"] != catalog.components["C00"]["ref"]
        ):
            raise ValueError(
                "Current Status authority differs from the Project binding"
            )
        self._manifest = manifest, authority["manifest_sha256"]
        self._framework = authority.get("framework")
        rows = authority.get("specifications") or ()
        if self._framework is not None:
            if (
                rows
                or catalog.model["declarations"] is not None
                or self._framework.get("version") != 1
                or self._framework.get("model_sha256")
                != authority["model_sha256"]
                or self._framework.get("policy") != authority["policy"]
            ):
                raise ValueError(
                    "Invalid or ambiguous Framework Status authority"
                )
            self._statuses = {
                atom_id: frozenset(self._framework["status_domains"][family])
                for family, atom_id in _FAMILIES.items()
            }
            return
        if (
            "declarations" in catalog.model
            and catalog.model["declarations"] is None
        ):
            raise ValueError(
                "Reviewed Model has no admitted Framework Status authority"
            )
        for row in rows:
            atom_id = row["atom_id"]
            if atom_id in self._pins or not row["admitted"]:
                raise ValueError(
                    f"Ambiguous Current Status Specification {atom_id}"
                )
            path = Path(row["path"])
            if (
                path.is_absolute()
                or path.as_posix() != row["path"]
                or ".." in path.parts
                or not path.is_relative_to(control)
                or path.suffix != ".md"
                or not path.name.startswith(atom_id + "-")
            ):
                raise ValueError(
                    f"Unsafe Current Status Specification path for {atom_id}"
                )
            self._pins[atom_id] = (
                row["ref"],
                reader.root / path,
                row["sha256"],
            )
        if self._pins.keys() != _OWNERS.keys():
            missing = sorted(_OWNERS.keys() - self._pins.keys())
            raise ValueError(
                f"Missing Current Status Specifications {missing}"
            )
        self._bind_model(catalog.model, control)

    @staticmethod
    def _authority(catalog):
        authority = catalog.structure.get("status_authority")
        if (
            not authority
            or authority.get("policy") != "direct_atom_status"
            or not authority.get("source_generation")
            or authority.get("model_sha256")
            != catalog.model.get("model_sha256")
            or authority.get("model_sha256")
            != catalog.structure.get("model_sha256")
        ):
            raise ValueError("Current Status authority is missing or stale")
        return authority

    def _bind_model(self, model, control):
        declarations = model.get("declarations") or ()
        bindings = model.get("bindings", {}).get("declarations", ())
        for atom_id, ending in _STATUS_SUBJECTS.items():
            ref, path, _ = self._pins[atom_id]
            source = path.relative_to(self._reader.root / control).as_posix()
            exact = f"{source}@{ref.partition('@')[2]}"
            subjects = [
                subject
                for origin, subject, _ in declarations
                if origin == exact
            ]
            values = [
                entry["arguments"].get("allowed_values")
                for subject, entry in bindings
                if subject in subjects and subject.endswith(ending)
            ]
            if len(values) != 1 or not values[0]:
                raise ValueError(
                    f"Model has no unique admitted Status Specification for {ref}"
                )
            self._statuses[atom_id] = frozenset(values[0])

    def check_transition(self, source, target):
        check_transition(source, target)
        allowed = self._statuses[_FAMILIES[source.header["atom_family"]]]
        if target not in allowed or (
            target != "archived" and status(source) not in allowed
        ):
            raise ValueError(
                "Transition is outside the admitted Project Model Status values"
            )

    def recheck(self):
        if not self._reader.matches_digest(*self._manifest):
            raise ValueError("Project Manifest changed before Status effects")
        if self._framework is None:
            self._recheck_project_sources()
        if self._framework is not None:
            current = formal_spec_request(
                "read_reviewed_status_authority",
                control_root=str(self._reader.control_root),
                model=self._catalog.model,
            )
            if current != self._framework:
                raise ValueError(
                    "Delivered Framework Status authority changed before effects"
                )
        catalog = self._read_catalog()
        if (
            catalog.generation != self._catalog.generation
            or catalog.model != self._catalog.model
            or self._authority(catalog) != self._binding
        ):
            raise ValueError("Current Status authority changed before effects")

    def _recheck_project_sources(self):
        seen = set()
        for atom_id, path in self._reader.active_declaration_paths(self._pins):
            ref, expected, digest = self._pins[atom_id]
            if atom_id in seen or path != expected:
                raise ValueError(
                    f"Ambiguous or changed Current Status Specification {ref}"
                )
            seen.add(atom_id)
            try:
                carrier = self._reader.read(path)
            except OSError as error:
                raise ValueError(
                    f"Current Status Specification {ref} changed or is missing"
                ) from error
            header = carrier.header
            owner, lens = _OWNERS[atom_id]
            if (
                carrier.digest != digest
                or header["atom_id"] != atom_id
                or exact_reference(header) != ref
                or status(carrier) != "active"
                or header["atom_family"] != "SPEC"
                or header["container"] != {"component": owner}
                or header["context"].get("lens") != lens
            ):
                raise ValueError(
                    f"Current Status Specification {ref} changed or is invalid"
                )
        if seen != self._pins.keys():
            raise ValueError(
                "A pinned Current Status Specification is missing"
            )

    def receipt(self, source, target):
        authority = self._binding
        return {
            "authority_owner": "framework" if self._framework else "project",
            "project": authority["instance"],
            "manifest_ref": authority["manifest_ref"],
            "manifest_path": authority["manifest_path"],
            "manifest_sha256": authority["manifest_sha256"],
            "catalog_generation": self._catalog.generation,
            "source_generation": authority["source_generation"],
            "model_sha256": authority["model_sha256"],
            "policy": authority["policy"],
            "transition": {
                "family": source.header["atom_family"],
                "template": source.header["context"].get("template"),
                "from": status(source),
                "to": target,
            },
            **({"framework": self._framework} if self._framework else {}),
            "specifications": [
                {
                    "ref": ref,
                    "path": path.relative_to(self._reader.root).as_posix(),
                    "sha256": digest,
                }
                for ref, path, digest in self._pins.values()
            ],
        }
