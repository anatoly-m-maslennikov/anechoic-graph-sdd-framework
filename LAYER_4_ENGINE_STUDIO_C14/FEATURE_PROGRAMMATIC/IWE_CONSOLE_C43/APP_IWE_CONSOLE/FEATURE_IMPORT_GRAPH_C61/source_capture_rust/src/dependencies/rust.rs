use tree_sitter::Node;

use super::{Import, emit, literal, text};

pub(super) fn extract(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    match node.kind() {
        "mod_item" if node.child_by_field_name("body").is_none() => {
            if let Some(name) = node.child_by_field_name("name") {
                let scope = scope(node, source);
                if let Some(value) = path_attribute(node, source) {
                    if let Some(path) = literal(text(value, source)) {
                        emit(rows, value, path, &format!("rust_path:{scope}"));
                    } else {
                        emit(rows, value, text(value, source), "dynamic");
                    }
                } else {
                    emit(
                        rows,
                        name,
                        text(name, source),
                        &format!("rust_mod:{scope}"),
                    );
                }
            }
        }
        "use_declaration" => {
            if let Some(path) = node.child_by_field_name("argument") {
                let kind = format!("rust_use:{}", scope(node, source));
                uses(path, source, &kind, rows);
            }
        }
        "extern_crate_declaration" => {
            if let Some(name) = node.child_by_field_name("name") {
                emit(rows, name, text(name, source), "rust_external");
            }
        }
        _ => {}
    }
}

fn scope(node: Node<'_>, source: &str) -> String {
    let mut parents = Vec::new();
    let mut current = node.parent();
    while let Some(parent) = current {
        if parent.kind() == "mod_item"
            && let Some(name) = parent.child_by_field_name("name")
        {
            parents.push(text(name, source));
        }
        current = parent.parent();
    }
    parents.reverse();
    parents.join("/")
}

fn path_attribute<'a>(node: Node<'a>, source: &str) -> Option<Node<'a>> {
    let mut previous = node.prev_named_sibling();
    while let Some(item) = previous {
        match item.kind() {
            "attribute_item" => {
                let attr = item.named_child(0)?;
                if text(attr.named_child(0)?, source) == "path" {
                    return attr.child_by_field_name("value");
                }
            }
            "line_comment" | "block_comment" => {}
            _ => break,
        }
        previous = item.prev_named_sibling();
    }
    None
}

fn uses(root: Node<'_>, source: &str, kind: &str, rows: &mut Vec<Import>) {
    let mut pending = vec![(root, String::new())];
    while let Some((node, prefix)) = pending.pop() {
        match node.kind() {
            "scoped_use_list" => {
                let prefix = node
                    .child_by_field_name("path")
                    .map_or(prefix.clone(), |path| {
                        join(&prefix, text(path, source))
                    });
                if let Some(list) = node.child_by_field_name("list") {
                    pending.push((list, prefix));
                }
            }
            "use_list" => {
                let mut cursor = node.walk();
                let children: Vec<_> =
                    node.named_children(&mut cursor).collect();
                for member in children.into_iter().rev() {
                    pending.push((member, prefix.clone()));
                }
            }
            "use_as_clause" => {
                if let Some(path) = node.child_by_field_name("path") {
                    pending.push((path, prefix));
                }
            }
            "line_comment" | "block_comment" => {}
            _ => {
                let written = text(node, source);
                let path = if written == "self" && !prefix.is_empty() {
                    prefix
                } else {
                    join(&prefix, written)
                };
                emit(rows, node, &path, kind);
            }
        }
    }
}

fn join(prefix: &str, written: &str) -> String {
    if prefix.is_empty() {
        written.to_owned()
    } else {
        format!("{prefix}::{written}")
    }
}
