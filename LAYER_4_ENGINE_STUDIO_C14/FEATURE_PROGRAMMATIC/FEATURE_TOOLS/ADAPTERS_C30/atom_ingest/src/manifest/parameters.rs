use rustpython_parser::ast;

use crate::Result;

use super::settings::{dict_field, project_option, string};

pub(super) fn validate(parameters: &ast::Expr) -> Result<()> {
    if let Some(folders) = project_option(parameters, "folder_layout")? {
        let layout = dict_field(folders, "active_spec_by_tier")?
            .ok_or("missing active_spec_by_tier")?;
        let ast::Expr::Dict(mapping) = layout else {
            return Err("invalid active_spec_by_tier mapping".into());
        };
        let value = |key| -> Result<Option<&str>> {
            Ok(dict_field(layout, key)?.and_then(string))
        };
        if mapping.keys.len() != 3
            || value("0")? != Some(".")
            || value("2+")? != Some("_{viewpoint}/{subviewpoints}")
            || !value("1")?.is_some_and(tier_one)
        {
            return Err("invalid Project Manifest active_spec_by_tier".into());
        }
    }
    validate_runtime_aliases(parameters)
}

fn tier_one(name: &str) -> bool {
    name.len() <= 255
        && name != "01_DRAFT"
        && name.strip_prefix("01_").is_some_and(|suffix| {
            let mut bytes = suffix.bytes();
            bytes.next().is_some_and(|first| first.is_ascii_uppercase())
                && bytes.all(|byte| {
                    byte.is_ascii_uppercase()
                        || byte.is_ascii_digit()
                        || byte == b'_'
                })
        })
        && !name.rsplit_once("_C").is_some_and(|(_, suffix)| {
            !suffix.is_empty()
                && suffix.bytes().all(|byte| byte.is_ascii_digit())
        })
}

fn validate_runtime_aliases(parameters: &ast::Expr) -> Result<()> {
    let runtime = dict_field(parameters, "runtime")?;
    let mcp = dict_field(parameters, "project_mcp")?;
    let inline_limit = if let Some(mcp @ ast::Expr::Dict(_)) = mcp {
        dict_field(mcp, "inline_result_limit_kib")?.is_some()
    } else {
        false
    };
    if let Some(runtime @ ast::Expr::Dict(_)) = runtime {
        let console = if dict_field(runtime, "workbench")?.is_some()
            && dict_field(runtime, "iwe_console")?.is_none()
        {
            "workbench"
        } else {
            "iwe_console"
        };
        if dict_field(runtime, "journal.storage")?.is_some() {
            check_destination(runtime, "journal", "storage")?;
        }
        if dict_field(runtime, "duck_db.storage")?.is_some() {
            check_destination(runtime, console, "storage")?;
        }
        if inline_limit {
            check_destination(runtime, console, "inline_result_limit_kib")?;
        }
    } else if runtime.is_some() && inline_limit {
        return Err("Project Manifest runtime must be a mapping".into());
    }
    Ok(())
}

fn check_destination(
    runtime: &ast::Expr,
    table: &str,
    key: &str,
) -> Result<()> {
    if let Some(table) = dict_field(runtime, table)?
        && dict_field(table, key)?.is_some()
    {
        return Err(format!(
            "duplicate Project Manifest runtime setting: {key}"
        )
        .into());
    }
    Ok(())
}
