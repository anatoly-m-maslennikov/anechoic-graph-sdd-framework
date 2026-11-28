mod capture;
mod carrier;
mod framing;
mod manifest;
mod staging;
mod yaml_scalar;

use std::{
    env, fs,
    io::{self, Write},
    os::unix::fs::MetadataExt,
    path::{Path, PathBuf},
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
        mpsc::{TrySendError, sync_channel},
    },
    time::Duration,
};

use capture::Capture;
use duckdb::Connection;
use notify::{
    Event, EventHandler, EventKind, RecommendedWatcher, RecursiveMode,
    Watcher,
    event::{CreateKind, ModifyKind, RemoveKind},
};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

const EVENT_CAPACITY: usize = 64;

fn native_watch(
    capture: &Capture,
    handler: impl EventHandler,
) -> notify::Result<RecommendedWatcher> {
    let mut watcher = notify::recommended_watcher(handler)?;
    watcher.watch(&capture.root, RecursiveMode::NonRecursive)?;
    watcher.watch(&capture.control, RecursiveMode::Recursive)?;
    Ok(watcher)
}

fn control_identity(capture: &Capture) -> io::Result<(u64, u64)> {
    let metadata = capture.control.symlink_metadata()?;
    if !metadata.is_dir() {
        return Err(io::ErrorKind::NotFound.into());
    }
    Ok((metadata.dev(), metadata.ino()))
}

