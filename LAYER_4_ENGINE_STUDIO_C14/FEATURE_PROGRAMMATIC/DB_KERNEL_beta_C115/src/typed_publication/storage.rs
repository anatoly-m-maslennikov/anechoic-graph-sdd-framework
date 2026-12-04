use crate::database::Result;
use sha2::{Digest, Sha256};
use std::{
    fs::File,
    io::{BufReader, Seek, Write},
    os::unix::fs::FileExt,
    path::Path,
};

pub(super) const MAX_PART_BYTES: usize = 65_536;
pub(super) const MAX_PARTS: usize = 8_192;
pub(super) const PROJECT_BYTES: u64 = 512 * 1024 * 1024;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct ExpandedLimits {
    pub(crate) max_bytes: u64,
    pub(crate) decoded_graph_bytes: u64,
}

impl ExpandedLimits {
    pub(crate) fn selected_profile(profile: super::Profile) -> Option<Self> {
        (profile == super::Profile::Native).then_some(Self {
            max_bytes: 576 * 1024 * 1024,
            decoded_graph_bytes: 96 * 1024 * 1024,
        })
    }

    pub(super) fn max_parts(self) -> u64 {
        self.max_bytes.div_ceil(MAX_PART_BYTES as u64)
    }

    pub(super) fn is_expansion(self) -> bool {
        self.max_bytes > PROJECT_BYTES && (1..=self.max_bytes).contains(&self.decoded_graph_bytes)
    }
}

pub(super) struct Storage {
    file: File,
    parts: Vec<(u64, usize)>,
    hash: Sha256,
    pub(super) bytes: u64,
}

impl Storage {
    pub(super) fn create(directory: &Path) -> Result<Self> {
        Ok(Self {
            file: tempfile::tempfile_in(directory)?,
            parts: Vec::new(),
            hash: Sha256::new(),
            bytes: 0,
        })
    }

    pub(super) fn part_count(&self) -> usize {
        self.parts.len()
    }

    pub(super) fn stage(&mut self, ordinal: usize, payload: &[u8], budget: u64) -> Result<bool> {
        if let Some(&(offset, length)) = self.parts.get(ordinal) {
            if length != payload.len() {
                return Ok(false);
            }
            let mut prior = vec![0; length];
            self.file.read_exact_at(&mut prior, offset)?;
            return Ok(prior == payload);
        }
        let length = payload.len() as u64;
        if ordinal != self.parts.len() || length > budget {
            return Ok(false);
        }
        self.file.write_all(payload)?;
        self.parts.push((self.bytes, payload.len()));
        self.hash.update(payload);
        self.bytes += length;
        Ok(true)
    }

    pub(super) fn check(
        &self,
        count: usize,
        bytes: Option<u64>,
        digest: Option<&str>,
        legacy: bool,
    ) -> bool {
        self.parts.len() == count
            && match (bytes, digest) {
                (Some(bytes), Some(digest)) => {
                    self.bytes == bytes && format!("{:x}", self.hash.clone().finalize()) == digest
                }
                (None, None) => legacy && count <= 32,
                _ => false,
            }
    }

    pub(super) fn reader(&mut self) -> Result<BufReader<&mut File>> {
        self.file.rewind()?;
        Ok(BufReader::new(&mut self.file))
    }

    pub(super) fn into_reader(mut self) -> Result<BufReader<File>> {
        self.file.rewind()?;
        Ok(BufReader::new(self.file))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Read;

    #[test]
    fn expanded_profile_is_native_and_finite() {
        let limits = ExpandedLimits::selected_profile(super::super::Profile::Native).unwrap();
        assert_eq!(limits.max_bytes, 603_979_776);
        assert_eq!(limits.max_parts(), 9_216);
        assert_eq!(limits.decoded_graph_bytes, 100_663_296);
        assert!(limits.is_expansion());
        assert!(ExpandedLimits::selected_profile(super::super::Profile::ReducedFixture).is_none());
        assert!(
            ExpandedLimits::selected_profile(super::super::Profile::DeclaredContentFixture)
                .is_none()
        );
        assert_eq!(PROJECT_BYTES, 512 * 1024 * 1024);
        assert_eq!(MAX_PARTS, 8_192);
        assert_eq!(MAX_PART_BYTES, 65_536);
    }

    #[test]
    fn orders_parts_checks_retries_and_seal_and_leaves_no_named_payload() {
        let directory = tempfile::tempdir().unwrap();
        let mut storage = Storage::create(directory.path()).unwrap();
        assert!(!storage.stage(1, b"bc", 3).unwrap());
        assert!(storage.stage(0, b"a", 3).unwrap());
        assert!(storage.stage(0, b"a", 0).unwrap());
        assert!(!storage.stage(0, b"b", 0).unwrap());
        assert!(!storage.stage(1, b"bc", 1).unwrap());
        assert!(storage.stage(1, b"bc", 2).unwrap());
        let digest = format!("{:x}", Sha256::digest(b"abc"));
        assert!(storage.check(2, Some(3), Some(&digest), false));
        assert!(!storage.check(2, Some(3), Some("wrong"), false));
        assert!(!storage.check(2, Some(4), Some(&digest), false));
        assert!(!storage.check(1, Some(3), Some(&digest), false));
        let mut actual = Vec::new();
        storage
            .into_reader()
            .unwrap()
            .read_to_end(&mut actual)
            .unwrap();
        assert_eq!(actual, b"abc");
        assert!(directory.path().read_dir().unwrap().next().is_none());
    }
}
