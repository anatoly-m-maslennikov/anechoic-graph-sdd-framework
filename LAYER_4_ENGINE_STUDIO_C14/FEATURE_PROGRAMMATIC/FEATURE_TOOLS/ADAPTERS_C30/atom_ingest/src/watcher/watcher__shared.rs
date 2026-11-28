#[path = "events.rs"]
mod events;
#[path = "registration.rs"]
mod registration;
#[path = "writes.rs"]
mod writes;

#[cfg(test)]
pub(crate) use events::needs_reconciliation;
#[cfg(not(test))]
use events::needs_reconciliation;

use std::{
    io::{self, Write},
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
        mpsc::{TrySendError, sync_channel},
    },
    time::Duration,
};

use duckdb::Connection;
use notify::{Event, RecursiveMode, Watcher};
use registration::{control_identity, native_watch};

use crate::{Result, capture::Capture};

const EVENT_CAPACITY: usize = 64;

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
    let mut writes = writes::Writes::default();
    loop {
        let first = match events.recv_timeout(Duration::from_millis(250)) {
            Ok(event) => Some(event),
            Err(std::sync::mpsc::RecvTimeoutError::Timeout) => None,
            Err(error) => return Err(error.into()),
        };
        capture.verify_root()?;
        if first.is_none() {
            writes.clear();
        }
        let mut paths = Vec::new();
        let mut rescan = false;
        for event in first
            .into_iter()
            .chain(events.try_iter())
            .take(EVENT_CAPACITY)
        {
            if !rescan {
                rescan = needs_reconciliation(capture, connection, &event)?;
                writes.observe(capture, &event);
            }
            paths.extend(event.paths);
        }
        let coverage_lost = lost.swap(false, Ordering::AcqRel);
        let queue_overflow = overflow.swap(false, Ordering::AcqRel);
        paths.sort_unstable();
        paths.dedup();
        if coverage_lost
            || queue_overflow
            || rescan
            || writes.requires_reconciliation(capture, &paths)
        {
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
            } else {
                writes.clear();
            }
            continue;
        }
        capture.changed(connection, &paths)?;
    }
}
