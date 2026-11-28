use std::borrow::Cow;

use super::scalar::Issue;

pub(super) fn prepare(header: &str) -> Result<Cow<'_, str>, Issue> {
    let mut normalize = false;
    for ch in header.chars() {
        match ch {
            '\0'..='\u{8}'
            | '\u{b}'
            | '\u{c}'
            | '\u{e}'..='\u{1f}'
            | '\u{7f}'..='\u{84}'
            | '\u{86}'..='\u{9f}'
            | '\u{fffe}'
            | '\u{ffff}' => return Err("CARRIER_INVALID"),
            '\u{85}' => normalize = true,
            // shortcut: reject Unicode separators until the parser
            // preserves them when folding YAML 1.1 scalars.
            '\u{2028}' | '\u{2029}' => return Err("YAML_UNSUPPORTED"),
            _ => {}
        }
    }
    let header = if normalize {
        Cow::Owned(header.replace('\u{85}', "\n"))
    } else {
        Cow::Borrowed(header)
    };
    let first = header
        .trim_start_matches('\u{feff}')
        .split(['\r', '\n'])
        .find(|line| {
            let content = line.trim_start_matches([' ', '\t']);
            !content.is_empty() && !content.starts_with('#')
        });
    if first
        .and_then(|line| line.strip_prefix("..."))
        .is_some_and(|tail| tail.is_empty() || tail.starts_with([' ', '\t']))
    {
        return Err("CARRIER_INVALID");
    }
    Ok(header)
}
