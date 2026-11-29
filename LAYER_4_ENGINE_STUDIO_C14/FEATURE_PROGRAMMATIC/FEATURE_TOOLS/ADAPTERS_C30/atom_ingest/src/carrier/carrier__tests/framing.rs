use super::super::framing::bounds;
use crate::parser_tests::mutate;

#[test]
fn fuzzes_framing_against_line_based_reference() {
    for seed in [
        b"---\na: b\r\n---\r\nBody\n---\n".as_slice(),
        b"---\r\n---\n",
        b"---\na: b\n---",
        b"+++\r\na: b\n+++\n",
    ] {
        for marker in *b"-+" {
            mutate(seed, |input| {
                assert_eq!(bounds(input, marker), reference(input, marker));
            });
        }
    }
}

fn reference(input: &[u8], marker: u8) -> Option<(usize, usize, usize)> {
    let mut lines = input.split_inclusive(|byte| *byte == b'\n');
    let delimiter = |line: &[u8]| {
        matches!(line.strip_prefix(&[marker; 3]), Some(b"\n" | b"\r\n"))
    };
    let first = lines.next()?;
    if !delimiter(first) {
        return None;
    }
    let opening = first.len();
    let mut position = opening;
    let mut close = opening - 1;
    for line in lines {
        if delimiter(line) {
            return Some((opening, close, position + line.len()));
        }
        position += line.len();
        close = position - if line.ends_with(b"\r\n") { 2 } else { 1 };
    }
    None
}
