use std::collections::HashMap;

use ruff_python_ast::{
    ExceptHandler, Expr, ExprContext, Identifier, Pattern, Stmt,
    visitor::{self, Visitor},
};

#[derive(Default)]
pub(super) struct Bindings<'a> {
    names: HashMap<&'a str, usize>,
    wildcard: bool,
    non_ascii: bool,
}

impl<'a> Bindings<'a> {
    fn bind(&mut self, name: &'a str) {
        self.non_ascii |= !name.is_ascii();
        *self.names.entry(name).or_default() += 1;
    }

    fn bind_name(&mut self, name: Option<&'a Identifier>) {
        if let Some(name) = name {
            self.bind(name.as_str());
        }
    }

    pub(super) fn compatible(&self) -> bool {
        !self.non_ascii
    }

    pub(super) fn unique(&self, name: &str) -> bool {
        !self.wildcard && self.names.get(name) == Some(&1)
    }
}

struct Globals<'a, 'b>(&'b mut Bindings<'a>);

impl<'a> Visitor<'a> for Globals<'a, '_> {
    fn visit_stmt(&mut self, statement: &'a Stmt) {
        if let Stmt::Global(node) = statement {
            for name in &node.names {
                self.0.bind(name.as_str());
            }
        } else {
            visitor::walk_stmt(self, statement);
        }
    }

    fn visit_expr(&mut self, _: &'a Expr) {}
}

impl<'a> Visitor<'a> for Bindings<'a> {
    fn visit_stmt(&mut self, statement: &'a Stmt) {
        match statement {
            Stmt::Import(node) => {
                for alias in &node.names {
                    let module = alias.name.as_str();
                    let base = module
                        .split_once('.')
                        .map_or(module, |(head, _)| head);
                    self.bind(
                        alias.asname.as_ref().map_or(base, Identifier::as_str),
                    );
                }
            }
            Stmt::ImportFrom(node) => {
                for alias in &node.names {
                    let name = alias.name.as_str();
                    if name == "*" {
                        self.wildcard = true;
                    } else {
                        self.bind(
                            alias
                                .asname
                                .as_ref()
                                .map_or(name, Identifier::as_str),
                        );
                    }
                }
            }
            Stmt::FunctionDef(node) => {
                self.bind(node.name.as_str());
                Globals(self).visit_body(&node.body);
                for decorator in &node.decorator_list {
                    self.visit_expr(&decorator.expression);
                }
                for parameter in node.parameters.iter_non_variadic_params() {
                    if let Some(default) = parameter.default.as_deref() {
                        self.visit_expr(default);
                    }
                }
            }
            Stmt::ClassDef(node) => {
                self.bind(node.name.as_str());
                for decorator in &node.decorator_list {
                    self.visit_expr(&decorator.expression);
                }
                if let Some(arguments) = node.arguments.as_ref() {
                    self.visit_arguments(arguments);
                }
            }
            _ => visitor::walk_stmt(self, statement),
        }
    }

    fn visit_expr(&mut self, expression: &'a Expr) {
        if let Expr::Name(node) = expression {
            if matches!(node.ctx, ExprContext::Store | ExprContext::Del) {
                self.bind(node.id.as_str());
            }
        } else {
            visitor::walk_expr(self, expression);
        }
    }

    fn visit_except_handler(&mut self, handler: &'a ExceptHandler) {
        let ExceptHandler::ExceptHandler(node) = handler;
        self.bind_name(node.name.as_ref());
        visitor::walk_except_handler(self, handler);
    }

    fn visit_pattern(&mut self, pattern: &'a Pattern) {
        match pattern {
            Pattern::MatchAs(node) => self.bind_name(node.name.as_ref()),
            Pattern::MatchStar(node) => self.bind_name(node.name.as_ref()),
            Pattern::MatchMapping(node) => self.bind_name(node.rest.as_ref()),
            _ => {}
        }
        visitor::walk_pattern(self, pattern);
    }
}
