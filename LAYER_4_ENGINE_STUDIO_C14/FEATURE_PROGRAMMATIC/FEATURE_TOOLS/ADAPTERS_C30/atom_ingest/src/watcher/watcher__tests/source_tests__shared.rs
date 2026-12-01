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
            if event.paths.iter().any(|path| path == &from || path == &to) {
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
