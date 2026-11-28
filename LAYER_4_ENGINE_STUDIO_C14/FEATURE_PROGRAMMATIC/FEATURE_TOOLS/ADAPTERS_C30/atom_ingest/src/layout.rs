use std::{ffi::OsStr, fs, io, path::Path};

#[test]
fn follows_package_layout() -> io::Result<()> {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    check(root, root)
}

fn check(root: &Path, directory: &Path) -> io::Result<()> {
    let mut folders = 0;
    let mut files = 0;
    let mut modules = 0;
    let mut entries = 0;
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
            check(root, &path)?;
        } else {
            files += 1;
            if path.extension() == Some(OsStr::new("rs")) {
                modules += 1;
                if name.as_encoded_bytes().ends_with(b"__shared.rs") {
                    entries += 1;
                }
                let size = fs::metadata(&path)?.len();
                assert!(
                    size <= 6 * 1024,
                    "{} has {size} bytes",
                    path.display()
                );
            }
        }
    }
    assert!(
        folders <= 5,
        "{} has {folders} child folders",
        directory.display()
    );
    assert!(files <= 7, "{} has {files} files", directory.display());
    assert!(
        modules == 0 || entries == 1,
        "{} has {entries} Rust __shared entries",
        directory.display()
    );
    Ok(())
}
