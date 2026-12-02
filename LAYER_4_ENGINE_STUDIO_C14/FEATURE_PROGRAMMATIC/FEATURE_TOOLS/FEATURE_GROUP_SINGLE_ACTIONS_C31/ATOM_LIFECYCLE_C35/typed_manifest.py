"""Validate typed Model declaration carriers."""

import ast

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    native_header_view,
)

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.content__shared import (
    parse_content,
)

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.notation.notation__shared import (
    parse_subject_expression,
    render_subject,
)

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.components.components__shared import (
    parse_typed_manifest_node,
)

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.concern.continuant_concern__pub import (
    CONTINUANT_LENS,
    continuant_model_subject,
    implicit_continuant_node,
    validate_continuant_variant,
)

from markdown_it import MarkdownIt

from . import common


def _validate_c9_typed_manifest(header, body):
    try:
        _validate_c9_content(header, body)
    except (ValueError, TypeError, KeyError, SyntaxError, IndexError) as error:
        raise common.InputError(
            "target", "Invalid typed Model scope, Concern, or Formal Manifest."
        ) from error


def _validate_c9_content(header, body):
    sections = parse_content(body)
    scopes = [s for s in sections if s["property_path"] == ["claim_scope"]]
    manifests = [
        s for s in sections if s["property_path"] == ["formal_manifest"]
    ]
    template = native_header_view(header)["context"]["template"]
    continuant = (
        native_header_view(header)["context"].get("lens") == CONTINUANT_LENS
    )
    if continuant:
        continuant_model_subject(header.get("concern"))
    if continuant and template == "manifest_node" and not manifests:
        if scopes:
            raise ValueError(
                "Continuant Declaration cannot contain Claim scope"
            )
        implicit_continuant_node(header.get("concern"))
        return
    if (
        len(scopes) > 1
        or (continuant and scopes)
        or (not continuant and not scopes and template != "manifest_property")
        or len(manifests) != 1
        or manifests[0]["heading_level"] != 2
    ):
        raise ValueError("Missing typed scope or manifest")
    if scopes:
        _validate_model_scope(scopes[0])
    if any(
        len(s["property_path"]) > 1
        for s in sections
        if s["property_path"][:1] == ["formal_manifest"]
    ):
        raise ValueError("Nested Formal Manifest")
    source = _typed_manifest_source(manifests[0])
    if continuant:
        validate_continuant_variant(header.get("concern"), template, source)
    _validate_typed_declaration(
        source,
        template,
        unscoped=not scopes and not continuant,
    )


def _validate_model_scope(item):
    scope = (item["direct_markdown"] or "").strip()
    expression = parse_subject_expression(
        scope, subject_profile="approved"
    ).expression
    if (
        not scope.startswith("MODEL//ANECHOIC <+ ")
        or render_subject(expression) != scope
    ):
        raise ValueError("Invalid Model scope")


def _typed_manifest_source(manifest):
    markdown = manifest["direct_markdown"] or ""
    tokens = MarkdownIt("commonmark").parse(markdown)
    if (
        len(tokens) != 1
        or tokens[0].type != "fence"
        or tokens[0].info.strip() != "python anechoic-edsl"
        or tokens[0].map is None
        or markdown.splitlines()[tokens[0].map[1] - 1].strip()
        != tokens[0].markup
    ):
        raise ValueError("Invalid typed Python fence")
    return tokens[0].content


def _validate_typed_declaration(source, template, *, unscoped):
    tree = ast.parse(source)
    is_node = template == "manifest_node"
    if _keyword_declaration(tree, template):
        return
    if is_node and len(tree.body) == 1 and isinstance(tree.body[0], ast.Expr):
        parse_typed_manifest_node(source)
        return
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    bases = {
        "manifest_property": {"Property"},
        "manifest_relation": {"Relation"},
    }
    if (
        len(classes) != 1
        or classes[0].decorator_list
        or classes[0].keywords
        or any(not isinstance(base, ast.Name) for base in classes[0].bases)
    ):
        raise ValueError("Invalid typed class")
    class_bases = {base.id for base in classes[0].bases}
    allowed = (ast.ImportFrom, ast.ClassDef)
    if is_node and class_bases == {"NodeConstraints"}:
        allowed += (ast.FunctionDef,)
    if (
        any(not isinstance(node, allowed) for node in tree.body)
        or (is_node and "Relation" in class_bases)
        or (
            not is_node
            and (class_bases != bases[template] or len(classes[0].bases) != 1)
        )
    ):
        raise ValueError("Template and typed class differ")
    if unscoped:
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.claims.\
            field_assignments__pub import field_assignments  # fmt: skip

        fields, _ = field_assignments(classes[0], "Property")
        if "bearer" not in fields or "axis" in fields:
            raise ValueError(
                "An unscoped Property requires a bearer and "
                "cannot declare an axis"
            )


def _keyword_declaration(tree, template):
    if not tree.body or not isinstance(tree.body[-1], ast.Expr):
        return False
    call = tree.body[-1].value
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
        return False
    forms = {
        "manifest_node": {"property", "axis", "set_axis_branch"},
        "manifest_property": {"property", "axis"},
        "manifest_relation": {"relation"},
    }
    if call.func.id not in forms.get(template, ()):
        return False
    keys = {keyword.arg for keyword in call.keywords}
    if (
        call.args
        or None in keys
        or len(keys) != len(call.keywords)
        or any(not isinstance(node, ast.ImportFrom) for node in tree.body[:-1])
    ):
        raise ValueError(
            "Model declarations require distinct keyword arguments"
        )
    return True
