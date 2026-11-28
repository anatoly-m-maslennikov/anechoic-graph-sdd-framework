#[path = "events.rs"]
mod events;

#[cfg(test)]
pub(crate) use events::needs_reconciliation;
#[cfg(not(test))]
use events::needs_reconciliation;

use std::{
    io::{self, Write},
    os::unix::fs::MetadataExt,
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
        mpsc::{TrySendError, sync_channel},
    },
    time::Duration,
};

use duckdb::Connection;
use notify::{
    Event, EventHandler, RecommendedWatcher, RecursiveMode, Watcher,
};

use crate::{Result, capture::Capture};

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

pub(crate) fn watch(
    capture: &Capture,
    connection: &mut Connection,
    resume: bool,
) -> Result<()> {
    let (produce, events) = sync_channel::<Event>(EVENT_CAPACITY);
    let lost = Arc::new(AtomicBool::new(false));
    let callback_lost = Arc::clone(&lost);
    let overflow = Arc::new(AtomicBool::new(false));
    let callback_overflow = Arc::clone(&overflow);
    let control = capture.control.clone();
    let handler = move |event: notify::Result<Event>| match event {
        Ok(event) if !event.kind.is_access() => {
            if event.need_rescan() || events::control_moved(&control, &event) {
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
        capture.verify_root()?;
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
