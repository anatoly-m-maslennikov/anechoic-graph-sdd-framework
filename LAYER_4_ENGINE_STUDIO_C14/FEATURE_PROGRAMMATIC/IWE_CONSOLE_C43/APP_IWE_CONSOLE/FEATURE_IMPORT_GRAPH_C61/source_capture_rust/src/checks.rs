use std::{ffi::OsStr, fs, io, path::Path};

use super::facts::extract;

#[test]
fn preserves_sites_and_unique_forwarding() -> Result<(), &'static str> {
    let source = "\
from .support import call as public_call, sibling\n\
# import-graph: previous-image\n\
import prior.image\n\
def configure():\n    global sibling\n    import hidden\n";
    let facts = extract(source).ok_or("expected parsed source")?;
    assert_eq!(facts.imports.len(), 4);
    assert_eq!(
        facts.imports[2],
        ("prior.image".into(), None, 0, 3, 0, true)
    );
    assert_eq!(
        facts.forwarded,
        [("public_call".into(), "call".into(), 1, 0)]
    );
    Ok(())
}

#[test]
fn delegates_invalid_or_version_dependent_sources() {
    for source in ["from .", "# coding: latin-1\n", "import café\n"] {
        assert!(extract(source).is_none());
    }
    assert!(extract(&format!("value = {}\n", "9".repeat(700))).is_none());
}

#[test]
fn follows_package_layout() -> io::Result<()> {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    check_layout(root, root)
}

fn check_layout(root: &Path, directory: &Path) -> io::Result<()> {
    let (mut folders, mut files, mut modules, mut shared) = (0, 0, 0, 0);
    for entry in fs::read_dir(directory)? {
        let entry = entry?;
        let path = entry.path();
        let name = entry.file_name();
        if entry.file_type()?.is_dir() {
            if directory == root && name == "target" {
                continue;
            }
            folders +=
                usize::from(!name.as_encoded_bytes().ends_with(b"__tests"));
            check_layout(root, &path)?;
        } else {
            files += 1;
            if path.extension() == Some(OsStr::new("rs")) {
                modules += 1;
                shared += usize::from(
                    name.as_encoded_bytes().ends_with(b"__shared.rs"),
                );
                assert!(
                    entry.metadata()?.len() <= 6 * 1024,
                    "{}",
                    path.display()
                );
            }
        }
    }
    assert!(folders <= 5 && files <= 7, "{}", directory.display());
    assert!(modules == 0 || shared == 1, "{}", directory.display());
    Ok(())
}
