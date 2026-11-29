use tree_sitter::Node;

use super::{Import, emit, literal, text};

pub(super) fn extract(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    match node.kind() {
        "import_spec" => {
            if let Some(path) = node.child_by_field_name("path") {
                emit_literal(rows, path, source, "go_import");
            }
        }
        "import_declaration" => java_import(node, source, rows),
        "class_declaration"
        | "interface_declaration"
        | "enum_declaration"
        | "annotation_type_declaration"
        | "record_declaration"
            if node
                .parent()
                .is_some_and(|parent| parent.kind() == "program") =>
        {
            java_declares(node, source, rows);
        }
        "using_directive" => {
            if let Some(name) = last_name(node, source) {
                emit(rows, name, text(name, source), "csharp_using");
            }
        }
        "namespace_declaration" | "file_scoped_namespace_declaration" => {
            if let Some(name) = node.child_by_field_name("name") {
                emit(rows, name, text(name, source), "csharp_provides");
            }
        }
        "declaration" => cpp_module(node, source, rows),
        "preproc_include" => {
            if let Some(path) = node.child_by_field_name("path") {
                let written = text(path, source);
                match path.kind() {
                    "string_literal" => {
                        emit_literal(rows, path, source, "cpp_file");
                    }
                    "system_lib_string" => {
                        emit(rows, path, written, "cpp_system")
                    }
                    _ => emit(rows, path, written, "dynamic"),
                }
            }
        }
        _ => {}
    }
}

fn last_name<'a>(node: Node<'a>, source: &str) -> Option<Node<'a>> {
    let mut cursor = node.walk();
    node.named_children(&mut cursor)
        .filter(|name| {
            !matches!(
                name.kind(),
                "comment" | "line_comment" | "block_comment"
            ) && !text(*name, source).is_empty()
        })
        .last()
}

fn emit_literal(
    rows: &mut Vec<Import>,
    node: Node<'_>,
    source: &str,
    kind: &str,
) {
    let written = text(node, source);
    if let Some(path) = literal(written) {
        emit(rows, node, path, kind);
    } else {
        emit(rows, node, written, "dynamic");
    }
}

fn java_import(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    let mut cursor = node.walk();
    let mut parts = node.named_children(&mut cursor);
    let Some(name) = parts.find(|child| {
        matches!(child.kind(), "identifier" | "scoped_identifier")
    }) else {
        return;
    };
    if parts.any(|child| child.kind() == "asterisk") {
        emit(
            rows,
            name,
            &format!("{}.*", text(name, source)),
            "java_import",
        );
    } else {
        emit(rows, name, text(name, source), "java_import");
    }
}

fn java_declares(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    let Some((root, name)) =
        node.parent().zip(node.child_by_field_name("name"))
    else {
        return;
    };
    let mut cursor = root.walk();
    if let Some(package) = root
        .named_children(&mut cursor)
        .find(|child| child.kind() == "package_declaration")
        .and_then(|child| last_name(child, source))
    {
        emit(
            rows,
            name,
            &format!("{}.{}", text(package, source), text(name, source)),
            "java_provides",
        );
    }
}

fn cpp_module(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    if !node
        .parent()
        .is_some_and(|parent| parent.kind() == "translation_unit")
    {
        return;
    }
    let Some((keyword, name)) = node
        .child_by_field_name("type")
        .zip(node.child_by_field_name("declarator"))
    else {
        return;
    };
    if name.kind() == "identifier" {
        match text(keyword, source) {
            "import" => emit(rows, name, text(name, source), "cpp_import"),
            "module" => emit(rows, name, text(name, source), "cpp_provides"),
            _ => {}
        }
    }
}
