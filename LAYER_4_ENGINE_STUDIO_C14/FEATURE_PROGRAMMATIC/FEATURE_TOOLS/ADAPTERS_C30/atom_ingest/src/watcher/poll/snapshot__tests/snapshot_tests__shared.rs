use super::*;
use std::{
    fs,
    time::{SystemTime, UNIX_EPOCH},
};

#[test]
fn changed_directory_diagnostic_is_bounded_and_redacted() {
    let error = changed_directory("private/path", (2, 3), (4, 5));
    assert_eq!(error.kind(), io::ErrorKind::WouldBlock);
    assert_eq!(
        error.to_string(),
        "source directory changed during scan: path_sha256=0a889c61c065f90bb2af91f471c95af9859d3fd20353557e53e5cf30b836cd21 previous=2:3 observed=4:5"
    );
}

#[test]
fn snapshots_pair_moves_and_report_changes_without_cross_project_paths()
-> io::Result<()> {
    let dir = std::env::temp_dir().join(format!(
        "poll-{}-{}",
        std::process::id(),
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_err(io::Error::other)?
            .as_nanos()
    ));
    let a = dir.join("a");
    let b = dir.join("b");
    let ac = a.join("control");
    let bc = b.join("control");
    fs::create_dir_all(ac.join("one"))?;
    fs::create_dir_all(ac.join("two"))?;
    fs::create_dir_all(&bc)?;
    fs::create_dir_all(ac.join("000_ANECHOIC_framework"))?;
    let empty_a = scan(&a, &ac)?.1;
    let empty_b = scan(&b, &bc)?.1;
    let first = ac.join("one/AN-T-1.md");
    fs::write(&first, "first")?;
    fs::write(ac.join("000_ANECHOIC_framework/AN-T-9.md"), "excluded")?;
    std::os::unix::fs::symlink(&bc, ac.join("linked-project"))?;
    let created = scan(&a, &ac)?.1;
    let (events, reconcile) = changes(&empty_a, &created);
    assert!(!reconcile);
    assert!(
        events.iter().any(|e| e["kind"] == "create"
            && e["paths"][0] == "control/one/AN-T-1.md")
    );
    assert!(events.iter().all(|e| !e.to_string().contains("AN-T-9")));
    assert!(
        events
            .iter()
            .all(|e| !e.to_string().contains("linked-project"))
    );
    assert_eq!(changes(&empty_b, &scan(&b, &bc)?.1), (Vec::new(), false));
    fs::write(&first, "changed content")?;
    let edited = scan(&a, &ac)?.1;
    assert!(!changes(&created, &edited).1);
    assert!(
        changes(&created, &edited)
            .0
            .iter()
            .any(|e| e["kind"] == "modify")
    );
    let moved = ac.join("two/AN-T-2.md");
    fs::rename(&first, &moved)?;
    let renamed = scan(&a, &ac)?.1;
    assert!(!changes(&edited, &renamed).1);
    assert!(
        changes(&edited, &renamed).0.iter().any(|e| e["kind"]
            == "rename_both"
            && e["paths"]
                == json!(["control/one/AN-T-1.md", "control/two/AN-T-2.md"]))
    );
    fs::rename(ac.join("two"), ac.join("three"))?;
    let directory_move = scan(&a, &ac)?.1;
    assert!(!changes(&renamed, &directory_move).1);
    assert!(changes(&renamed, &directory_move).0.iter().any(|e| {
        e["kind"] == "rename_both"
            && e["paths"] == json!(["control/two", "control/three"])
    }));
    fs::remove_file(ac.join("three/AN-T-2.md"))?;
    let deleted = scan(&a, &ac)?.1;
    assert!(!changes(&directory_move, &deleted).1);
    assert!(
        changes(&directory_move, &deleted)
            .0
            .iter()
            .any(|e| e["kind"] == "remove")
    );
    fs::remove_dir_all(&ac)?;
    assert!(scan(&a, &ac).is_err());
    fs::remove_dir_all(dir)?;
    Ok(())
}

