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
    io,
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
    pub(crate) fn control(&self, root: &Path) -> Result<PathBuf> {
        let mut found = None;
        for marker in ['.', '_'] {
            if self.marker.is_some_and(|expected| expected != marker) {
                continue;
            }
            let path = root.join(format!("{marker}anechoic_{}", self.name));
            match path.symlink_metadata() {
                Ok(info) if info.is_dir() && found.is_none() => {
                    found = Some(path);
                }
                Ok(info) if info.is_dir() || self.marker.is_some() => {
                    return Err(
                        "invalid or ambiguous control directory".into()
                    );
                }
                Ok(_) => {}
                Err(error) if error.kind() == io::ErrorKind::NotFound => {}
                Err(error) => return Err(error.into()),
            }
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
    let (body, atom_id) = carrier::manifest(raw, file)?;
    let source = formal_manifest(body)?;
    declaration::parse(&source, &atom_id)
}
