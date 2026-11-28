use std::{
    collections::BTreeSet,
    io,
    path::{Path, PathBuf},
};

use pulldown_cmark::{CodeBlockKind, Event, Parser, Tag, TagEnd};
use rustpython_parser::{Parse, ast};

use crate::{Result, carrier};

pub struct Project {
    name: String,
    pub prefix: String,
    marker: Option<char>,
    declared_control: Option<String>,
}

impl Project {
    pub fn control(&self, root: &Path) -> Result<PathBuf> {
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

pub fn parse(raw: &[u8]) -> Result<Project> {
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

fn literal(expr: &ast::Expr, depth: usize) -> bool {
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

fn formal_manifest(body: &str) -> Result<String> {
    let mut headings = Vec::new();
    let mut in_heading = false;
    let mut in_code = false;
    let mut source = None;
    for event in Parser::new(body) {
        match event {
            Event::Start(Tag::Heading { level, .. }) => {
                headings.retain(|(parent, _)| *parent < level);
                headings.push((level, String::new()));
                in_heading = true;
            }
            Event::End(TagEnd::Heading(_)) => in_heading = false,
            Event::Start(Tag::CodeBlock(CodeBlockKind::Fenced(language)))
                if matches!(headings.as_slice(), [(_, heading)]
                    if heading.trim().eq_ignore_ascii_case("Formal Manifest"))
                    && matches!(
                        language.trim().to_ascii_lowercase().as_str(),
                        "python" | "python anechoic-edsl"
                    ) =>
            {
                if source.is_some() {
                    return Err("expected one Python Formal Manifest".into());
                }
                source = Some(String::new());
                in_code = true;
            }
            Event::End(TagEnd::CodeBlock) => in_code = false,
            Event::Text(text) | Event::Code(text) if in_heading => {
                if let Some((_, heading)) = headings.last_mut() {
                    heading.push_str(&text);
                }
            }
            Event::Text(text) if in_code => {
                if let Some(source) = source.as_mut() {
                    source.push_str(&text);
                }
            }
            _ => {}
        }
    }
    source.ok_or_else(|| "missing Python Formal Manifest".into())
}

fn root_marker(parameters: &ast::Expr) -> Result<Option<char>> {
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

fn dict_field<'a>(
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

fn string(expr: &ast::Expr) -> Option<&str> {
    if let ast::Expr::Constant(constant) = expr
        && let ast::Constant::Str(value) = &constant.value
    {
        Some(value)
    } else {
        None
    }
}

#[cfg(test)]
mod tests {
    use super::parse;

    #[test]
    fn reads_literal_manifest_settings() -> crate::Result<()> {
        let markdown = concat!(
            "---\natom_id: AN-S-1\ntier: -1\ncontainer: {component: C0}\n",
            "context: {template: project_manifest}\nstate: {status: active, version: 1}\n---\n\n",
            "## Example\n\n```python\n",
            "ComponentManifest(name='Wrong', prefix='AQ')\n```\n\n",
            "## Formal Manifest\n\n```python\n",
            "ComponentManifest(prefix='AN', name='Anechoic', ",
            "parameters={'project': {'root': {'prefix': 'dot'}}})\n```\n"
        );
        let project = parse(markdown.as_bytes())?;
        assert_eq!(project.prefix, "AN");
        assert_eq!(project.name, "anechoic");
        assert_eq!(project.marker, Some('.'));
        let dynamic = markdown.replace("prefix='AN'", "prefix=get_prefix()");
        assert!(parse(dynamic.as_bytes()).is_err());
        let dynamic = markdown
            .replace("'dot'}}}", "'dot'}}, 'ignored': read_settings()}");
        assert!(parse(dynamic.as_bytes()).is_err());
        assert!(
            parse(
                markdown
                    .replace("status: active", "status: draft")
                    .as_bytes()
            )
            .is_err()
        );
        let unicode = markdown.replace("name='Anechoic'", "name='Straße'");
        assert_eq!(parse(unicode.as_bytes())?.name, "strasse");
        let wrong = markdown.replace("prefix='AN'", "prefix='AQ'");
        assert!(parse(wrong.as_bytes()).is_err());
        let extra = markdown.replace(
            "ComponentManifest(prefix",
            "pass\nComponentManifest(prefix",
        );
        assert!(parse(extra.as_bytes()).is_err());
        Ok(())
    }
}
