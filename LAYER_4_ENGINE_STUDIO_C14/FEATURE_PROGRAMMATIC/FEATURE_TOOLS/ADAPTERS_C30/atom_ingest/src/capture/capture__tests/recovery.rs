use std::{ffi::OsStr, fs, fs::File, io, os::unix::ffi::OsStrExt, path::Path};

use duckdb::Connection;
use sha2::{Digest, Sha256};

use crate::{Result, staging};

use super::super::{ARCHIVE_DIR, Capture, ScanDirectory};
use super::{MANIFEST, VALID, parsed};

pub(super) fn check(
    capture: &Capture,
    skip: &Capture,
    db: &mut Connection,
) -> Result<()> {
    let root = &capture.root;
    let foreground = &capture.control;
    let archive = foreground.join("tickets").join(ARCHIVE_DIR);
    let manifest = Path::new(MANIFEST);
    let active = foreground.join("AN-T-1-active.md");
    let before = active.metadata()?;
    fs::write(&active, b"---\natom_id: AN-T-1\n---\nedit")?;
    File::open(&active)?
        .set_times(fs::FileTimes::new().set_modified(before.modified()?))?;
    fs::remove_file(foreground.join("AN-P-1-plan.md"))?;
    assert_eq!(capture.reconcile(db)?, 4);
    assert_eq!(parsed(db)?, 3);
    let edited: (String, String) = db.query_row(
        "SELECT body, source_sha256 FROM parsed_files
             WHERE source_path LIKE '%/AN-T-1-active.md'",
        [],
        |row| Ok((row.get(0)?, row.get(1)?)),
    )?;
    assert_eq!(edited.0, "edit");
    assert_eq!(
        edited.1,
        format!("{:x}", Sha256::digest(fs::read(&active)?)),
    );
    assert!(skip.resume(db).is_err());

    fs::write(
        archive.join("AN-S-2-broken.md"),
        b"---\natom_id: AN-S-2\n---\nfixed",
    )?;
    assert_eq!(capture.resume(db)?, 4);
    assert_eq!(parsed(db)?, 4);

    let mut scan = ScanDirectory::new(&capture.descriptor);
    let relative = archive.strip_prefix(root)?;
    assert!(scan.select(relative)?.is_some());
    assert!(scan.select(foreground.strip_prefix(root)?)?.is_some());
    let moved = root.join("moved-archive");
    fs::rename(&archive, &moved)?;
    std::os::unix::fs::symlink(&moved, &archive)?;
    assert_eq!(
        scan.verify().map_err(|error| error.kind()),
        Err(io::ErrorKind::WouldBlock)
    );
    fs::remove_file(&archive)?;
    assert_eq!(capture.reconcile(db)?, 2);
    assert_eq!(parsed(db)?, 2);

    let link = foreground.join("AN-T-2-link.md");
    std::os::unix::fs::symlink(&active, &link)?;
    capture.changed(db, &[link])?;
    assert!(staging::checkpoint(db)?.values().all(Option::is_some));
    assert_eq!(capture.reconcile(db)?, 2);

    let directory = foreground.join("plain.md");
    fs::create_dir(&directory)?;
    let carrier = directory.join("AN-T-2-moved.md");
    fs::write(&carrier, VALID)?;
    capture.changed(db, &[carrier])?;
    assert_eq!(parsed(db)?, 3);
    let gone = root.join("gone");
    fs::rename(&directory, &gone)?;
    let renamed = notify::Event::new(notify::EventKind::Modify(
        notify::event::ModifyKind::Name(notify::event::RenameMode::From),
    ))
    .add_path(directory);
    assert!(crate::watcher::needs_reconciliation(capture, db, &renamed)?);
    let temporary = notify::Event::new(notify::EventKind::Remove(
        notify::event::RemoveKind::File,
    ))
    .add_path(foreground.join(".editor.tmp"));
    assert!(!crate::watcher::needs_reconciliation(
        capture, db, &temporary
    )?);
    let non_utf8 = notify::Event::new(renamed.kind)
        .add_path(foreground.join(OsStr::from_bytes(b".editor.\xff")));
    assert!(!crate::watcher::needs_reconciliation(
        capture, db, &non_utf8
    )?);
    assert_eq!(capture.reconcile(db)?, 2);

    let output_error = crate::output(root, root, true).err();
    assert_eq!(
        output_error.as_deref().map(ToString::to_string).as_deref(),
        Some("output directory must be outside the watched Project")
    );

    let prior_control = root.join("paused-control");
    fs::rename(&capture.control, &prior_control)?;
    std::os::unix::fs::symlink(&prior_control, &capture.control)?;
    assert!(capture.resume(db).is_err());
    assert!(capture.withdraw(db).is_err());
    assert_eq!(parsed(db)?, 2);
    fs::remove_file(&capture.control)?;
    assert_eq!(capture.withdraw(db)?, 2);
    assert_eq!(parsed(db)?, 0);
    fs::rename(prior_control, &capture.control)?;
    assert_eq!(capture.reconcile(db)?, 2);

    let manifest_path = root.join(manifest);
    let source = fs::read_to_string(&manifest_path)?;
    fs::write(
        &manifest_path,
        source.replace(
            "'root': {'prefix': 'underscore'}",
            concat!(
                "'root': {'prefix': 'underscore'}, ",
                "'paths': {'control_root': '.anechoic_other'}",
            ),
        ),
    )?;
    assert!(Capture::new(root, manifest, true).is_err());

    let original = root.with_extension("original");
    fs::rename(root, &original)?;
    fs::create_dir(root)?;
    let replaced = capture.reconcile(db);
    fs::remove_dir(root)?;
    fs::rename(original, root)?;
    assert_eq!(parsed(db)?, 2);
    assert_eq!(
        replaced
            .err()
            .as_deref()
            .map(ToString::to_string)
            .as_deref(),
        Some("Project root changed during capture; restart the loader")
    );
    Ok(())
}