#[test]
fn ambiguous_hard_links_and_large_batches_request_reconciliation() {
    let entry = Entry {
        id: (1, 2),
        version: (0, 0, 0, 0, 0),
        directory: false,
    };
    let old = BTreeMap::from([
        ("control/a".into(), entry.clone()),
        ("control/link".into(), entry.clone()),
    ]);
    let new = BTreeMap::from([
        ("control/b".into(), entry.clone()),
        ("control/link".into(), entry.clone()),
    ]);
    let (events, reconcile) = changes(&old, &new);
    assert!(reconcile);
    assert!(events.iter().all(|e| e["kind"] != "rename_both"));
    let unrelated = Entry {
        id: (1, 3),
        ..entry.clone()
    };
    let replacement = BTreeMap::from([("control/b".into(), unrelated)]);
    let (independent, reconcile) = changes(
        &BTreeMap::from([("control/a".into(), entry.clone())]),
        &replacement,
    );
    assert!(!reconcile);
    assert_eq!(
        independent,
        vec![
            json!({"kind":"remove", "paths":["control/a"]}),
            json!({"kind":"create", "paths":["control/b"]}),
        ]
    );
    let type_changed = Entry {
        directory: true,
        ..entry.clone()
    };
    assert!(
        changes(
            &BTreeMap::from([("control/a".into(), entry.clone())]),
            &BTreeMap::from([("control/b".into(), type_changed)]),
        )
        .1
    );
    let linked = BTreeMap::from([
        ("control/a".into(), entry.clone()),
        ("control/link".into(), entry.clone()),
    ]);
    assert!(
        changes(
            &BTreeMap::from([("control/a".into(), entry.clone())]),
            &linked
        )
        .1
    );
    let many = (0..65)
        .map(|n| (format!("control/{n}"), entry.clone()))
        .collect();
    assert_eq!(changes(&Snapshot::new(), &many), (Vec::new(), true));
}

#[test]
fn project_snapshot_includes_sources_and_skips_excluded_directories()
-> io::Result<()> {
    let dir = std::env::temp_dir().join(format!(
        "poll-project-{}-{}",
        std::process::id(),
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_err(io::Error::other)?
            .as_nanos()
    ));
    let control = dir.join("control");
    fs::create_dir_all(&control)?;
    fs::create_dir_all(dir.join("src"))?;
    fs::create_dir_all(dir.join("node_modules/lib"))?;
    fs::write(dir.join("src/a.py"), "pass")?;
    fs::write(dir.join("node_modules/lib/a.py"), "private")?;
    let snapshot = scan_extra(&dir, &control, None)?.1;
    assert!(snapshot.contains_key("src/a.py"));
    assert!(!snapshot.keys().any(|path| path.starts_with("node_modules")));
    fs::remove_dir_all(dir)?;
    Ok(())
}

#[test]
fn runtime_history_writes_do_not_change_poll_snapshot() -> io::Result<()> {
    use std::io::Write;
    let dir = std::env::temp_dir().join(format!(
        "history-poll-{}-{}",
        std::process::id(),
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_err(io::Error::other)?
            .as_nanos()
    ));
    let control = dir.join("control");
    let history = dir.join(".anechoic_runtime/iwe_console/query_log");
    fs::create_dir_all(&control)?;
    fs::create_dir_all(&history)?;
    let before = scan_extra(&dir, &control, None)?.1;
    let path = history.join("duckdb-control.csv");
    fs::write(&path, "header\n")?;
    let after_create = scan_extra(&dir, &control, None)?.1;
    assert_eq!(changes(&before, &after_create), (Vec::new(), false));
    fs::OpenOptions::new()
        .append(true)
        .open(&path)?
        .write_all(b"query\n")?;
    let after_write = scan_extra(&dir, &control, None)?.1;
    assert_eq!(changes(&after_create, &after_write), (Vec::new(), false));
    fs::remove_file(path)?;
    let after_delete = scan_extra(&dir, &control, None)?.1;
    assert_eq!(changes(&after_write, &after_delete), (Vec::new(), false));
    fs::remove_dir_all(dir)?;
    Ok(())
}
