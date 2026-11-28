use std::collections::BTreeSet;

use rustpython_parser::ast;

use crate::Result;

pub(super) fn literal(expr: &ast::Expr, depth: usize) -> bool {
    if depth == 64 {
        return false;
    }
    match expr {
        ast::Expr::Constant(value) => matches!(
            value.value,
            ast::Constant::None
                | ast::Constant::Bool(_)
                | ast::Constant::Str(_)
                | ast::Constant::Int(_)
                | ast::Constant::Float(_)
        ),
        ast::Expr::UnaryOp(value) if value.op == ast::UnaryOp::USub => {
            matches!(value.operand.as_ref(), ast::Expr::Constant(number)
                if matches!(number.value, ast::Constant::Int(_) | ast::Constant::Float(_)))
        }
        ast::Expr::List(list) => {
            list.elts.iter().all(|item| literal(item, depth + 1))
        }
        ast::Expr::Tuple(tuple) => {
            tuple.elts.iter().all(|item| literal(item, depth + 1))
        }
        ast::Expr::Dict(dict) => {
            let mut keys = BTreeSet::new();
            dict.keys.iter().zip(&dict.values).all(|(key, value)| {
                key.as_ref()
                    .and_then(string)
                    .is_some_and(|key| keys.insert(key))
                    && literal(value, depth + 1)
            })
        }
        _ => false,
    }
}

pub(super) fn root_marker(parameters: &ast::Expr) -> Result<Option<char>> {
    let direct = dict_field(parameters, "root")?;
    let nested = match dict_field(parameters, "project")? {
        Some(project) => dict_field(project, "root")?,
        None => None,
    };
    if direct.is_some() && nested.is_some() {
        return Err("duplicate Project Manifest root settings".into());
    }
    let Some(root) = direct.or(nested) else {
        return Ok(None);
    };
    match dict_field(root, "prefix")? {
        Some(value) => match string(value) {
            Some("dot") => Ok(Some('.')),
            Some("underscore") => Ok(Some('_')),
            _ => Err("Project Manifest root prefix must be dot or underscore"
                .into()),
        },
        None => Ok(None),
    }
}

pub(super) fn dict_field<'a>(
    expr: &'a ast::Expr,
    field: &str,
) -> Result<Option<&'a ast::Expr>> {
    let ast::Expr::Dict(dict) = expr else {
        return Err("expected a Project Manifest settings mapping".into());
    };
    let mut found = None;
    for (key, value) in dict.keys.iter().zip(&dict.values) {
        let key = key
            .as_ref()
            .and_then(string)
            .ok_or("expected a string Project Manifest setting key")?;
        if key == field && found.replace(value).is_some() {
            return Err(format!(
                "duplicate Project Manifest setting: {field}"
            )
            .into());
        }
    }
    Ok(found)
}

pub(super) fn string(expr: &ast::Expr) -> Option<&str> {
    if let ast::Expr::Constant(constant) = expr
        && let ast::Constant::Str(value) = &constant.value
    {
        Some(value)
    } else {
        None
    }
}
