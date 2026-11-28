use std::{collections::HashSet, iter::Enumerate, str::CharIndices};

use super::scalar::Issue;

const SPACE: [char; 4] = [' ', '\t', '\r', '\n'];

pub(super) struct Anchors<'a> {
    source: &'a str,
    positions: Enumerate<CharIndices<'a>>,
    names: HashSet<&'a str>,
}

impl<'a> Anchors<'a> {
    pub(super) fn new(source: &'a str) -> Self {
        Self {
            source,
            positions: source.char_indices().enumerate(),
            names: HashSet::new(),
        }
    }

    pub(super) fn insert(&mut self, index: usize) -> Result<(), Issue> {
        const INVALID: Issue = "CARRIER_INVALID";
        // Saphyr provides a character offset and a fresh ID for every anchor.
        let byte = self
            .positions
            .find_map(|(position, (byte, _))| {
                (position == index).then_some(byte)
            })
            .ok_or(INVALID)?;
        let mut properties = &self.source[byte..];
        if properties.starts_with('!') {
            let end = properties.find(SPACE).ok_or(INVALID)?;
            properties = properties[end..].trim_start_matches(SPACE);
            while let Some(comment) = properties.strip_prefix('#') {
                let (_, rest) =
                    comment.split_once(['\r', '\n']).ok_or(INVALID)?;
                properties = rest.trim_start_matches(SPACE);
            }
        }
        let raw = properties.strip_prefix('&').ok_or(INVALID)?;
        let end = raw
            .bytes()
            .position(|byte| {
                !(byte.is_ascii_alphanumeric() || matches!(byte, b'-' | b'_'))
            })
            .unwrap_or(raw.len());
        if end == 0
            || raw[end..].chars().next().is_some_and(|ch| {
                !matches!(
                    ch,
                    ' ' | '\t'
                        | '\r'
                        | '\n'
                        | '?'
                        | ':'
                        | ','
                        | ']'
                        | '}'
                        | '%'
                        | '@'
                        | '`'
                )
            })
            || !self.names.insert(&raw[..end])
        {
            return Err(INVALID);
        }
        Ok(())
    }
}
