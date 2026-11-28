#![forbid(unsafe_code)]

mod capture;
mod carrier;
mod manifest;
mod staging;

use std::{
    env, fs,
    io::{self, Write},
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
use notify::{Config, Event, EventKind, PollWatcher, RecursiveMode, Watcher};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

const EVENT_CAPACITY: usize = 64;

fn subscribe(
    watcher: &mut impl Watcher,
    capture: &Capture,
) -> notify::Result<()> {
    watcher.watch(&capture.root, RecursiveMode::NonRecursive)?;
    watcher.watch(&capture.control, RecursiveMode::Recursive)
}

fn watch(
    capture: &Capture,
    connection: &mut Connection,
    resume: bool,
) -> Result<()> {
    let (produce, events) = sync_channel::<Event>(EVENT_CAPACITY);
    let lost = Arc::new(AtomicBool::new(false));
    let callback_lost = Arc::clone(&lost);
    let handler = move |event: notify::Result<Event>| match event {
        Ok(event) if !event.kind.is_access() => {
            if event.need_rescan() || event.paths.len() > 16 {
                callback_lost.store(true, Ordering::Release);
            } else if let Err(TrySendError::Full(_)) = produce.try_send(event)
            {
                callback_lost.store(true, Ordering::Release);
            }
        }
        Err(_) => callback_lost.store(true, Ordering::Release),
        _ => {}
    };
    let native = notify::recommended_watcher(handler.clone()).and_then(
        |mut watcher| {
            subscribe(&mut watcher, capture)?;
            Ok(watcher)
        },
    );
    let (_native, _polling) = match native {
        Ok(watcher) => (Some(watcher), None),
        Err(error) => {
            eprintln!("native watch unavailable, using polling: {error}");
            let config = Config::default()
                .with_follow_symlinks(false)
                .with_poll_interval(Duration::from_millis(250));
            let mut watcher = PollWatcher::new(handler, config)?;
            subscribe(&mut watcher, capture)?;
            (None, Some(watcher))
        }
    };
    let count = if resume {
        capture.resume(connection)?
    } else {
        capture.startup(connection)?
    };
    println!("staged {count} carriers");
    io::stdout().flush()?;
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
            rescan |= needs_reconciliation(capture, &event);
            paths.extend(event.paths);
        }
        if lost.swap(false, Ordering::AcqRel) || rescan {
            if let Err(error) = capture.reconcile(connection) {
                if error.downcast_ref::<io::Error>().is_some_and(|error| {
                    error.kind() == io::ErrorKind::WouldBlock
                }) {
                    lost.store(true, Ordering::Release);
                } else {
                    return Err(error);
                }
            }
            continue;
        }
        paths.sort_unstable();
        paths.dedup();
        capture.changed(connection, &paths)?;
    }
}

fn needs_reconciliation(capture: &Capture, event: &Event) -> bool {
    let changes_path = matches!(
        event.kind,
        EventKind::Create(_)
            | EventKind::Remove(_)
            | EventKind::Modify(notify::event::ModifyKind::Name(_))
            | EventKind::Any
    );
    let folder_event = matches!(
        event.kind,
        EventKind::Create(notify::event::CreateKind::Folder)
            | EventKind::Remove(notify::event::RemoveKind::Folder)
    );
    changes_path
        && event.paths.iter().any(|path| {
            capture.control_path(path)
                && (folder_event
                    || path.is_dir()
                    || path.extension().is_none_or(|ext| ext != "md")
                        && !path.exists())
        })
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
    if parent.starts_with(root) {
        return Err(
            "output directory must be outside the watched Project".into()
        );
    }
    let directory = parent.join(name);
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
