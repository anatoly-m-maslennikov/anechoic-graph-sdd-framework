fn line_end(bytes: &[u8]) -> Option<usize> {
    match bytes {
        [b'\r', b'\n', ..] => Some(2),
        [b'\n', ..] => Some(1),
        _ => None,
    }
}

fn delimiter_end(bytes: &[u8], marker: u8) -> Option<usize> {
    let [a, b, c, tail @ ..] = bytes else {
        return None;
    };
    if *a != marker || *b != marker || *c != marker {
        return None;
    }
    Some(3 + line_end(tail)?)
}

pub fn bounds(bytes: &[u8], marker: u8) -> Option<(usize, usize, usize)> {
    let opening = delimiter_end(bytes, marker)?;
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
