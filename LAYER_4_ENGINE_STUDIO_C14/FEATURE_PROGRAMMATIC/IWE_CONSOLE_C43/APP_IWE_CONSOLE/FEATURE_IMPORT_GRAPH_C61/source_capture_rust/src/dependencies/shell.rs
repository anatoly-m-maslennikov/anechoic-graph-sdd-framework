use tree_sitter::Node;

use super::{Import, emit, literal, text};

pub(super) fn extract(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    if node.kind() != "command" {
        return;
    }
    let Some(name) = node.child_by_field_name("name") else {
        return;
    };
    if !matches!(text(name, source), "." | "source") {
        return;
    }
    let Some(argument) = node.child_by_field_name("argument") else {
        return;
    };
    let written = text(argument, source);
    let constant = match argument.kind() {
        "word"
            if !written.starts_with('-')
                && !written.contains([
                    '~', '*', '?', '[', ']', '{', '}', '\\', '$', '`',
                ]) =>
        {
            Some(written)
        }
        "raw_string" => literal(written),
        "string" => {
            let mut cursor = argument.walk();
            argument
                .named_children(&mut cursor)
                .all(|child| child.kind() == "string_content")
                .then(|| literal(written))
                .flatten()
        }
        _ => None,
    };
    if let Some(path) = constant {
        emit(rows, argument, path, "shell_file");
    } else {
        emit(rows, argument, written, "dynamic");
    }
}
