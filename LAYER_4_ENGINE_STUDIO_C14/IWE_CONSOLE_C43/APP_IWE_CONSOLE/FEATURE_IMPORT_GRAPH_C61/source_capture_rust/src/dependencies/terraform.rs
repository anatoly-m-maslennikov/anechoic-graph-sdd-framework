use tree_sitter::Node;

use super::{Import, emit, literal, text};

pub(super) fn extract(node: Node<'_>, source: &str, rows: &mut Vec<Import>) {
    if node.kind() != "attribute" {
        return;
    }
    let Some((name, value)) = node.named_child(0).zip(node.named_child(1))
    else {
        return;
    };
    if text(name, source) != "source" {
        return;
    }
    let Some(block) = node.parent().and_then(|body| body.parent()) else {
        return;
    };
    if block.kind() != "block"
        || block.named_child(0).map(|kind| text(kind, source))
            != Some("module")
    {
        return;
    }
    let written = text(value, source);
    if let Some(path) = literal(written)
        && !path.contains("${")
        && !path.contains("%{")
    {
        emit(rows, value, path, "terraform_module");
    } else {
        emit(rows, value, written, "dynamic");
    }
}
