#[cfg(feature = "staging")]
mod authority;
#[cfg(feature = "staging")]
#[path = "checkpoint.rs"]
mod checkpoint;
#[path = "file_read.rs"]
mod file_read;
#[cfg(feature = "staging")]
#[path = "scan.rs"]
mod scan;
#[cfg(feature = "staging")]
mod scan_directory;
#[cfg(feature = "staging")]
#[path = "stage.rs"]
mod stage;
#[path = "studio/studio__shared.rs"]
mod studio;
#[cfg(all(test, feature = "staging"))]
#[path = "capture__tests/capture_tests__shared.rs"]
mod tests;

use std::{ffi::OsStr, path::Path};
#[cfg(feature = "staging")]
use std::{
    fs::File,
    os::unix::fs::MetadataExt,
    path::{Component, PathBuf},
};

#[cfg(feature = "staging")]
use rustix::fs::{Mode, OFlags, open};
#[cfg(feature = "staging")]
use sha2::{Digest, Sha256};

#[cfg(feature = "staging")]
use crate::{Result, manifest, staging};

use file_read::read_from;
#[cfg(all(test, feature = "staging"))]
use scan_directory::ScanDirectory;
pub(crate) use studio::serve_studio;

const MAX_FILE_BYTES: usize = 64 * 1024 * 1024;
#[cfg(feature = "staging")]
const ARCHIVE_DIR: &str = "09_archived";

#[cfg(feature = "staging")]
pub(crate) struct Capture {
    pub(crate) root: PathBuf,
    pub(crate) control: PathBuf,
    pub(crate) binding: String,
    file_prefix: String,
    descriptor: File,
    root_identity: (u64, u64),
    load_archives: bool,
}

#[cfg(feature = "staging")]
impl Capture {
    pub(crate) fn new(
        root: &Path,
        manifest_file: &Path,
        load_archives: bool,
    ) -> Result<Self> {
        let root = root.canonicalize()?;
        if !one_part(manifest_file)
            || manifest_file.extension() != Some(OsStr::new("md"))
            || protected(&root.join(manifest_file))
        {
            return Err(
                "Manifest must name a Markdown file at Project root".into()
            );
        }
        let descriptor = File::from(open(
            &root,
            OFlags::RDONLY | OFlags::DIRECTORY | OFlags::NOFOLLOW,
            Mode::empty(),
        )?);
        let root_metadata = descriptor.metadata()?;
        let root_identity = (root_metadata.dev(), root_metadata.ino());
        let manifest_path = root.join(manifest_file);
        let (raw, _) =
            read_from(&descriptor, manifest_file, |_| MAX_FILE_BYTES)
                .map_err(|error| {
                    format!(
                        "cannot read Manifest {}: {error}",
                        manifest_path.display()
                    )
                })?;
        let project =
            manifest::parse(&raw, manifest_file).map_err(|error| {
                format!(
                    "invalid Manifest {}: {error}",
                    manifest_path.display()
                )
            })?;
        let control = project.control(&root, manifest_file)?;
        let mut binding = Sha256::new();
        binding.update(b"anechoic-atom-ingest-resume-v7\0");
        binding.update(root.as_os_str().as_encoded_bytes());
        binding.update([0]);
        binding.update(manifest_file.as_os_str().as_encoded_bytes());
        binding.update([0]);
        binding.update(control.as_os_str().as_encoded_bytes());
        binding.update([0, u8::from(load_archives)]);
        binding.update(staging::BATCH_BYTES.to_string());
        binding.update(Sha256::digest(raw));
        Ok(Self {
            root,
            control,
            binding: format!("{:x}", binding.finalize()),
            file_prefix: format!("{}-", project.prefix),
            descriptor,
            root_identity,
            load_archives,
        })
    }

    fn included(&self, path: &Path) -> bool {
        path.extension() == Some(OsStr::new("md"))
            && path
                .file_stem()
                .and_then(OsStr::to_str)
                .is_some_and(|name| {
                    name.strip_prefix(&self.file_prefix).is_some_and(|tail| {
                        matches!(
                            tail.as_bytes(),
                            [b'T' | b'S' | b'P', b'-', ..]
                        )
                    })
                })
            && self.control_path(path)
    }

    fn control_relative<'a>(&self, path: &'a Path) -> Option<&'a Path> {
        let relative = path.strip_prefix(&self.control).ok()?;
        (relative.to_str().is_some()
            && !protected(path)
            && !relative.starts_with("000_ANECHOIC_framework"))
        .then_some(relative)
    }

    pub(crate) fn watched_path(&self, path: &Path) -> bool {
        path.starts_with(&self.control)
    }

    pub(crate) fn control_path(&self, path: &Path) -> bool {
        self.control_relative(path).is_some_and(|relative| {
            self.load_archives
                || !relative.iter().any(|part| part == ARCHIVE_DIR)
        })
    }

    pub(crate) fn relative<'a>(&self, path: &'a Path) -> Result<&'a str> {
        path.strip_prefix(&self.root)?
            .to_str()
            .ok_or_else(|| "carrier path is not UTF-8".into())
    }
}

fn protected(path: &Path) -> bool {
    path.iter().filter_map(OsStr::to_str).any(|name| {
        name == ".env"
            || name.starts_with(".env.")
            || name.ends_with(".env")
            || matches!(name, ".ssh" | ".aws" | ".gnupg")
    })
}

#[cfg(feature = "staging")]
fn one_part(path: &Path) -> bool {
    let mut parts = path.components();
    matches!(parts.next(), Some(Component::Normal(_)))
        && parts.next().is_none()
}