fn retry_reconcile(error: &(dyn std::error::Error + 'static)) -> bool {
    let notify = error.downcast_ref::<notify::Error>();
    notify.is_some_and(|error| {
        matches!(error.kind, notify::ErrorKind::PathNotFound)
    }) || error
        .downcast_ref::<io::Error>()
        .or_else(|| error.downcast_ref::<walkdir::Error>()?.io_error())
        .or_else(|| match &notify?.kind {
            notify::ErrorKind::Io(error) => Some(error),
            _ => None,
        })
        .is_some_and(|error| {
            matches!(
                error.kind(),
                io::ErrorKind::WouldBlock | io::ErrorKind::NotFound
            )
        })
}

fn watch(
    capture: &Capture,
    connection: &mut Connection,
    resume: bool,
) -> Result<()> {
    let (produce, events) = sync_channel::<Event>(EVENT_CAPACITY);
    let lost = Arc::new(AtomicBool::new(false));
    let callback_lost = Arc::clone(&lost);
    let overflow = Arc::new(AtomicBool::new(false));
    let callback_overflow = Arc::clone(&overflow);
    let handler = move |event: notify::Result<Event>| match event {
        Ok(event) if !event.kind.is_access() => {
            if event.need_rescan() {
                callback_lost.store(true, Ordering::Release);
            } else if event.paths.len() > 16
                || matches!(
                    produce.try_send(event),
                    Err(TrySendError::Full(_))
                )
            {
                callback_overflow.store(true, Ordering::Release);
            }
        }
        Err(_) => callback_lost.store(true, Ordering::Release),
        _ => {}
    };
    let mut watched = Some(control_identity(capture)?);
    let native = native_watch(capture, handler);
    let count = if resume {
        capture.resume(connection)?
    } else {
        capture.startup(connection)?
    };
    println!("staged {count} carriers");
    io::stdout().flush()?;
    let mut watcher = native.map_err(|error| {
        format!("startup staging complete; native watch unavailable: {error}")
    })?;
    if control_identity(capture).ok() != watched {
        lost.store(true, Ordering::Release);
    }
    loop {
        let first = match events.recv_timeout(Duration::from_millis(250)) {
            Ok(event) => Some(event),
            Err(std::sync::mpsc::RecvTimeoutError::Timeout) => None,
            Err(error) => return Err(error.into()),
        };
        let mut paths = Vec::new();
        let mut rescan = false;
        for event in first
            .into_iter()
            .chain(events.try_iter())
            .take(EVENT_CAPACITY)
        {
            if !rescan {
                rescan = needs_reconciliation(capture, connection, &event)?;
            }
            paths.extend(event.paths);
        }
        let coverage_lost = lost.swap(false, Ordering::AcqRel);
        let queue_overflow = overflow.swap(false, Ordering::AcqRel);
        if coverage_lost || queue_overflow || rescan {
            let recovered = (|| -> Result<u64> {
                capture.verify_root()?;
                let current = control_identity(capture)?;
                if coverage_lost || Some(current) != watched {
                    if watched.is_some() {
                        match watcher.unwatch(&capture.control) {
                            Ok(()) => {}
                            Err(error)
                                if matches!(
                                    error.kind,
                                    notify::ErrorKind::WatchNotFound
                                        | notify::ErrorKind::PathNotFound
                                ) => {}
                            Err(error) => return Err(error.into()),
                        }
                        watched = None;
                    }
                    watcher
                        .watch(&capture.control, RecursiveMode::Recursive)?;
                    watched = Some(current);
                    if control_identity(capture)? != current {
                        return Err(io::Error::from(
                            io::ErrorKind::WouldBlock,
                        )
                        .into());
                    }
                }
                capture.reconcile(connection)
            })();
            if let Err(error) = recovered {
                if !retry_reconcile(error.as_ref()) {
                    return Err(error);
                }
                if coverage_lost || watched.is_none() {
                    lost.store(true, Ordering::Release);
                } else {
                    overflow.store(true, Ordering::Release);
                }
            }
            continue;
        }
        paths.sort_unstable();
        paths.dedup();
        capture.changed(connection, &paths)?;
    }
}

fn needs_reconciliation(
    capture: &Capture,
    connection: &Connection,
    event: &Event,
) -> Result<bool> {
    if !matches!(
        event.kind,
        EventKind::Create(_)
            | EventKind::Remove(_)
            | EventKind::Modify(ModifyKind::Name(_))
            | EventKind::Any
    ) {
        return Ok(false);
    }
    let file_event = matches!(
        event.kind,
        EventKind::Create(CreateKind::File)
            | EventKind::Remove(RemoveKind::File)
    );
    let folder_event = matches!(
        event.kind,
        EventKind::Create(CreateKind::Folder)
            | EventKind::Remove(RemoveKind::Folder)
    );
    if event.paths.contains(&capture.root) {
        return Ok(true);
    }
    for path in event.paths.iter().filter(|path| capture.control_path(path)) {
        if path == &capture.control {
            return Ok(true);
        }
        if file_event {
            continue;
        }
        if folder_event
            || path.symlink_metadata().is_ok_and(|data| data.is_dir())
        {
            return Ok(true);
        }
        if let Ok(relative) = capture.relative(path)
            && staging::has_descendants(connection, relative)?
        {
            return Ok(true);
        }
    }
    Ok(false)
}

fn output(root: &Path, requested: &Path, resume: bool) -> Result<PathBuf> {
    let name = requested
        .file_name()
        .ok_or("output directory needs a name")?;
    let parent = requested
        .parent()
        .filter(|path| !path.as_os_str().is_empty())
        .unwrap_or_else(|| Path::new("."))
        .canonicalize()?;
    let directory = parent.join(name);
    if directory.starts_with(root) {
        return Err(
            "output directory must be outside the watched Project".into()
        );
    }
    let database = directory.join("capture.duckdb");
    if resume {
        if !directory.symlink_metadata()?.is_dir()
            || !database.symlink_metadata()?.is_file()
        {
            return Err("resume requires an existing staging database".into());
        }
    } else {
        fs::create_dir(&directory)?;
    }
    Ok(database)
}

fn main() -> Result<()> {
    let usage = concat!(
        "usage: anechoic-atom-ingest ",
        "PROJECT MANIFEST OUTPUT_DIR [--watch] [--skip-archives] [--resume]",
    );
    let mut arguments = env::args_os().skip(1);
    let root = PathBuf::from(arguments.next().ok_or(usage)?);
    let manifest = PathBuf::from(arguments.next().ok_or(usage)?);
    let destination = PathBuf::from(arguments.next().ok_or(usage)?);
    let mut follow = false;
    let mut load_archives = true;
    let mut resume = false;
    for flag in arguments {
        if flag == "--watch" && !follow {
            follow = true;
        } else if flag == "--skip-archives" && load_archives {
            load_archives = false;
        } else if flag == "--resume" && !resume {
            resume = true;
        } else {
            return Err(usage.into());
        }
    }
    let capture = Capture::new(&root, &manifest, load_archives)?;
    let mut connection =
        Connection::open(output(&capture.root, &destination, resume)?)?;
    let engine: String =
        connection.query_row("SELECT version()", [], |row| row.get(0))?;
    if engine.trim_start_matches('v') != "2.0.0" {
        return Err(format!("expected DuckDB 2.0.0, found {engine}").into());
    }
    if !resume {
        staging::initialize(&connection, &capture.binding)?;
    }
    if follow {
        watch(&capture, &mut connection, resume)?;
    } else if resume {
        println!("staged {} carriers", capture.resume(&mut connection)?);
    } else {
        println!("staged {} carriers", capture.startup(&mut connection)?);
    }
    Ok(())
}
