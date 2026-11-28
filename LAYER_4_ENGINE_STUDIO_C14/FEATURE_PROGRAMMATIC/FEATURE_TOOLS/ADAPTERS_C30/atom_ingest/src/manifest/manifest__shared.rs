#[path = "declaration.rs"]
mod declaration;
#[path = "document.rs"]
mod document;
#[path = "parameters.rs"]
mod parameters;
#[path = "settings.rs"]
mod settings;
#[cfg(test)]
#[path = "manifest__tests/manifest_tests__shared.rs"]
mod tests;

use std::{
    fs,
    path::{Path, PathBuf},
};

use crate::{Result, carrier};

use document::formal_manifest;

pub(crate) struct Project {
    name: String,
    pub(crate) prefix: String,
    marker: Option<char>,
    declared_control: Option<String>,
}

impl Project {
    pub(crate) fn control(
        &self,
        root: &Path,
        manifest: &Path,
    ) -> Result<PathBuf> {
        let mut found = None;
        let mut manifest_found = false;
        for entry in fs::read_dir(root)? {
            let entry = entry?;
            let name = entry.file_name();
            if name == manifest.as_os_str() {
                manifest_found = true;
                continue;
            }
            let Some((&marker, rest)) = name.as_encoded_bytes().split_first()
            else {
                continue;
            };
            if !matches!(marker, b'.' | b'_') {
                continue;
            }
            let Some(project) = rest.strip_prefix(b"anechoic_") else {
                continue;
            };
            if matches!(
                project,
                b"" | b"new"
                    | b"legacy"
                    | b"legacy_archive"
                    | b"runtime"
                    | b"tmp"
            ) {
                continue;
            }
            let kind = entry.file_type()?;
            if kind.is_symlink() {
                return Err(
                    "Project control candidates must not be symlinks".into()
                );
            }
            if project != self.name.as_bytes()
                || self
                    .marker
                    .is_some_and(|expected| expected != char::from(marker))
            {
                continue;
            }
            if kind.is_dir() && found.is_none() {
                found = Some(entry.path());
            } else if kind.is_dir() || self.marker.is_some() {
                return Err("invalid or ambiguous control directory".into());
            }
        }
        if !manifest_found {
            return Err(
                "Project Manifest filename must match its exact root entry"
                    .into(),
            );
        }
        let found = found.ok_or("Project control directory is missing")?;
        if self.declared_control.as_ref().is_some_and(|name| {
            found.file_name() != Some(std::ffi::OsStr::new(name))
        }) {
            return Err(
                "Project Manifest control_root contradicts the selection"
                    .into(),
            );
        }
        Ok(found)
    }
}

pub(crate) fn parse(raw: &[u8], file: &Path) -> Result<Project> {
    if !file
        .file_name()
        .and_then(std::ffi::OsStr::to_str)
        .is_some_and(|name| name.contains("-PROJECT_MANIFEST--"))
    {
        return Err("expected a native Project Manifest filename".into());
    }
    let (body, atom_id) = carrier::manifest(raw, file)?;
    let (source, wrapped) = formal_manifest(body)?;
    declaration::parse(&source, &atom_id, wrapped)
}
