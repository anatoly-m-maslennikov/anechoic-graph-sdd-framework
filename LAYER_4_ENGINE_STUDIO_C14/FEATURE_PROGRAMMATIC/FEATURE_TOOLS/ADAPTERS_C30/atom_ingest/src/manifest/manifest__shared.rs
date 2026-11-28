#[path = "document.rs"]
mod document;
#[path = "settings.rs"]
mod settings;
#[cfg(test)]
#[path = "manifest__tests/manifest_tests__shared.rs"]
mod tests;

use std::{
    io,
    path::{Path, PathBuf},
};

use rustpython_parser::{Parse, ast};

use crate::{Result, carrier};

use document::formal_manifest;
use settings::{dict_field, literal, root_marker, string};

pub(crate) struct Project {
    name: String,
    pub(crate) prefix: String,
    marker: Option<char>,
    declared_control: Option<String>,
}

impl Project {
    pub(crate) fn control(&self, root: &Path) -> Result<PathBuf> {
        let mut found = None;
        for marker in ['.', '_'] {
            if self.marker.is_some_and(|expected| expected != marker) {
                continue;
            }
            let path = root.join(format!("{marker}anechoic_{}", self.name));
            match path.symlink_metadata() {
                Ok(info) if info.is_dir() && found.is_none() => {
                    found = Some(path);
                }
                Ok(info) if info.is_dir() || self.marker.is_some() => {
                    return Err(
                        "invalid or ambiguous control directory".into()
                    );
                }
                Ok(_) => {}
                Err(error) if error.kind() == io::ErrorKind::NotFound => {}
                Err(error) => return Err(error.into()),
            }
        }
        let found = found.ok_or("Project control directory is missing")?;
        if self.declared_control.as_ref().is_some_and(|name| {
            found.file_name() != Some(std::ffi::OsStr::new(name))
        }) {
            return Err(
                "Project Manifest control_root contradicts the selection"
                    .into(),
            );
        }
        Ok(found)
    }
}

pub(crate) fn parse(raw: &[u8]) -> Result<Project> {
    let (body, atom_id) = carrier::manifest(raw)?;
    let source = formal_manifest(body)?;
    let suite = ast::Suite::parse(&source, "<Project Manifest>")?;
    let mut declaration = None;
    for statement in &suite {
        if matches!(statement, ast::Stmt::ImportFrom(_)) {
            continue;
        }
        if let ast::Stmt::Expr(statement) = statement
            && let ast::Expr::Call(call) = statement.value.as_ref()
            && let ast::Expr::Name(function) = call.func.as_ref()
            && function.id.as_str() == "ComponentManifest"
            && call.args.is_empty()
            && declaration.is_none()
        {
            declaration = Some(call);
        } else {
            return Err(
                "expected one ComponentManifest with keyword fields".into()
            );
        }
    }
    let call = declaration.ok_or("missing ComponentManifest")?;
    let mut fields = std::collections::BTreeMap::new();
    for arg in &call.keywords {
        let key = arg.arg.as_ref().ok_or("manifest keyword unpacking")?;
        if !matches!(
            key.as_str(),
            "name" | "prefix" | "parameters" | "lens_whitelist"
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
            root_marker(parameters)?
        }
        None => None,
    };
    let declared_control = if let Some(parameters) = fields.get("parameters")
        && let Some(paths) = dict_field(parameters, "paths")?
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
    if let Some(lenses) = fields.get("lens_whitelist") {
        match lenses {
            ast::Expr::Constant(value) if value.value == ast::Constant::None => {}
            ast::Expr::List(list) if list.elts.iter().all(|value| {
                string(value).is_some_and(|name| !name.is_empty() && name.trim() == name)
            }) => {}
            _ => return Err("Project Manifest lens_whitelist must be a literal list of Lens names".into()),
        }
    }
    Ok(Project {
        name: caseless::default_case_fold_str(name),
        prefix: prefix.to_owned(),
        marker,
        declared_control,
    })
}
