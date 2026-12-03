use crate::{atom_capture::frames, database::Result};
use base64::{Engine, engine::general_purpose::STANDARD};
use serde::Deserialize;
use serde_json::value::RawValue;
use sha2::{Digest, Sha256};
use std::io::{self, BufRead, Read};

pub(super) const ENCODING: &str = "chunked_base64_v1";
const CHUNK_BYTES: usize = 1024 * 1024;
const BASE64_BYTES: usize = CHUNK_BYTES.div_ceil(3) * 4;
// Decimal ordinal, the two fixed field names and the terminating LF fit here.
const LINE_BYTES: u64 = (BASE64_BYTES + 128) as u64;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Chunk<'a> {
    ordinal: u64,
    data: &'a str,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct End<'a> {
    chunk_count: u64,
    byte_count: u64,
    sha256: &'a str,
}

/// Presents only Graph JSON bytes. EOF is available only after the end record
/// validates, and the underlying reader stays at the following Atom frame.
pub(super) struct GraphChunks<'a, B> {
    wire: &'a mut B,
    limit: u64,
    chunks: u64,
    bytes: u64,
    digest: Sha256,
    buffer: Vec<u8>,
    offset: usize,
    previous_full: bool,
    tail: [u8; 2],
    finished: bool,
}

impl<'a, B: BufRead> GraphChunks<'a, B> {
    pub(super) fn new(wire: &'a mut B, limit: u64) -> Self {
        Self {
            wire,
            limit,
            chunks: 0,
            bytes: 0,
            digest: Sha256::new(),
            buffer: Vec::new(),
            offset: 0,
            previous_full: true,
            tail: [0; 2],
            finished: false,
        }
    }

    fn decode_next(&mut self) -> Result<()> {
        let line =
            frames::next(self.wire, LINE_BYTES).ok_or("Missing Graph fragment terminator")??;
        let (kind, record): (&str, &RawValue) = serde_json::from_slice(&line)?;
        match kind {
            "graph_chunk" => self.decode(serde_json::from_str(record.get())?),
            "graph_end" => self.finish(serde_json::from_str(record.get())?),
            _ => Err("Unexpected Graph fragment record".into()),
        }
    }

    fn decode(&mut self, chunk: Chunk<'_>) -> Result<()> {
        let data = chunk.data.as_bytes();
        if !self.previous_full
            || chunk.ordinal != self.chunks
            || data.is_empty()
            || data.len() > BASE64_BYTES
            || !data.len().is_multiple_of(4)
        {
            return Err("Invalid Graph fragment order or length".into());
        }
        let padding = usize::from(data.ends_with(b"=")) + usize::from(data.ends_with(b"=="));
        let length = data.len() / 4 * 3 - padding;
        if !(1..=CHUNK_BYTES).contains(&length)
            || length as u64 > self.limit.saturating_sub(self.bytes)
        {
            return Err("Decoded Graph exceeds its byte limit or fragment size".into());
        }
        self.buffer.clear();
        STANDARD.decode_vec(data, &mut self.buffer)?;
        if self.buffer.len() != length || (self.chunks == 0 && self.buffer[0] != b'{') {
            return Err("Invalid Graph fragment data".into());
        }
        self.offset = 0;
        self.previous_full = length == CHUNK_BYTES;
        self.chunks += 1;
        self.bytes += length as u64;
        self.digest.update(&self.buffer);
        if length == 1 {
            self.tail = [self.tail[1], self.buffer[0]];
        } else {
            self.tail.copy_from_slice(&self.buffer[length - 2..]);
        }
        Ok(())
    }

    fn finish(&mut self, end: End<'_>) -> Result<()> {
        if self.chunks == 0
            || end.chunk_count != self.chunks
            || end.byte_count != self.bytes
            || self.tail != *b"}\n"
            || end.sha256 != format!("{:x}", self.digest.clone().finalize())
        {
            return Err("Graph fragment terminator differs from the decoded payload".into());
        }
        self.finished = true;
        Ok(())
    }
}

