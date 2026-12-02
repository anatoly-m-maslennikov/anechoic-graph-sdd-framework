"""Run an admitted, bounded native Atom lifecycle request."""

from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
import json
import re
from pathlib import Path
import sys

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture__shared import (
    capture_indexed_lifecycle,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    read_lifecycle_capture,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
    check_native_manifest,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.structure__shared import (
    parse_structure,
    read_structure,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared import (
    CEILINGS,
    ReadContext,
    protected,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import open_model_binding
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import LIFECYCLE_TOOLS
from .ATOM_LIFECYCLE.NATIVE_LIFECYCLE.NATIVE_LIFECYCLE__shared import execute_native_lifecycle
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    NativeProjectSelection,
    is_native_control_name,
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    _instance_id,
    _project_root,
)
from .PROJECT_SUPPORT.RUNTIME_SUPPORT.RUNTIME_SUPPORT__shared import bind_native_runtime

_FIELDS = {"binding", "name", "arguments", "generation", "receipt"}


def _selection(binding, model, structure):
    if not isinstance(binding, dict) or set(binding) != {
        "root",
        "control_root",
        "manifest_path",
        "manifest_sha256",
        "project_prefix",
    }:
        raise ValueError("Invalid Project binding")
    selection = resolve_native_project(
        binding["root"],
        binding["control_root"],
        validate_manifest=model.validate_manifest,
        require_atom_state=model.requires_atom_state,
        require_atom_header=model.requires_atom_header,
        require_manifest_summary=model.declares_summary("Project Manifest"),
    )
    if (
        str(selection.root) != binding["root"]
        or selection.control_relative.as_posix() != binding["control_root"]
        or selection.manifest_path.relative_to(selection.root).as_posix()
        != binding["manifest_path"]
        or selection.manifest_sha256 != binding["manifest_sha256"]
        or selection.project_prefix != binding["project_prefix"]
    ):
        raise ValueError("Project binding changed")
    return replace(selection, structure_snapshot=structure)


def _indexed_task(request):
    indexed, arguments = request["indexed_task"], request["arguments"]
    values = arguments.get("newAtom")
    if (
        request["name"] != "atom_lifecycle_create_draft"
        or set(arguments) != {"newAtom"}
        or not isinstance(values, dict)
        or values.get("template") not in ("task", "epic")
        or not isinstance(values.get("container"), dict)
        or set(values["container"]) != {"component"}
        or not isinstance(indexed, dict)
        or set(indexed)
        != {"max_number", "manifest_ref", "component_ids", "ticket_labels"}
        or not isinstance(indexed["max_number"], str)
        or not re.fullmatch(r"0|[1-9][0-9]*", indexed["max_number"])
        or not isinstance(indexed["manifest_ref"], str)
        or not indexed["manifest_ref"]
        or any(
            not isinstance(indexed[key], list)
            or any(not isinstance(v, str) for v in indexed[key])
            for key in ("component_ids", "ticket_labels")
        )
    ):
        raise ValueError("Invalid indexed Task request")
    return indexed


def _indexed_selection(binding, indexed):
    if not isinstance(binding, dict) or set(binding) != {
        "root",
        "control_root",
        "manifest_path",
        "manifest_sha256",
        "project_prefix",
    }:
        raise ValueError("Invalid Project binding")
    root = _project_root(binding["root"])
    relative, manifest = (
        Path(binding["control_root"]),
        Path(binding["manifest_path"]),
    )
    if (
        str(root) != binding["root"]
        or relative.as_posix() != binding["control_root"]
        or len(relative.parts) != 1
        or not is_native_control_name(relative.name)
        or protected(relative)
        or manifest.as_posix() != binding["manifest_path"]
        or manifest.is_absolute()
        or ".." in manifest.parts
        or manifest.parent not in (Path("."), relative)
        or protected(manifest)
        or not isinstance(binding["project_prefix"], str)
        or not re.fullmatch(r"[A-Z][A-Z0-9]*", binding["project_prefix"])
        or not isinstance(binding["manifest_sha256"], str)
        or not re.fullmatch(r"[0-9a-f]{64}", binding["manifest_sha256"])
    ):
        raise ValueError("Invalid Project binding")
    name = relative.name.split("anechoic_", 1)[1]
    return NativeProjectSelection(
        root,
        root / relative,
        relative,
        _instance_id(root, relative),
        name,
        binding["project_prefix"],
        root / manifest,
        indexed["manifest_ref"],
        binding["manifest_sha256"],
    )


def _run_indexed(request):
    indexed = _indexed_task(request)
    selection = _indexed_selection(request["binding"], indexed)
    with bind_native_runtime(selection):
        return execute_native_lifecycle(
            selection,
            request["name"],
            request["arguments"],
            None,
            read_structure,
            previous_capture=None,
            ticket_labels=indexed["ticket_labels"],
            validate_project_spec=None,
            indexed_task=indexed,
        )


def _admitted_lifecycle_model(stack, context, structure):
    descriptor = context["model"]
    pin = context.get("model_generation")
    if pin is not None:
        if (
            descriptor is not None
            or not isinstance(pin, list)
            or len(pin) != 3
            or not all(isinstance(value, str) and value for value in pin)
            or not Path(pin[0]).is_absolute()
            or structure is not None and pin[1] != structure.model_sha256
        ):
            raise ValueError("Admitted Model disagrees with the Structure")
        model = stack.enter_context(open_model_binding(*pin))
        return model.validate_project_spec, model.status_domains
    projected = context.get("status_domains")
    domains = (
        {family: set(values) for family, values in projected.items()}
        if projected is not None
        else None
    )
    if descriptor is None:
        return None, domains
    if descriptor.get("model_sha256") != structure.model_sha256:
        raise ValueError("Admitted Model disagrees with the Structure")
    from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.\
        LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.\
        FEATURE_MODEL_VALIDATION__shared import open_serialized_model  # fmt: skip

    model = stack.enter_context(open_serialized_model(descriptor))
    return model.validate_project_spec, model.status_domains


def _admitted_lifecycle_context(stack, context, binding):
    source = context["structure"]
    structure = parse_structure(json.dumps(source).encode("utf-8"))
    if structure.project["sha256"] != binding["manifest_sha256"]:
        raise ValueError(
            "Admitted Structure disagrees with the Project Manifest"
        )
    selection = _indexed_selection(
        binding, {"manifest_ref": structure.project["ref"]}
    )
    selection = replace(
        selection, parameters=source["project"].get("parameters", {})
    )
    validate, domains = _admitted_lifecycle_model(stack, context, structure)
    capture = capture_indexed_lifecycle(
        selection,
        context["carriers"],
        context["max_numbers"],
        lenses=context["lenses"],
        max_archived_version=context.get("max_archived_version", 0),
        domains=domains,
    )
    return selection, structure, validate, capture


def _run_context(request):
    from .ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import result

    context, binding = request["lifecycle_context"], request["binding"]
    with ExitStack() as stack:
        try:
            selection, structure, validate, capture = (
                _admitted_lifecycle_context(stack, context, binding)
            )
        except (
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
            KeyError,
        ) as error:
            return result(
                errors=[{"code": "source_changed", "message": str(error)}]
            )
        return _execute_capture(
            request, selection, context, capture, capture, structure, validate
        )


def _retained_context(stack, request, context, retained):
    binding = request["binding"]
    selection = _indexed_selection(binding, context)
    selection = replace(selection, parameters=context["parameters"])
    reader = ReadContext(roots=[str(selection.root)], limits=dict(CEILINGS))
    check_native_manifest(reader, selection, None)
    text = context["structure"]
    structure = parse_structure(text.encode("utf-8")) if text is not None else None
    if (
        structure is not None
        and context["model_generation"] is not None
        and structure.project["sha256"] != binding["manifest_sha256"]
    ):
        raise ValueError("Admitted Structure disagrees with the Project Manifest")
    validate, domains = _admitted_lifecycle_model(stack, context, structure)
    number = context["spec_number"]
    capture = (
        retained
        if number is None
        else capture_indexed_lifecycle(
            selection, [], {"S": number}, domains=domains
        )
    )
    previous = capture if context["reuse_capture"] or number is not None else None
    return selection, capture, previous, structure, validate


def _run_retained(request, stream):
    from .ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared import result

    if (
        set(request) != {"binding", "name", "arguments", "retained_capture"}
        or request["name"] not in LIFECYCLE_TOOLS
        or not isinstance(request["arguments"], dict)
    ):
        raise ValueError("Invalid retained lifecycle request")
    context = request["retained_capture"]
    with ExitStack() as stack:
        try:
            retained = (
                read_lifecycle_capture(stream)
                if context["spec_number"] is None
                else None
            )
            selection, capture, previous, structure, validate = _retained_context(
                stack, request, context, retained
            )
        except (OSError, RuntimeError, TypeError, ValueError, KeyError) as error:
            return result(
                errors=[{"code": "source_changed", "message": str(error)}]
            )
        return _execute_capture(
            request, selection, context, capture, previous, structure, validate
        )


def _execute_capture(
    request, selection, context, capture, previous, structure, validate
):
    with bind_native_runtime(selection):
        return execute_native_lifecycle(
            selection,
            request["name"],
            request["arguments"],
            capture,
            read_structure,
            previous_capture=previous,
            ticket_labels=context["ticket_labels"],
            validate_project_spec=validate,
            admitted_structure=structure,
        )


def run(request):
    if (
        not isinstance(request, dict)
        or set(request)
        not in (
            _FIELDS,
            {"binding", "name", "arguments", "indexed_task"},
            {"binding", "name", "arguments", "lifecycle_context"},
        )
        or request["name"] not in LIFECYCLE_TOOLS
        or not isinstance(request["arguments"], dict)
    ):
        raise ValueError("Invalid lifecycle request")
    if "indexed_task" in request:
        return _run_indexed(request)
    if "lifecycle_context" in request:
        return _run_context(request)
    return _run_generation(request)


def _run_generation(request):
    from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.\
        LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.\
        FEATURE_MODEL_VALIDATION__shared import open_admitted_model  # fmt: skip

    if not isinstance(request["receipt"], dict):
        raise ValueError("Invalid lifecycle request")
    generation = Path(request["generation"])
    if (
        not generation.is_absolute()
        or generation.is_symlink()
        or generation.resolve(strict=True) != generation
    ):
        raise ValueError("Invalid generation directory")
    receipt = request["receipt"]
    structure = generation / "structure.json"
    if (
        sha256(structure.read_bytes()).hexdigest()
        != receipt["structure_sha256"]
        or receipt["manifest_sha256"] != request["binding"]["manifest_sha256"]
    ):
        raise ValueError("Generation does not match Project binding")
    with open_admitted_model(
        generation, receipt["model_sha256"], receipt["model_descriptor_sha256"]
    ) as model:
        selection = _selection(request["binding"], model, structure)
        capture = capture_native(
            selection,
            include_content_properties=False,
            domains=model.status_domains,
        )
        if capture.errors:
            raise ValueError(
                "Native Project capture failed before lifecycle operation"
            )
        with bind_native_runtime(selection):
            return execute_native_lifecycle(
                selection,
                request["name"],
                request["arguments"],
                capture,
                read_structure,
                previous_capture=capture,
                ticket_labels=model.ticket_labels,
                validate_project_spec=model.validate_project_spec,
            )


def _serve_lines():
    stream = sys.stdin.buffer
    try:
        result = _run_retained(json.loads(stream.readline()), stream)
        response = {"result": result}
    except (OSError, RuntimeError, TypeError, ValueError, KeyError) as error:
        response = {"error": str(error)}
    print(json.dumps(response), flush=True)
    return 0


def main():
    if sys.argv[1:] == ["--json-lines"]:
        return _serve_lines()
    try:
        print(
            json.dumps(
                run(json.load(sys.stdin)),
                ensure_ascii=False,
                separators=(",", ":"),
            )
        )
    except (OSError, RuntimeError, TypeError, ValueError, KeyError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
