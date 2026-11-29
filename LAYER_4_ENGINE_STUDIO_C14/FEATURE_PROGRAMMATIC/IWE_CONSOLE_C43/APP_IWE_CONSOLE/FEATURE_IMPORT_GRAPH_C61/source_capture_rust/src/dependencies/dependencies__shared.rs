#[cfg(test)]
mod checks;
mod direct;
mod php;
mod rust;
mod shell;
mod terraform;

use tree_sitter::Node;

use super::facts::{Facts, Import};

#[derive(Default)]
pub(super) struct Parser {
    parser: tree_sitter::Parser,
    current: Option<tree_sitter::Language>,
}

impl Parser {
    pub(super) fn extract(
        &mut self,
        language: &str,
        source: &str,
    ) -> super::Result<Option<(&'static str, Facts)>> {
        let grammar = match language {
            "bash" => tree_sitter_bash::LANGUAGE,
            "rust" => tree_sitter_rust::LANGUAGE,
            "csharp" => tree_sitter_c_sharp::LANGUAGE,
            "java" => tree_sitter_java::LANGUAGE,
            "php" => tree_sitter_php::LANGUAGE_PHP,
            "go" => tree_sitter_go::LANGUAGE,
            "hcl" => tree_sitter_hcl::LANGUAGE,
            "cpp" => tree_sitter_cpp::LANGUAGE,
            _ => return Ok(None),
        }
        .into();
        if self.current.as_ref() != Some(&grammar) {
            self.parser.set_language(&grammar)?;
            self.current = Some(grammar);
        }
        let tree = self
            .parser
            .parse(source, None)
            .ok_or("graph dependency parser returned no tree")?;
        let root = tree.root_node();
        let mut facts = Facts::default();
        if root.has_error() {
            return Ok(Some(("parse_error", facts)));
        }
        let mut cursor = root.walk();
        loop {
            let node = cursor.node();
            match language {
                "bash" => shell::extract(node, source, &mut facts.imports),
                "rust" => rust::extract(node, source, &mut facts.imports),
                "hcl" => terraform::extract(node, source, &mut facts.imports),
                "php" => php::extract(node, source, &mut facts.imports),
                _ => direct::extract(node, source, &mut facts.imports),
            }
            if cursor.goto_first_child() {
                continue;
            }
            while !cursor.goto_next_sibling() {
                if !cursor.goto_parent() {
                    return Ok(Some(("parsed", facts)));
                }
            }
        }
    }
}

fn text<'a>(node: Node<'_>, source: &'a str) -> &'a str {
    source.get(node.byte_range()).unwrap_or_default()
}

fn emit(rows: &mut Vec<Import>, node: Node<'_>, name: &str, kind: &str) {
    let start = node.start_position();
    rows.push((
        name.to_owned(),
        Some(kind.to_owned()),
        0,
        start.row + 1,
        start.column,
        false,
    ));
}

fn literal(value: &str) -> Option<&str> {
    let first = *value.as_bytes().first()?;
    if !matches!(first, b'\'' | b'"' | b'`') || value.len() < 2 {
        return None;
    }
    let delimiter = char::from(first);
    let inner = value.strip_prefix(delimiter)?.strip_suffix(delimiter)?;
    (!inner.is_empty() && !inner.contains('\\')).then_some(inner)
}
