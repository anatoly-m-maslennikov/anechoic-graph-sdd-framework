use std::collections::HashSet;

use ruff_python_ast::{
    Expr, Identifier, Mod, PythonVersion, Stmt,
    token::TokenKind,
    visitor::{self, Visitor},
};
use ruff_python_parser::{Mode, ParseOptions, parse};
use ruff_text_size::Ranged;

use super::bindings::Bindings;

const IMAGE_MARKER: &str = "# import-graph: previous-image";

pub(super) type Import = (String, Option<String>, u32, usize, usize, bool);

#[derive(Default)]
pub(super) struct Facts {
    pub(super) imports: Vec<Import>,
    pub(super) forwarded: Vec<(String, String, usize, usize)>,
}

struct Locations(Vec<usize>);

impl Locations {
    fn new(source: &str) -> Self {
        Self(
            std::iter::once(0)
                .chain(source.match_indices('\n').map(|(index, _)| index + 1))
                .collect(),
        )
    }

    fn at(&self, start: usize) -> (usize, usize) {
        let line = self.0.partition_point(|&offset| offset <= start);
        (line, start - self.0[line - 1])
    }
}

struct Imports<'a> {
    locations: &'a Locations,
    image_lines: &'a HashSet<usize>,
    rows: Vec<Import>,
    compatible: bool,
}

impl<'a> Visitor<'a> for Imports<'_> {
    fn visit_stmt(&mut self, statement: &'a Stmt) {
        let (module, level, aliases) = match statement {
            Stmt::Import(node) => (None, 0, node.names.as_slice()),
            Stmt::ImportFrom(node) => (
                Some(node.module.as_ref().map_or("", Identifier::as_str)),
                node.level,
                node.names.as_slice(),
            ),
            _ => {
                visitor::walk_stmt(self, statement);
                return;
            }
        };
        let (line, column) = self.locations.at(statement.start().to_usize());
        let previous_image = self.image_lines.contains(&(line - 1));
        for alias in aliases {
            let name = alias.name.as_str();
            let written = module.unwrap_or(name);
            self.compatible &= written.is_ascii() && name.is_ascii();
            self.rows.push((
                written.to_owned(),
                module.map(|_| name.to_owned()),
                level,
                line,
                column,
                previous_image,
            ));
        }
    }

    fn visit_expr(&mut self, _: &'a Expr) {}
}

pub(super) fn extract(source: &str) -> Option<Facts> {
    if source.starts_with('\u{feff}')
        || source.contains('\r')
        || source.lines().take(2).any(|line| line.contains("coding"))
    {
        return None;
    }
    let options = ParseOptions::from(Mode::Module)
        .with_target_version(PythonVersion::PY314);
    let parsed = parse(source, options).ok()?;
    if !parsed.has_no_syntax_errors() {
        return None;
    }
    let Mod::Module(module) = parsed.syntax() else {
        return None;
    };
    let locations = Locations::new(source);
    let mut image_lines = HashSet::new();
    for token in parsed.tokens().iter() {
        let start = token.start().to_usize();
        let end = token.end().to_usize();
        // CPython's decimal digit limit can vary by process.
        if token.kind() == TokenKind::Int && end - start > 640 {
            return None;
        }
        if token.kind() == TokenKind::Comment
            && source.get(start..end) == Some(IMAGE_MARKER)
        {
            image_lines.insert(locations.at(start).0);
        }
    }
    let mut imports = Imports {
        locations: &locations,
        image_lines: &image_lines,
        rows: Vec::new(),
        compatible: true,
    };
    imports.visit_body(&module.body);
    if !imports.compatible {
        return None;
    }
    let mut bindings = Bindings::default();
    bindings.visit_body(&module.body);
    if !bindings.compatible() {
        return None;
    }
    let mut forwarded = Vec::new();
    for statement in &module.body {
        if let Stmt::ImportFrom(node) = statement {
            let (line, column) = locations.at(node.start().to_usize());
            for alias in &node.names {
                let name = alias.name.as_str();
                let bound =
                    alias.asname.as_ref().map_or(name, Identifier::as_str);
                if name != "*" && bindings.unique(bound) {
                    forwarded.push((
                        bound.to_owned(),
                        name.to_owned(),
                        line,
                        column,
                    ));
                }
            }
        }
    }
    Some(Facts {
        imports: imports.rows,
        forwarded,
    })
}
