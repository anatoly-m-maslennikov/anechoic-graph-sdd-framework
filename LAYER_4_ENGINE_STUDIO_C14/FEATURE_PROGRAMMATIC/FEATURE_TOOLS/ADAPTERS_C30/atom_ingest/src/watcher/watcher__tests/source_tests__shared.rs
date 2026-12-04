use super::*;
use notify::EventKind;
use serde_json::json;

mod batches {
    use super::*;
    use notify::event::{CreateKind, ModifyKind, RenameMode};

    #[test]
    fn scoped_batches_keep_rename_order_and_request_reconciliation() {
        let root = Path::new("/project-a");
        let control = root.join("_anechoic_a");
        let from = control.join("dir/AN-T-1.md");
        let to = control.join("new/AN-T-1.md");
        let event =
            Event::new(EventKind::Modify(ModifyKind::Name(RenameMode::Both)))
                .add_path(from)
                .add_path(to);
        let result = batch(root, &control, [event], false);
        assert_eq!(result["project"], "/project-a");
        assert_eq!(result["changes"][0]["kind"], "rename_both");
        assert_eq!(
            result["changes"][0]["paths"],
            json!(["_anechoic_a/dir/AN-T-1.md", "_anechoic_a/new/AN-T-1.md"])
        );
        assert_eq!(result["reconcile"], true);
        let excluded = Event::new(EventKind::Create(CreateKind::File))
            .add_path(control.join("000_ANECHOIC_framework/AN-T-2.md"));
        let other = Event::new(EventKind::Create(CreateKind::File)).add_path(
            Path::new("/project-b/_anechoic_b/AN-T-2.md").to_owned(),
        );
        let result = batch(root, &control, [excluded, other], false);
        assert_eq!(result["changes"], json!([]));
        assert_eq!(result["reconcile"], false);
        assert_eq!(batch(root, &control, [], true)["reconcile"], true);
        assert!(scoped(root, &control, &control.join("../outside")).is_none());
        assert!(
            scoped(root, &control, &control.join(".env.secret")).is_none()
        );
    }
}

mod coverage {
    use super::*;
    use notify::event::CreateKind;
    use std::{
        fs,
        time::{SystemTime, UNIX_EPOCH},
    };

    #[test]
    fn overflow_and_notify_errors_report_coverage_loss() {
        let (tx, _rx) = sync_channel(1);
        let lost = AtomicBool::new(false);
        let control = Path::new("/project/control");
        let event = Event::new(EventKind::Create(CreateKind::File))
            .add_path(control.join("file"));
        enqueue(&tx, &lost, Ok(event.clone()), control);
        assert!(!lost.load(Ordering::Acquire));
        enqueue(&tx, &lost, Ok(event), control);
        assert!(lost.swap(false, Ordering::AcqRel));
        enqueue(&tx, &lost, Err(notify::Error::generic("lost")), control);
        assert!(lost.swap(false, Ordering::AcqRel));
        let rescan =
            Event::new(EventKind::Any).set_flag(notify::event::Flag::Rescan);
        enqueue(&tx, &lost, Ok(rescan), control);
        assert!(lost.load(Ordering::Acquire));
    }

