use std::{fs, os::unix::fs::symlink, path::Path};

use crate::{Result, capture::Capture};

use super::{MANIFEST, with_temp_project, write_manifest};

#[test]
fn uses_exact_root_names_and_refuses_reserved_controls() -> Result<()> {
    with_temp_project(|root| {
        write_manifest(root)?;
        let path = Path::new(MANIFEST);
        let exact = root.join("_anechoic_test");
        let different = root.join("_anechoic_TEST");
        fs::create_dir(&different)?;
        assert!(Capture::new(root, path, true).is_err());
        fs::rename(different, &exact)?;
        assert_eq!(Capture::new(root, path, true)?.control, exact);

        let different = MANIFEST.replace("test", "TEST");
        assert!(Capture::new(root, Path::new(&different), true).is_err());
        let link = root.join(".anechoic_other");
        symlink(&exact, &link)?;
        assert!(Capture::new(root, path, true).is_err());
        fs::remove_file(link)?;

        let manifest = root.join(path);
        let raw = fs::read_to_string(&manifest)?;
        fs::write(manifest, raw.replace("name='Test'", "name='Runtime'"))?;
        fs::create_dir(root.join("_anechoic_runtime"))?;
        assert!(Capture::new(root, path, true).is_err());
        Ok(())
    })
}

#[cfg(target_os = "linux")]
#[test]
fn keeps_valid_carriers_alongside_non_utf8_paths() -> Result<()> {
    use std::{ffi::OsStr, os::unix::ffi::OsStrExt};

    use duckdb::Connection;

    use crate::staging;

    with_temp_project(|directory| {
        let root = directory.join(OsStr::from_bytes(b"ancestor-\xff"));
        let control = root.join("_anechoic_test");
        let invalid = control.join(OsStr::from_bytes(b"nested-\xff"));
        fs::create_dir_all(&invalid)?;
        write_manifest(&root)?;
        let valid_atom = control.join("AN-T-1.md");
        let invalid_atom = invalid.join("AN-T-2.md");
        fs::write(&valid_atom, super::VALID)?;
        fs::write(&invalid_atom, super::VALID)?;

        let capture = Capture::new(&root, Path::new(MANIFEST), true)?;
        let mut db = Connection::open_in_memory()?;
        staging::initialize(&db, &capture.binding)?;
        assert_eq!(capture.startup(&mut db)?, 1);

        fs::write(&valid_atom, b"---\natom_id: AN-T-1\n---\nupdated")?;
        assert_eq!(capture.resume(&mut db)?, 1);
        fs::write(&valid_atom, b"---\natom_id: AN-T-1\n---\nevent")?;
        capture.changed(&mut db, &[invalid_atom, valid_atom])?;
        let body: String =
            db.query_row("SELECT body FROM parsed_files", [], |row| {
                row.get(0)
            })?;
        assert_eq!(body, "event");
        Ok(())
    })
}
