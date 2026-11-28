use std::{io, os::unix::fs::MetadataExt};

use crate::Result;

use super::Capture;

impl Capture {
    pub(crate) fn verify_root(&self) -> Result<()> {
        if !self.root.symlink_metadata().is_ok_and(|current| {
            current.is_dir()
                && (current.dev(), current.ino()) == self.root_identity
        }) {
            return Err(
                "Project root changed during capture; restart the loader"
                    .into(),
            );
        }
        Ok(())
    }

    pub(crate) fn control_identity(&self) -> io::Result<(u64, u64)> {
        let metadata = self.control.symlink_metadata()?;
        if !metadata.is_dir() {
            return Err(io::Error::new(
                io::ErrorKind::NotADirectory,
                "Project control path must be a real directory",
            ));
        }
        if cfg!(target_os = "macos")
            && self.control.canonicalize()? != self.control
        {
            return Err(io::ErrorKind::NotFound.into());
        }
        Ok((metadata.dev(), metadata.ino()))
    }

    pub(super) fn verify_control(&self, expected: (u64, u64)) -> Result<()> {
        self.verify_root()?;
        if self.control_identity()? != expected {
            return Err(io::Error::new(
                io::ErrorKind::WouldBlock,
                "Project control directory changed during capture",
            )
            .into());
        }
        Ok(())
    }
}
