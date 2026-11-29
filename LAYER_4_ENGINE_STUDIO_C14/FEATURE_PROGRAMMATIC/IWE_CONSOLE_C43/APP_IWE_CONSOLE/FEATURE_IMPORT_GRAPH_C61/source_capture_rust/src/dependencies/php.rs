use tree_sitter::Node;

use super::{Import, emit, literal, text};

pub(super) fn extract(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    match node.kind() {
        "namespace_use_clause" => import(node, source, rows),
        "class_declaration"
        | "interface_declaration"
        | "trait_declaration"
        | "enum_declaration"
        | "function_definition" => {
            if let Some(name) = node.child_by_field_name("name") {
                let written = text(name, source);
                let qualified = namespace(node, source).map_or_else(
                    || written.to_owned(),
                    |scope| format!("{scope}\\{written}"),
                );
                emit(rows, name, &qualified, "php_provides");
            }
        }
        "include_expression"
        | "include_once_expression"
        | "require_expression"
        | "require_once_expression" => {
            if let Some(path) = node.named_child(0) {
                let written = text(path, source);
                if let Some(constant) = php_literal(path, source) {
                    emit(rows, path, constant, "php_file");
                } else {
                    emit(rows, path, written, "dynamic");
                }
            }
        }
        _ => {}
    }
}

fn php_literal<'a>(node: Node<'_>, source: &'a str) -> Option<&'a str> {
    let written = text(node, source);
    match node.kind() {
        "string" => literal(written),
        "encapsed_string" if !written.contains('$') => literal(written),
        _ => None,
    }
}

fn namespace<'a>(node: Node<'_>, source: &'a str) -> Option<&'a str> {
    let parent = node.parent()?;
    match parent.kind() {
        "program" => {
            let mut previous = node.prev_named_sibling();
            while let Some(item) = previous {
                if item.kind() == "namespace_definition" {
                    return item
                        .child_by_field_name("name")
                        .map(|name| text(name, source));
                }
                previous = item.prev_named_sibling();
            }
            None
        }
        "compound_statement" => parent
            .parent()
            .filter(|item| item.kind() == "namespace_definition")
            .and_then(|item| item.child_by_field_name("name"))
            .map(|name| text(name, source)),
        _ => None,
    }
}

fn import(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    let Some(name) = node.named_child(0) else {
        return;
    };
    if let Some(group) = node.parent()
        && group.kind() == "namespace_use_group"
        && let Some(prefix) = group
            .parent()
            .and_then(|declaration| declaration.named_child(0))
    {
        emit(
            rows,
            name,
            &format!("{}\\{}", text(prefix, source), text(name, source)),
            "php_use",
        );
    } else {
        emit(rows, name, text(name, source), "php_use");
    }
}
