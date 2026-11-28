use std::{
    collections::HashMap,
    fs::File,
    io,
    os::unix::fs::MetadataExt,
    path::{Path, PathBuf},
};

use super::file_read::open_directory;

type Identity = (u64, u64);

pub(super) struct ScanDirectory<'a> {
    root: &'a File,
    current: Option<(PathBuf, File)>,
    accepted: HashMap<PathBuf, Identity>,
}

impl<'a> ScanDirectory<'a> {
    pub(super) fn new(root: &'a File) -> Self {
        Self {
            root,
            current: None,
            accepted: HashMap::new(),
        }
    }

    pub(super) fn select(
        &mut self,
        parent: &Path,
    ) -> io::Result<Option<&File>> {
        if !self
            .current
            .as_ref()
            .is_some_and(|(path, _)| path == parent)
        {
            if let Some((path, directory)) = self.current.take() {
                let expected = identity(&directory)?;
                self.verify_parent(&path, expected)?;
                if self
                    .accepted
                    .get(&path)
                    .is_some_and(|previous| *previous != expected)
                {
                    return Err(changed(&path));
                }
                self.accepted.insert(path, expected);
            }
            // A failed open uses the per-file path to keep its diagnostic.
            self.current = open_directory(self.root, parent)
                .ok()
                .flatten()
                .map(|directory| (parent.to_owned(), directory));
        }
        Ok(self.current.as_ref().map(|(_, directory)| directory))
    }

    pub(super) fn verify(self) -> io::Result<()> {
        if let Some((path, directory)) = &self.current {
            self.verify_parent(path, identity(directory)?)?;
        }
        for (path, &expected) in &self.accepted {
            self.verify_parent(path, expected)?;
        }
        Ok(())
    }

    fn verify_parent(
        &self,
        path: &Path,
        expected: Identity,
    ) -> io::Result<()> {
        let reopened = open_directory(self.root, path)
            .and_then(|directory| {
                directory.ok_or(io::ErrorKind::NotFound.into())
            })
            .and_then(|directory| identity(&directory));
        if reopened.is_ok_and(|actual| actual == expected) {
            Ok(())
        } else {
            Err(changed(path))
        }
    }
}

fn identity(directory: &File) -> io::Result<Identity> {
    let metadata = directory.metadata()?;
    Ok((metadata.dev(), metadata.ino()))
}

fn changed(path: &Path) -> io::Error {
    io::Error::new(
        io::ErrorKind::WouldBlock,
        format!("directory changed during scan: {}", path.display()),
    )
}
