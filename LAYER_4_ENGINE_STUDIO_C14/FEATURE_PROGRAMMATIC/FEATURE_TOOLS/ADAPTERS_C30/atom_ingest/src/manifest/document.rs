use pulldown_cmark::{CodeBlockKind, Event, Parser, Tag, TagEnd};

use crate::Result;

pub(super) fn formal_manifest(body: &str) -> Result<String> {
    let mut headings = Vec::new();
    let mut in_heading = false;
    let mut in_code = false;
    let mut source = None;
    let mut formal_claim = false;
    for (event, range) in Parser::new(body).into_offset_iter() {
        match event {
            Event::Start(Tag::Heading { level, .. }) => {
                headings.retain(|(parent, _)| *parent < level);
                headings.push((level, Some(String::new())));
                in_heading = true;
            }
            Event::End(TagEnd::Heading(_)) => in_heading = false,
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
                let language = language.trim().to_ascii_lowercase();
                let titles = headings.iter().map(|(_, text)| {
                    text.as_deref()
                        .map(|text| text.trim().to_ascii_lowercase())
                });
                if matches!(
                    language.as_str(),
                    "python" | "python anechoic-edsl"
                ) && titles.clone().eq([Some("formal manifest".to_owned())])
                {
                    if source.is_some() {
                        return Err(
                            "expected one Python Formal Manifest".into()
                        );
                    }
                    source = Some(String::new());
                    in_code = true;
                } else if language == "python"
                    && titles.eq([
                        Some("claim".to_owned()),
                        Some("formal claim".to_owned()),
                    ])
                {
                    formal_claim = true;
                }
            }
            Event::End(TagEnd::CodeBlock) => in_code = false,
            Event::Text(text) if in_code => {
                if let Some(source) = source.as_mut() {
                    source.push_str(&text);
                }
            }
            _ => {}
        }
    }
    if source.is_some() && formal_claim {
        return Err("ambiguous Project Manifest declarations".into());
    }
    source.ok_or_else(|| "missing Python Formal Manifest".into())
}
