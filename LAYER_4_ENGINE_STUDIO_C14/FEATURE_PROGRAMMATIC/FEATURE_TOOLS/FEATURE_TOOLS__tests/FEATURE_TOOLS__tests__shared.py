"""Build the legacy candidate schema for regression tests with staged sources."""

from __future__ import annotations

import argparse
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
WORKBENCH = TOOLS.parent.parent / "IWE_CONSOLE_C43/APP_IWE_CONSOLE"
sys.path.insert(0, str(TOOLS.parents[2]))
sys.path.insert(0, str(TOOLS.parent))
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(WORKBENCH))

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared import (  # noqa: E402
    resolve_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    compile_content_constraints,
    load_content_constraints,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    compile_atom_population_model,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    compile_header_constraints,
    load_header_constraints,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    compile_header_ordering,
    load_header_ordering,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    compile_placement,
    load_placement,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    compile_role_form,
    load_role_form,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared import (  # noqa: E402
    canonical_role_name,
    carrier_read_view,
    carrier_status_folder,
    matches_named_value,
    named_value_token,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared import (  # noqa: E402
    parse_carrier,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared import (  # noqa: E402
    header_value,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared import (  # noqa: E402
    SubjectNotationError,
    parse_subject_expression,
    render_subject,
)
from KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import compile_content_schema  # noqa: E402
from IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__shared import (  # noqa: E402
    compile_schema,
    load_image_schema,
    schema_asset,
)

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    bootstrap_rows,
    inventory,
    read_selected,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import (  # noqa: E402
    compile_header_relation_rules,
    load_header_relation_rules,
)
from FEATURE_PROGRAMMATIC.FEATURE_FORMAL_MODEL_ENGINE.FEATURE_FORMAL_MODEL_ENGINE__shared import (  # noqa: E402
    Atom,
    DEPENDENCIES_CLAIM_SHA256,
    dependencies_are_distinct,
    verify_packaged_dependencies_check,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__tests.legacy_work_report_model import (  # noqa: E402
    compile_work_report_target,
    verify_work_report_target,
)

_DEPENDENCIES_SUBJECT = (
    "ANECHOIC_MODEL <+ Atom.Header.Context.Topics.Dependencies"
)


@dataclass(
    config=ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True),
    frozen=True,
)
class CandidateSchema:
    workbench: object
    role_form: object
    header_constraints: object
    content_constraints: object
    placement: object = None
    atom_dependencies_check: bool = False
    work_report_target: dict | None = None
    header_relation_rules: dict | None = None
    atom_population_model: bool = False
    header_ordering: list | None = None

    def header(self, mode):
        return self.workbench.header(mode)

    @property
    def content(self):
        return self.workbench.content

    def validate_role_form(self, role, form):
        self.role_form.validate(role, form)

    def validate_atom_dependencies(self, metadata):
        present, values = header_value(metadata, "topics.dependencies")
        if not present:
            return
        if (
            isinstance(values, dict)
            and set(values) <= {"continuant", "occurrent"}
            and all(isinstance(group, list) for group in values.values())
        ):
            values = [item for group in values.values() for item in group]
        if not isinstance(values, list) or any(
            type(value) is not str for value in values
        ):
            raise ValueError("Topic Dependencies require a list of strings.")
        if not dependencies_are_distinct(Atom(tuple(values))):
            raise ValueError("Topic Dependencies must be distinct.")


class _MemoryAsset:
    def __init__(self, payload):
        self.payload = payload

    def is_symlink(self):
        return False

    def is_file(self):
        return True

    def read_bytes(self):
        return json.dumps(
            self.payload,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode()


def _canonical(payload):
    return json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()


def load_candidate_schema(path: Path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("candidate schema is missing or is a symlink")
    try:
        payload = json.loads(path.read_bytes())
        required = {
            "schema_version",
            "workbench",
            "role_form",
            "header_constraints",
            "content_constraints",
            "digest",
        }
        optional = {
            "placement",
            "atom_dependencies_check",
            "work_report_target",
            "header_relation_rules",
            "atom_population_model",
            "header_ordering",
        }
        if (
            not isinstance(payload, dict)
            or not required <= payload.keys() <= required | optional
        ):
            raise ValueError("invalid candidate schema shape")
        digest = payload.pop("digest")
        if (
            payload["schema_version"] != 2
            or type(payload["schema_version"]) is not int
        ):
            raise ValueError("unsupported candidate schema version")
        if digest != hashlib.sha256(_canonical(payload)).hexdigest():
            raise ValueError("candidate schema digest mismatch")
        workbench = load_image_schema(_MemoryAsset(payload["workbench"]))
        source_pins = payload["workbench"]["sources"]
        source_ids = {pin["atom_id"] for pin in source_pins}
        check = _validate_dependency_pin(payload, source_pins)
        work_report_target = payload.get("work_report_target")
        if "work_report_target" in payload:
            verify_work_report_target(work_report_target)
        if (
            "atom_population_model" in payload
            and payload["atom_population_model"] is not True
        ):
            raise ValueError("Invalid Atom population model")
        return CandidateSchema(
            workbench,
            load_role_form(payload["role_form"], source_ids),
            load_header_constraints(payload["header_constraints"], source_ids),
            load_content_constraints(
                payload["content_constraints"], source_ids
            ),
            load_placement(payload["placement"])
            if "placement" in payload
            else None,
            check,
            work_report_target,
            load_header_relation_rules(payload["header_relation_rules"])
            if "header_relation_rules" in payload
            else None,
            payload.get("atom_population_model", False),
            load_header_ordering(payload["header_ordering"])
            if "header_ordering" in payload
            else None,
        )
    except (
        OSError,
        KeyError,
        TypeError,
        UnicodeError,
        json.JSONDecodeError,
    ) as error:
        raise ValueError(f"invalid candidate schema: {error}") from error


def _validate_dependency_pin(payload, source_pins):
    check = "atom_dependencies_check" in payload
    if check:
        pin = payload["atom_dependencies_check"]
        if (
            not isinstance(pin, dict)
            or set(pin) != {"claim_sha256", "source"}
            or pin["claim_sha256"] != DEPENDENCIES_CLAIM_SHA256
            or source_pins.count(pin["source"]) != 1
        ):
            raise ValueError("Invalid reviewed Atom Dependencies check")
        verify_packaged_dependencies_check()
    return check


def _reject_unreviewed_dependencies(
    row, body, iter_formal_claims, parse_native_model_claim
):
    for code in iter_formal_claims(body.decode("utf-8")):
        if "dependencies_are_distinct" in code:
            parsed = parse_native_model_claim(code)
            if (
                parsed
                and (parsed.get("instance_check") or {}).get("name")
                == "dependencies_are_distinct"
            ):
                raise ValueError(
                    f"{row['source_path']}: Atom Dependencies check requires "
                    f"{_DEPENDENCIES_SUBJECT}"
                )


def _dependencies_declaration(rows):
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
        import iter_formal_claims  # fmt: skip
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
        import parse_native_model_claim  # fmt: skip

    selected = None
    for row in rows:
        _, subject = header_value(row["header_json"], "topics.main_subject")
        canonical = None
        if isinstance(subject, str):
            try:
                canonical = render_subject(parse_subject_expression(subject))
            except SubjectNotationError:
                pass
        body = row["_content_bytes"]
        if canonical == _DEPENDENCIES_SUBJECT:
            if selected is not None:
                raise ValueError(
                    "Multiple Current Declarations for "
                    f"{_DEPENDENCIES_SUBJECT}"
                )
            selected = row
        elif b"dependencies_are_distinct" in body:
            _reject_unreviewed_dependencies(
                row, body, iter_formal_claims, parse_native_model_claim
            )
    if selected is None:
        return None
    blocks = tuple(
        iter_formal_claims(selected["_content_bytes"].decode("utf-8"))
    )
    if not blocks:
        return None
    if (
        len(blocks) != 1
        or hashlib.sha256(blocks[0].encode()).hexdigest()
        != DEPENDENCIES_CLAIM_SHA256
    ):
        raise ValueError(
            f"{selected['source_path']}: Atom Dependencies differs from the "
            "reviewed Python Claim"
        )
    verify_packaged_dependencies_check()
    return selected["source_path"]


def compile_candidate_schema(
    root: Path, placement_selection: Path | None = None
) -> bytes:  # noqa: C901
    """Compile Active Requirement/Declaration carriers from this root only."""
    root = Path(root)
    if not root.is_dir():
        raise ValueError(f"{root}: staged model root is not a directory")
    rows, relation_rows = _candidate_declarations(root)
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
        import bindings_from_workbench_rows  # fmt: skip

    dependencies_source = _dependencies_declaration(rows)
    model_class_bindings = bindings_from_workbench_rows(rows)
    for row in rows:
        row["_model_class_bindings"] = model_class_bindings
    workbench = json.loads(
        schema_asset(rows, compile_schema(rows, compile_content_schema(rows)))
    )
    payload = {
        "schema_version": 2,
        "workbench": workbench,
        "role_form": compile_role_form(rows),
        "header_constraints": compile_header_constraints(rows),
        "content_constraints": compile_content_constraints(rows),
    }
    if work_report_target := compile_work_report_target(rows):
        payload["work_report_target"] = work_report_target
    if header_relation_rules := compile_header_relation_rules(
        rows + relation_rows
    ):
        payload["header_relation_rules"] = header_relation_rules
    if header_ordering := compile_header_ordering(rows):
        payload["header_ordering"] = header_ordering
    if compile_atom_population_model(rows):
        payload["atom_population_model"] = True
    if dependencies_source is not None:
        (pin,) = (
            pin
            for pin in workbench["sources"]
            if pin["path"] == dependencies_source
        )
        payload["atom_dependencies_check"] = {
            "claim_sha256": DEPENDENCIES_CLAIM_SHA256,
            "source": pin,
        }
    _add_candidate_placement(root, placement_selection, rows, payload)
    payload["digest"] = hashlib.sha256(_canonical(payload)).hexdigest()
    return _canonical(payload) + b"\n"


def _add_candidate_placement(root, placement_selection, rows, payload):
    if placement_selection is None:
        delivery_rows = bootstrap_rows(inventory(root))
    else:
        selection_path = Path(placement_selection)
        if selection_path.is_symlink() or not selection_path.is_file():
            raise ValueError("placement selection is missing or is a symlink")
        try:
            selection = json.loads(selection_path.read_bytes())
        except (UnicodeError, json.JSONDecodeError) as error:
            raise ValueError(
                f"invalid placement selection: {error}"
            ) from error
        delivery_rows = read_selected(root, selection)
    roles = load_role_form(
        payload["role_form"], {row["id"] for row in rows}
    ).roles
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE \
        .ATOM_LIFECYCLE__shared import status_memberships  # fmt: skip

    status_memberships_by_role = set()
    for row in rows:
        status_memberships_by_role.update(
            (role, value)
            for role, _, value in status_memberships(
                row["_content_bytes"].decode("utf-8")
            )
        )
    required_statuses = None
    if status_memberships_by_role:
        required_statuses = {
            named_value_token(canonical_role_name(role)): {
                value
                for declared_role, value in status_memberships_by_role
                if declared_role is None
                or canonical_role_name(declared_role)
                == canonical_role_name(role)
            }
            for role in roles
        }
    placement = compile_placement(
        delivery_rows, rows, roles, required_statuses
    )
    if placement is not None:
        payload["placement"] = placement
    elif placement_selection is not None and required_statuses is not None:
        raise ValueError(
            "Placement selection has no authoritative placement rules"
        )


def _candidate_declarations(root):
    rows, relation_rows = [], []
    seen = set()
    for path in sorted(root.rglob("CA-R-*.md")):
        relative = path.relative_to(root)
        if any(
            carrier_status_folder(part) in {"archived", "draft"}
            for part in relative.parts
        ):
            continue
        raw = path.read_bytes()
        carrier = parse_carrier(raw, path)
        view = carrier_read_view(carrier.metadata)
        if view.get("status") not in (
            "Active",
            "active",
        ) or not matches_named_value(view.get("role"), "Requirement"):
            continue
        form = view.get("form")
        if not any(
            matches_named_value(form, name)
            for name in ("Declaration", "Relation Declaration")
        ):
            continue
        atom_id, version = view.get("atom_id"), view.get("version")
        if (
            not isinstance(atom_id, str)
            or not atom_id.strip()
            or type(version) is not int
            or version < 1
        ):
            raise ValueError(f"{path}: declaration requires ID and version")
        if atom_id in seen:
            raise ValueError(f"{path}: duplicate declaration ID {atom_id}")
        seen.add(atom_id)
        selected = (
            rows if matches_named_value(form, "Declaration") else relation_rows
        )
        selected.append(
            {
                "source_path": relative.as_posix(),
                "status_group": "Current",
                "id": atom_id,
                "ref": atom_id,
                "version": version,
                "role": "Requirement",
                "form": "Declaration",
                "header_json": carrier.metadata,
                "_content_bytes": carrier.body.encode("utf-8"),
                "_sha256": hashlib.sha256(raw).hexdigest(),
            }
        )
    if not rows:
        raise ValueError(
            f"{root}: no Active Requirement Declarations in staged sources"
        )
    return rows, relation_rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--placement-selection", type=Path)
    args = parser.parse_args()
    try:
        payload = compile_candidate_schema(
            args.model_root, args.placement_selection
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(payload)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Candidate schema build failed: {error}\n")


def select_legacy_project(root, control_root):
    return resolve_project(root, control_root)


if __name__ == "__main__":
    main()
