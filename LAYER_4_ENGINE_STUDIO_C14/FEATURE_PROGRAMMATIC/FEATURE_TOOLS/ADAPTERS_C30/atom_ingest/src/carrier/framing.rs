fn line_end(bytes: &[u8]) -> Option<usize> {
    if bytes.is_empty() {
        return None;
    }
    match bytes[0] {
        b'\n' => Some(1),
        b'\r' if bytes.len() > 1 && bytes[1] == b'\n' => Some(2),
        _ => None,
    }
}

#[expect(clippy::manual_map, reason = "Aeneas translates the explicit match")]
fn delimiter_end(bytes: &[u8], marker: u8) -> Option<usize> {
    if bytes.len() < 3
        || bytes[0] != marker
        || bytes[1] != marker
        || bytes[2] != marker
    {
        return None;
    }
    match line_end(&bytes[3..]) {
        Some(length) => Some(3 + length),
        None => None,
    }
}

#[expect(clippy::question_mark, reason = "Option's Try is opaque to Aeneas")]
pub fn bounds(bytes: &[u8], marker: u8) -> Option<(usize, usize, usize)> {
    let Some(opening) = delimiter_end(bytes, marker) else {
        return None;
    };
    // The opening LF can also separate an empty header from its close.
    let mut close = opening - 1;
    while close < bytes.len() {
        let tail = &bytes[close..];
        if let Some(separator) = line_end(tail)
            && let Some(ending) = delimiter_end(&tail[separator..], marker)
        {
            return Some((opening, close, close + separator + ending));
        }
        close += 1;
    }
    None
}

#[cfg(test)]
mod tests {
    use super::bounds;

    #[test]
    fn finds_raw_lf_crlf_and_empty_boundaries() {
        assert_eq!(bounds(b"---\n---\nX", b'-'), Some((4, 3, 8)));
        assert_eq!(bounds(b"---\r\n---\r\nX", b'-'), Some((5, 4, 10)));
        let mixed = b"---\r\na: b\r\n---\nX\r\nY";
        assert_eq!(bounds(mixed, b'-'), Some((5, 9, 15)));
        assert_eq!(bounds(b"---\na: b\n---", b'-'), None);
        assert_eq!(bounds(b"---\na: b\n--- \n", b'-'), None);
    }
}
