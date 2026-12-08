use std::collections::BTreeMap;

use rustpython_parser::{Parse, ast};

use crate::Result;

use super::{
    Project, parameters,
    settings::{dict_field, literal, read_import, root_marker, string},
};

pub(super) fn parse(
    source: &str,
    atom_id: &str,
    wrapped: bool,
) -> Result<Project> {
    let (constructor, function) = if wrapped {
        ("ProjectManifest", "declare_entity")
    } else {
        ("ComponentManifest", "ComponentManifest")
    };
    let suite = ast::Suite::parse(source, "<Project Manifest>")?;
    let mut declaration = None;
    let mut imports = BTreeMap::new();
    for statement in &suite {
        if let ast::Stmt::ImportFrom(import) = statement {
            read_import(import, &mut imports)?;
            continue;
        }
        if let ast::Stmt::Expr(statement) = statement
            && let ast::Expr::Call(call) = statement.value.as_ref()
            && let ast::Expr::Name(target) = call.func.as_ref()
            && target.id.as_str() == function
            && call.args.is_empty()
            && declaration.is_none()
        {
            declaration = Some(call);
        } else {
            return Err(format!(
                "expected one {function} declaration with keyword fields"
            )
            .into());
        }
    }
    let call = declaration.ok_or("missing Project Manifest declaration")?;
    if imports.get(constructor) != Some(&"anechoic.model") {
        return Err(format!(
            "{constructor} must be imported from anechoic.model"
        )
        .into());
    }
    let call = if wrapped {
        if imports.get("declare_entity") != Some(&"anechoic.formal_claims") {
            return Err(
                "declare_entity must be imported from anechoic.formal_claims"
                    .into(),
            );
        }
        project_instance(call)?
    } else {
        call
    };
    let mut fields = BTreeMap::new();
    for arg in &call.keywords {
        let key = arg.arg.as_ref().ok_or("manifest keyword unpacking")?;
        if !matches!(
            key.as_str(),
            "name" | "prefix" | "parameters" | "viewpoint_whitelist"
        ) {
            return Err(
                format!("unknown Project Manifest field: {key}").into()
            );
        }
        if fields.insert(key.as_str(), &arg.value).is_some() {
            return Err(
                format!("duplicate Project Manifest field: {key}").into()
            );
        }
    }
    let name = fields
        .get("name")
        .and_then(|value| string(value))
        .filter(|name| {
            !name.trim().is_empty() && !name.contains(['/', '\\', '\0'])
        })
        .ok_or("invalid Project Manifest name")?;
    let prefix = fields
        .get("prefix")
        .and_then(|value| string(value))
        .filter(|prefix| {
            !prefix.is_empty()
                && prefix.bytes().all(|byte| byte.is_ascii_alphanumeric())
        })
        .ok_or("invalid Project Manifest prefix")?;
    if !prefix.bytes().all(|byte| byte.is_ascii_uppercase())
        || !atom_id
            .strip_prefix(prefix)
            .and_then(|rest| rest.strip_prefix("-S-"))
            .is_some_and(|number| {
                !number.is_empty()
                    && number.bytes().all(|byte| byte.is_ascii_digit())
            })
    {
        return Err("Project Manifest prefix contradicts its Atom ID".into());
    }
    let marker = match fields.get("parameters") {
        Some(parameters) => {
            if !literal(parameters, 0) {
                return Err(
                    "Project Manifest parameters must be literal settings"
                        .into(),
                );
            }
            parameters::validate(parameters)?;
            root_marker(parameters)?
        }
        None => None,
    };
    let declared_control = if let Some(parameters) = fields.get("parameters")
        && let Some(paths @ ast::Expr::Dict(_)) =
            dict_field(parameters, "paths")?
        && let Some(value) = dict_field(paths, "control_root")?
    {
        Some(
            string(value)
                .ok_or("Project Manifest control_root must be a string")?
                .to_owned(),
        )
    } else {
        None
    };
    if let Some(viewpoints) = fields.get("viewpoint_whitelist") {
        match viewpoints {
            ast::Expr::Constant(value) if value.value == ast::Constant::None => {}
            ast::Expr::List(list) if list.elts.iter().all(|value| {
                string(value).is_some_and(|name| !name.is_empty() && name.trim() == name)
            }) => {}
            _ => return Err("Project Manifest viewpoint_whitelist must be a literal list of Viewpoint names".into()),
        }
    }
    Ok(Project {
        name: caseless::default_case_fold_str(name),
        prefix: prefix.to_owned(),
        marker,
        declared_control,
    })
}

fn project_instance(wrapper: &ast::ExprCall) -> Result<&ast::ExprCall> {
    let mut entity = None;
    let mut instance = None;
    for field in &wrapper.keywords {
        match field.arg.as_ref().map(|name| name.as_str()) {
            Some("entity_name") if entity.is_none() => {
                entity = string(&field.value)
            }
            Some("instance") if instance.is_none() => {
                instance = Some(&field.value)
            }
            _ => return Err("invalid Project Manifest wrapper fields".into()),
        }
    }
    if wrapper.keywords.len() == 2
        && entity == Some("Project Manifest")
        && let Some(ast::Expr::Call(call)) = instance
        && let ast::Expr::Name(name) = call.func.as_ref()
        && name.id.as_str() == "ProjectManifest"
        && call.args.is_empty()
    {
        Ok(call)
    } else {
        Err("expected a literal ProjectManifest instance".into())
    }
}
