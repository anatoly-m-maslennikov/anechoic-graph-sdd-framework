use pulldown_cmark::{CodeBlockKind, Event, Parser, Tag, TagEnd};

use crate::Result;

pub(super) fn formal_manifest(body: &str) -> Result<String> {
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