    #[test]
    fn native_ignores_existing_runtime_history_writes() -> Result<()> {
        use std::io::Write;
        let dir = std::env::temp_dir().join(format!(
            "history-watch-{}-{}",
            std::process::id(),
            SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
        ));
        let control = dir.join("control");
        let history = dir.join(".anechoic_runtime/iwe_console/query_log");
        fs::create_dir_all(&control)?;
        fs::create_dir_all(&history)?;
        let dir = dir.canonicalize()?;
        let control = dir.join("control");
        let history = dir.join(".anechoic_runtime/iwe_console/query_log");
        let (tx, rx) = sync_channel(64);
        let _watcher = native::native_paths(&dir, &control, move |event| {
            if let Ok(event) = event {
                drop(tx.try_send(event));
            }
        })?;
        fs::write(control.join("ready.md"), "ready")?;
        loop {
            let event = rx.recv_timeout(Duration::from_secs(5))?;
            if event.paths.iter().any(|p| p == &control.join("ready.md")) {
                break;
            }
        }
        while rx.recv_timeout(Duration::from_millis(500)).is_ok() {}
        let path = history.join("duckdb-control.csv");
        fs::write(&path, "header\n")?;
        fs::OpenOptions::new()
            .append(true)
            .open(&path)?
            .write_all(b"query\n")?;
        fs::remove_file(&path)?;
        let mut events = Vec::new();
        while let Ok(event) = rx.recv_timeout(Duration::from_millis(500)) {
            events.push(event);
        }
        let outcome = batch(&dir, &control, events, false);
        assert_eq!(outcome["reconcile"], false, "{outcome}");
        assert_eq!(outcome["changes"], json!([]), "{outcome}");
        fs::write(control.join("AN-T-1.md"), "control")?;
        let event = rx.recv_timeout(Duration::from_secs(5))?;
        assert!(event.paths.iter().any(|p| p.starts_with(&control)));
        drop(_watcher);
        fs::remove_dir_all(dir)?;
        Ok(())
    }

    #[test]
    fn native_registrations_are_isolated() -> Result<()> {
        let dir = std::env::temp_dir().join(format!(
            "event-source-{}-{}",
            std::process::id(),
            SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
        ));
        fs::create_dir_all(&dir)?;
        let dir = dir.canonicalize()?;
        let a = dir.join("a");
        let b = dir.join("b");
        let ac = a.join("control");
        let bc = b.join("control");
        fs::create_dir_all(&ac)?;
        fs::create_dir_all(&bc)?;
        fs::create_dir_all(a.join("src"))?;
        fs::create_dir_all(a.join("node_modules"))?;
        let (atx, arx) = sync_channel(64);
        let (btx, brx) = sync_channel(64);
        let _aw = native::native_paths(&a, &ac, move |event| {
            if let Ok(event) = event {
                drop(atx.try_send(event));
            }
        })?;
        let _bw = native::native_paths(&b, &bc, move |event| {
            if let Ok(event) = event {
                drop(btx.try_send(event));
            }
        })?;
        fs::write(ac.join("AN-T-1.md"), "a")?;
        let deadline = std::time::Instant::now() + Duration::from_secs(5);
        loop {
            let event = arx.recv_timeout(
                deadline.saturating_duration_since(std::time::Instant::now()),
            )?;
            if event.paths.iter().any(|path| path.starts_with(&ac)) {
                break;
            }
        }
        assert!(brx.recv_timeout(Duration::from_millis(500)).is_err());
        fs::write(bc.join("AN-T-2.md"), "b")?;
        let deadline = std::time::Instant::now() + Duration::from_secs(5);
        loop {
            let event = brx.recv_timeout(
                deadline.saturating_duration_since(std::time::Instant::now()),
            )?;
            if event.paths.iter().any(|path| path.starts_with(&bc)) {
                break;
            }
        }
        let from = a.join("src/one.py");
        let to = a.join("src/two.py");
        fs::write(&from, "one")?;
        let deadline = std::time::Instant::now() + Duration::from_secs(5);
        loop {
            let event = arx.recv_timeout(
                deadline.saturating_duration_since(std::time::Instant::now()),
            )?;
            if event.paths.iter().any(|path| path == &from) {
                break;
            }
        }
        fs::rename(&from, &to)?;
        let deadline = std::time::Instant::now() + Duration::from_secs(5);
        loop {
            let event = arx.recv_timeout(
                deadline.saturating_duration_since(std::time::Instant::now()),
            )?;
            if event.paths.iter().any(|path| path == &to) {
                break;
            }
        }
        while let Ok(event) = brx.recv_timeout(Duration::from_millis(500)) {
            assert!(event.paths.iter().all(|path| !path.starts_with(&a)));
        }
        fs::remove_dir_all(dir)?;
        Ok(())
    }
}
