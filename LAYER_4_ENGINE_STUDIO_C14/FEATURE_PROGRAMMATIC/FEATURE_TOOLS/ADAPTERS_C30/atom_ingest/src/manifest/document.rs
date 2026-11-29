use std::borrow::Cow;

use pulldown_cmark::{CodeBlockKind, Event, Parser, Tag, TagEnd};

use crate::Result;

pub(super) fn formal_manifest(body: &str) -> Result<(String, bool)> {
    let body = normalize_newlines(body);
    let mut headings = Vec::new();
    let mut in_heading = false;
    let mut in_code = false;
    let mut source = None;
    for (event, range) in Parser::new(&body).into_offset_iter() {
        match event {
            Event::Start(Tag::Heading { level, .. }) => {
                headings.retain(|(parent, _)| *parent < level);
                headings.push((level, Some(String::new())));
                in_heading = true;
            }
            Event::End(TagEnd::Heading(_)) => {
                if let Some((_, Some(heading))) = headings.last_mut() {
                    *heading = caseless::default_case_fold_str(heading.trim());
                }
                in_heading = false;
            }
            Event::Text(text)
                if in_heading && body.get(range) == Some(text.as_ref()) =>
            {
                if let Some((_, Some(heading))) = headings.last_mut() {
                    heading.push_str(&text);
                }
            }
            _ if in_heading => {
                if let Some((_, heading)) = headings.last_mut() {
                    *heading = None;
                }
            }
            Event::Start(Tag::CodeBlock(CodeBlockKind::Fenced(language))) => {
                let language =
                    caseless::default_case_fold_str(language.trim());
                let titles = headings.iter().map(|(_, text)| text.as_deref());
                let direct = matches!(
                    language.as_str(),
                    "python" | "python anechoic-edsl"
                ) && titles.clone().eq([Some("formal manifest")]);
                let wrapped = language == "python"
                    && titles.eq([Some("claim"), Some("formal claim")]);
                if direct || wrapped {
                    if source.is_some() {
                        return Err(
                            "expected one Project Manifest declaration".into(),
                        );
                    }
                    source = Some((String::new(), wrapped));
                    in_code = true;
                }
            }
            Event::End(TagEnd::CodeBlock) => in_code = false,
            Event::Text(text) if in_code => {
                if let Some((source, _)) = source.as_mut() {
                    source.push_str(&text);
                }
            }
            _ => {}
        }
    }
    source.ok_or_else(|| "missing Python Formal Manifest".into())
}

fn normalize_newlines(body: &str) -> Cow<'_, str> {
    if !body.contains('\r') {
        return Cow::Borrowed(body);
    }
    let mut normalized = String::with_capacity(body.len());
    let mut remaining = body;
    while let Some((line, rest)) = remaining.split_once('\r') {
        normalized.push_str(line);
        normalized.push('\n');
        remaining = rest.strip_prefix('\n').unwrap_or(rest);
    }
    normalized.push_str(remaining);
    Cow::Owned(normalized)
}
