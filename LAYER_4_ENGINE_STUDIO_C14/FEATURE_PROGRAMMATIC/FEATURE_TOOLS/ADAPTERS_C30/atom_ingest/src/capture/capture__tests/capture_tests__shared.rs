use std::{fs, path::Path, time::SystemTime};

use duckdb::Connection;

use crate::{Result, staging};

use super::{ARCHIVE_DIR, Capture};

#[path = "recovery.rs"]
mod recovery;
mod scope;
#[path = "watch.rs"]
mod watch;

const MANIFEST: &str = "AN-S-1-SPEC-PROJECT_MANIFEST--test.md";
const VALID: &[u8] = b"---\natom_id: AN-T-1\n---\nbody";

fn parsed(db: &Connection) -> duckdb::Result<u64> {
    db.query_row("SELECT count(*) FROM parsed_files", [], |row| row.get(0))
}

#[test]
fn commits_foreground_before_archive_and_can_skip_archive() -> Result<()> {
    with_temp_project(check_archive_startup)
}

fn with_temp_project(check: impl FnOnce(&Path) -> Result<()>) -> Result<()> {
    let stamp = SystemTime::now().duration_since(SystemTime::UNIX_EPOCH)?;
    let root = std::env::temp_dir().join(format!(
        "anechoic-ingest-{}-{}",
        std::process::id(),
        stamp.as_nanos(),
    ));
    fs::create_dir(&root)?;
    let root = root.canonicalize()?;
    let result = check(&root);
    fs::remove_dir_all(root)?;
    result
}

fn write_manifest(root: &Path) -> Result<()> {
    fs::write(
        root.join(MANIFEST),
        concat!(
            "---\natom_family: SPEC\natom_id: AN-S-1\ntier: -1\ncontainer: {component: C0}\n",
            "context: {template: project_manifest}\n",
            "state: {status: active, version: 1, updated_at: '2026-11-28T00:00:00Z'}\n---\n",
            "\n## Formal Manifest\n\n```python anechoic-edsl\n",
            "from anechoic.model import ComponentManifest\n",
            "ComponentManifest(name='Test', prefix='AN', ",
            "parameters={'root': {'prefix': 'underscore'}})\n```\n"
        ),
    )?;
    Ok(())
}

fn check_archive_startup(root: &Path) -> Result<()> {
    let control = Path::new("_anechoic_test");
    let manifest = Path::new(MANIFEST);
    let archive = root.join(control).join("tickets").join(ARCHIVE_DIR);
    fs::create_dir_all(&archive)?;
    write_manifest(root)?;
    fs::write(root.join("AN-S-1-outside.md"), VALID)?;
    let dot = root.join(".anechoic_test");
    fs::create_dir(&dot)?;
    fs::write(dot.join("AN-T-3-wrong-directory.md"), VALID)?;
    let foreground = root.join(control);
    fs::write(foreground.join("AN-T-1-active.md"), VALID)?;
    fs::write(
        foreground.join("AN-P-1-plan.md"),
        b"---\natom_id: AN-P-1\n---\n",
    )?;
    fs::write(
        foreground.join("AN-S-1-spec.md"),
        b"---\natom_id: AN-S-1\n---\n",
    )?;
    fs::write(foreground.join("AN2-T-2-other.md"), VALID)?;
    fs::write(foreground.join("AN-C-2-component.md"), VALID)?;
    fs::write(foreground.join("README.md"), b"missing frontmatter")?;
    fs::write(archive.join("AN-T-1@1-old.md"), VALID)?;
    fs::write(archive.join("AN-S-2-broken.md"), b"missing frontmatter")?;
    let capture = Capture::new(root, manifest, true)?;
    let mut db = Connection::open_in_memory()?;
    staging::initialize(&db, &capture.binding)?;
    db.execute_batch(
        "CREATE UNIQUE INDEX injected ON parsed_files (atom_id)",
    )?;
    assert!(capture.startup(&mut db).is_err());
    assert_eq!(parsed(&db)?, 3);
    assert!(capture.reconcile(&mut db).is_err());
    assert_eq!(parsed(&db)?, 3);

    let skip = Capture::new(root, manifest, false)?;
    let mut skip_db = Connection::open_in_memory()?;
    staging::initialize(&skip_db, &skip.binding)?;
    assert_eq!(skip.startup(&mut skip_db)?, 3);
    assert_eq!(parsed(&skip_db)?, 3);

    db.execute_batch("DROP INDEX injected")?;
    assert_eq!(capture.reconcile(&mut db)?, 5);
    assert_eq!(parsed(&db)?, 4);
    let issue: String =
        db.query_row("SELECT issue FROM failed_files", [], |row| row.get(0))?;
    assert_eq!(issue, "CARRIER_INVALID");

    assert_eq!(capture.resume(&mut db)?, 5);
    recovery::check(&capture, &skip, &mut db)
}