impl<B: BufRead> Read for GraphChunks<'_, B> {
    fn read(&mut self, output: &mut [u8]) -> io::Result<usize> {
        if output.is_empty() || self.finished {
            return Ok(0);
        }
        if self.offset == self.buffer.len() {
            self.decode_next().map_err(io::Error::other)?;
            if self.finished {
                return Ok(0);
            }
        }
        let count = output.len().min(self.buffer.len() - self.offset);
        output[..count].copy_from_slice(&self.buffer[self.offset..self.offset + count]);
        self.offset += count;
        Ok(count)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn frames(decoded: &[u8], digest: String) -> String {
        let chunks = decoded.chunks(CHUNK_BYTES);
        let end = json!(["graph_end", {
            "chunk_count": chunks.len(), "byte_count": decoded.len(), "sha256": digest
        }]);
        let mut result = String::new();
        for (ordinal, bytes) in chunks.enumerate() {
            let chunk = json!(["graph_chunk", {"ordinal":ordinal,"data":STANDARD.encode(bytes)}]);
            result.push_str(&format!("{chunk}\n"));
        }
        result.push_str(&format!("{end}\n"));
        result
    }

    #[test]
    fn verifies_split_json_eof_without_consuming_atom_header() {
        let decoded = format!("{{\"key\":\"{}\"}}\n", "x".repeat(CHUNK_BYTES));
        let wire = frames(
            decoded.as_bytes(),
            format!("{:x}", Sha256::digest(&decoded)),
        ) + "[\"status_domains\",{}]\n";
        let mut source = io::BufReader::with_capacity(7, wire.as_bytes());
        let value: serde_json::Value = serde_json::from_reader(io::BufReader::new(
            GraphChunks::new(&mut source, decoded.len() as u64),
        ))
        .unwrap();
        assert_eq!(value["key"].as_str().unwrap().len(), CHUNK_BYTES);
        let mut next = String::new();
        source.read_line(&mut next).unwrap();
        assert_eq!(next, "[\"status_domains\",{}]\n");
    }

    #[test]
    fn accepts_exact_chunk_and_rejects_an_extra_chunk_after_a_short_tail() {
        let payload = format!(
            "{{\"key\":\"{}\"}}\n",
            "x".repeat(CHUNK_BYTES - b"{\"key\":\"\"}\n".len())
        );
        assert_eq!(payload.len(), CHUNK_BYTES);
        let wire = frames(
            payload.as_bytes(),
            format!("{:x}", Sha256::digest(payload.as_bytes())),
        );
        assert_eq!(wire.lines().count(), 2);
        let mut source = wire.as_bytes();
        assert!(
            serde_json::from_reader::<_, serde_json::Value>(io::BufReader::new(GraphChunks::new(
                &mut source,
                CHUNK_BYTES as u64
            ),))
            .is_ok()
        );

        let mut source = b"[\"graph_chunk\",{\"ordinal\":0,\"data\":\"e30K\"}]\n[\"graph_chunk\",{\"ordinal\":1,\"data\":\"e30K\"}]\n".as_slice();
        let result =
            serde_json::from_reader::<_, serde_json::Value>(GraphChunks::new(&mut source, 6));
        assert!(
            result
                .unwrap_err()
                .to_string()
                .contains("Invalid Graph fragment order or length")
        );
    }

    #[test]
    fn rejects_invalid_graph_records_before_returning_eof() {
        let decoded = b"{}\n";
        let digest = format!("{:x}", Sha256::digest(decoded));
        let valid = frames(decoded, digest.clone());
        for (wire, limit) in [
            (valid.replace("\"ordinal\":0", "\"ordinal\":1"), 3),
            (valid.replace("\"byte_count\":3", "\"byte_count\":4"), 3),
            (valid.replace("\"chunk_count\":1", "\"chunk_count\":2"), 3),
            (valid.replace("e30K", "e30_"), 3),
            (
                frames(b"{ }\n", format!("{:x}", Sha256::digest(b"{ }\n")))
                    .replace("eyB9Cg==", "eyB9Ch=="),
                4,
            ),
            (valid.replacen("graph_end", "other", 1), 3),
            (valid.lines().next().unwrap().to_owned() + "\n", 3),
            (frames(decoded, "0".repeat(64)), 3),
            (valid, 2),
            (frames(b"{}{}", format!("{:x}", Sha256::digest(b"{}{}"))), 4),
            (
                frames(b"{}{}\n", format!("{:x}", Sha256::digest(b"{}{}\n"))),
                5,
            ),
        ] {
            let mut input = wire.as_bytes();
            let result = serde_json::from_reader::<_, serde_json::Value>(io::BufReader::new(
                GraphChunks::new(&mut input, limit),
            ));
            assert!(result.is_err(), "{wire}");
        }
    }
}
