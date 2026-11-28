use std::{
    fs,
    path::Path,
    thread::{self, JoinHandle},
    time::{Duration, Instant},
};

use duckdb::Connection;

use crate::{Result, capture::Capture, staging, watcher};

use super::{MANIFEST, VALID, with_temp_project, write_manifest};

#[test]
fn native_watch_matches_fresh_staging_after_each_operation() -> Result<()> {
    with_temp_project(check_operations)
}

fn check_operations(directory: &Path) -> Result<()> {
    let root = directory.join("project");
    let control = root.join("_anechoic_test");
    let framework = control.join("000_ANECHOIC_framework");
    let link = framework.join("ordinary-note.txt");
    fs::create_dir_all(control.join("nested"))?;
    fs::create_dir(&framework)?;
    write_manifest(&root)?;
    let initial = control.join("AN-T-1-initial.md");
    fs::write(&initial, VALID)?;
    fs::hard_link(&initial, &link)?;

    let capture = Capture::new(&root, Path::new(MANIFEST), true)?;
    let watched = Capture::new(&root, Path::new(MANIFEST), true)?;
    let reader = Connection::open_in_memory()?;
    staging::initialize(&reader, &capture.binding)?;
    let mut writer = reader.try_clone()?;
    let task = thread::spawn(move || {
        watcher::watch(&watched, &mut writer, false)
            .map_err(|error| error.to_string())
    });

    let check = |operation: &str| -> Result<()> {
        let mut fresh = Connection::open_in_memory()?;
        staging::initialize(&fresh, &capture.binding)?;
        capture.startup(&mut fresh)?;
        wait_for_rows(&reader, &rows(&fresh)?, operation, &task)
    };

    let added = control.join("AN-T-2-added.md");
    let renamed = control.join("AN-T-2-renamed.md");
    let moved = control.join("nested/AN-T-2-renamed.md");
    let result = (|| {
        check("startup")?;
        fs::write(&added, b"---\natom_id: AN-T-2\n---\nadded")?;
        check("add")?;
        fs::write(&added, b"---\natom_id: AN-T-2\n---\nnew body")?;
        check("update")?;
        fs::write(&added, b"missing frontmatter")?;
        check("update to malformed")?;
        fs::rename(added, &renamed)?;
        check("rename")?;
        fs::rename(renamed, &moved)?;
        check("move")?;
        fs::remove_file(moved)?;
        check("remove")?;
        fs::write(&link, b"---\natom_id: AN-T-1\n---\nhard link update")?;
        check("write through an excluded path")?;

        let alias = root.join("_anechoic_TEST");
        fs::rename(&control, &alias)?;
        wait_for_rows(&reader, &[], "case-only control rename", &task)?;
        fs::rename(alias, &control)?;
        check("control restored")?;
        fs::write(control.join("nested/AN-T-3.md"), VALID)?;
        check("nested update after restoration")
    })();

    // Trigger the watcher's root identity check so the thread can exit.
    fs::rename(root, directory.join("finished"))?;
    let exit = task.join().map_err(|_| "native watcher thread panicked")?;
    if let Err(message) = exit
        && message != "Project root changed during capture; restart the loader"
    {
        return Err(message.into());
    }
    result
}

fn wait_for_rows(
    db: &Connection,
    expected: &[(String, String)],
    operation: &str,
    watcher: &JoinHandle<std::result::Result<(), String>>,
) -> Result<()> {
    let deadline = Instant::now() + Duration::from_secs(10);
    loop {
        let actual = rows(db)?;
        if actual == expected {
            return Ok(());
        }
        if watcher.is_finished() || Instant::now() >= deadline {
            return Err(format!(
                "{operation}: expected {expected:?}, found {actual:?}"
            )
            .into());
        }
        thread::sleep(Duration::from_millis(25));
    }
}

fn rows(db: &Connection) -> duckdb::Result<Vec<(String, String)>> {
    db.prepare(
        "SELECT 'parsed' AS kind, to_json(p)::VARCHAR AS payload
         FROM parsed_files AS p
         UNION ALL
         SELECT 'failed', to_json(f)::VARCHAR FROM failed_files AS f
         ORDER BY kind, payload",
    )?
    .query_map([], |row| Ok((row.get(0)?, row.get(1)?)))?
    .collect()
}
