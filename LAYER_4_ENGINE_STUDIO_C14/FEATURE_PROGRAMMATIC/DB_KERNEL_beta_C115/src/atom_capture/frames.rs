use crate::database::Result;
use std::io::{BufRead, Read};

const MAX_FRAME: u64 = 32 * 1024 * 1024;

pub(crate) fn read(mut stream: impl BufRead) -> impl Iterator<Item = Result<Vec<u8>>> {
    std::iter::from_fn(move || next(&mut stream, MAX_FRAME))
}

/// The limit includes the NDJSON terminator.
pub(crate) fn next(stream: &mut impl BufRead, limit: u64) -> Option<Result<Vec<u8>>> {
    let mut frame = Vec::new();
    match stream.take(limit + 1).read_until(b'\n', &mut frame) {
        Ok(0) => None,
        Ok(_) if frame.len() as u64 > limit => {
            Some(Err("Publication frame exceeds the size limit".into()))
        }
        Ok(_) if frame.pop() != Some(b'\n') => {
            Some(Err("Publication frame has no newline terminator".into()))
        }
        Ok(_) => Some(Ok(frame)),
        Err(error) => Some(Err(error.into())),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::BufReader;

    #[test]
    fn frames_cross_reader_boundaries_and_require_a_terminator() {
        let mut frames = read(BufReader::with_capacity(
            3,
            &b"[12345]\nnull\ntruncated"[..],
        ));
        assert_eq!(frames.next().unwrap().unwrap(), b"[12345]");
        assert_eq!(frames.next().unwrap().unwrap(), b"null");
        assert!(frames.next().unwrap().is_err());
        assert!(frames.next().is_none());
    }
}
