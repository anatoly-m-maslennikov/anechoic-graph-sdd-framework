use std::collections::{BTreeMap, BTreeSet};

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
            number(&value.operand, depth + 1)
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

fn number(expr: &ast::Expr, depth: usize) -> bool {
    if depth == 64 {
        return false;
    }
    match expr {
        ast::Expr::Constant(value) => {
            matches!(
                value.value,
                ast::Constant::Int(_) | ast::Constant::Float(_)
            )
        }
        ast::Expr::UnaryOp(value) if value.op == ast::UnaryOp::USub => {
            number(&value.operand, depth + 1)
        }
        _ => false,
    }
}

pub(super) fn root_marker(parameters: &ast::Expr) -> Result<Option<char>> {
    let Some(root @ ast::Expr::Dict(_)) = project_option(parameters, "root")?
    else {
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

pub(super) fn project_option<'a>(
    parameters: &'a ast::Expr,
    key: &str,
) -> Result<Option<&'a ast::Expr>> {
    let direct = dict_field(parameters, key)?;
    let nested = match dict_field(parameters, "project")? {
        Some(project @ ast::Expr::Dict(_)) => dict_field(project, key)?,
        Some(_) if direct.is_some() => {
            return Err("Project Manifest project must be a mapping".into());
        }
        _ => None,
    };
    if direct.is_some() && nested.is_some() {
        return Err(
            format!("duplicate Project Manifest parameter: {key}").into()
        );
    }
    Ok(direct.or(nested))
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

pub(super) fn read_import<'a>(
    import: &'a ast::StmtImportFrom,
    imports: &mut BTreeMap<&'a str, &'a str>,
) -> Result<()> {
    let module = import
        .module
        .as_ref()
        .ok_or("relative Manifest import")?
        .as_str();
    let allowed: &[&str] = match module {
        "anechoic.model" => &[],
        "anechoic.formal_claims" => {
            &["declare_entity", "declare_relation", "Cardinality"]
        }
        "datetime" => &["date", "datetime", "time", "timedelta"],
        "dataclasses" => &["dataclass", "field"],
        "typing" => &["Annotated", "ClassVar", "Literal", "Optional"],
        "__future__" => &["annotations"],
        _ => return Err("unsupported Project Manifest import".into()),
    };
    if import.level.is_some_and(|level| level.to_u32() != 0) {
        return Err("relative Project Manifest import".into());
    }
    for symbol in &import.names {
        let name = symbol.name.as_str();
        if name == "*"
            || symbol.asname.is_some()
            || (module != "anechoic.model" && !allowed.contains(&name))
            || imports.insert(name, module).is_some()
        {
            return Err("invalid Project Manifest import symbol".into());
        }
    }
    Ok(())
}
