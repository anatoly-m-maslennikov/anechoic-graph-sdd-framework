//! Project-bound notifications for a host that owns reconciliation and dispatch.
#[path = "project_native.rs"]
mod native;
#[path = "poll/poll__shared.rs"]
mod poll;
#[path = "source_events.rs"]
mod source_events;
use source_events::batch_extra;
#[cfg(test)]
use source_events::batch;
#[cfg(test)]
use source_events::scoped;

use crate::Result;
use notify::{Event, Watcher};
use std::{
    io::{self, Write},
    os::unix::fs::MetadataExt,
    path::{Component, Path},
    collections::HashSet,
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
        mpsc::{SyncSender, TrySendError, sync_channel},
    },
    time::Duration,
};

const CAPACITY: usize = 64;

fn identity(path: &Path) -> io::Result<(u64, u64)> {
    let metadata = path.symlink_metadata()?;
    if !metadata.is_dir() {
        return Err(io::ErrorKind::InvalidInput.into());
    }
    Ok((metadata.dev(), metadata.ino()))
}

fn enqueue(
    tx: &SyncSender<Event>,
    lost: &AtomicBool,
    event: notify::Result<Event>,
    control: &Path,
) {
    match event {
        Ok(event) if !event.kind.is_access() => {
            if event.paths.iter().any(|path| {
                path == control
            }) {
                lost.store(true, Ordering::Release);
            }
            if event.need_rescan()
                || event.paths.is_empty()
                || event.paths.len() > 16
                || matches!(tx.try_send(event), Err(TrySendError::Full(_)))
            {
                lost.store(true, Ordering::Release);
            }
        }
        Err(_) => lost.store(true, Ordering::Release),
        _ => {}
    }
}

pub(crate) fn serve(root: &Path, control_relative: &Path, extra: Option<&Path>) -> Result<()> {
    if root.to_str().is_none()
        || !root.is_absolute()
        || root.canonicalize()? != root
        || control_relative.components().count() != 1
        || !control_relative
            .components()
            .all(|c| matches!(c, Component::Normal(_)))
    {
        return Err("event source requires an admitted Project root and relative control directory".into());
    }
    if let Some(extra) = extra {
        if !extra.is_absolute() || !extra.starts_with(root)
            || extra.components().any(|c| matches!(c, Component::ParentDir))
            || extra.canonicalize()? != extra {
            return Err("invalid extra source path".into());
        }
    }
    let control = root.join(control_relative);
    let root_id = identity(root)?;
    let mut control_id = Some(identity(&control)?);
    if cfg!(target_os = "macos")
        || std::env::var_os("ANECHOIC_RUNTIME_NAMESPACE").as_deref()
            == Some(std::ffi::OsStr::new("docker"))
    {
        return poll::serve(root, &control, root_id, extra);
    }
    let (tx, rx) = sync_channel::<Event>(CAPACITY);
    let lost = Arc::new(AtomicBool::new(false));
    let callback_lost = Arc::clone(&lost);
    let callback_control = control.clone();
    let handler =
        move |event| enqueue(&tx, &callback_lost, event, &callback_control);
    let mut watcher = notify::RecommendedWatcher::new(
        handler, notify::Config::default().with_follow_symlinks(false),
    )?;
    let mut watched = HashSet::new();
    native::sync(root, &control, extra, &mut watcher, &mut watched)?;
    if identity(&control)? != control_id.ok_or("missing control")? {
        return Err("control directory changed; restart event source".into());
    }
    let mut output = io::BufWriter::new(io::stdout().lock());
    // Registration precedes the initial reconciliation so changes cannot be missed.
    let mut initial = batch_extra(root, &control, extra, [], true);
    initial["coverage_lost"] = true.into();
    initial["watch_backend"] = "native".into();
    initial["coverage"] = true.into();
    serde_json::to_writer(&mut output, &initial)?;
    writeln!(output)?;
    output.flush()?;
    loop {
        let first = match rx.recv_timeout(Duration::from_millis(250)) {
            Ok(event) => Some(event),
            Err(std::sync::mpsc::RecvTimeoutError::Timeout) => None,
            Err(error) => return Err(error.into()),
        };
        if identity(root)? != root_id {
            return Err("Project root changed; restart event source".into());
        }
        let mut coverage = lost.swap(false, Ordering::AcqRel);
        if first.as_ref().is_some_and(|event| {
            event.paths.iter().any(|path| path == &control)
        }) {
            coverage = true;
        }
        let current = match identity(&control) {
            Ok(id) => Some(id),
            Err(error) if error.kind() == io::ErrorKind::NotFound => None,
            Err(error) => return Err(error.into()),
        };
        if coverage || current != control_id {
            control_id = current;
            coverage = true;
        }
        let events: Vec<_> = first.into_iter().chain(rx.try_iter()).take(CAPACITY).collect();
        // A hard-linked write can affect an otherwise unrelated source scope.
        if events.iter().any(|event| matches!(event.kind, notify::EventKind::Modify(_))
            && event.paths.iter().any(|path| match std::fs::symlink_metadata(path) {
                Ok(meta) => meta.is_file() && meta.nlink() > 1,
                Err(_) => true,
            })) {
            coverage = true;
        }
        if coverage {
            for path in watched.drain() {
                if let Err(error) = watcher.unwatch(&path) {
                    if !matches!(error.kind, notify::ErrorKind::WatchNotFound | notify::ErrorKind::PathNotFound) {
                        return Err(error.into());
                    }
                }
            }
        }
        if coverage || events.iter().any(|event| matches!(event.kind,
            notify::EventKind::Create(_) | notify::EventKind::Remove(_)
                | notify::EventKind::Modify(notify::event::ModifyKind::Name(_)))) {
            native::sync(root, &control, extra, &mut watcher, &mut watched)?;
            if let Some(id) = control_id {
                if identity(&control)? != id {
                    return Err("control directory changed; restart event source".into());
                }
            }
        }
        let mut value = batch_extra(
            root,
            &control,
            extra,
            events,
            coverage,
        );
        value["coverage_lost"] = coverage.into();
        value["watch_backend"] = "native".into();
        value["coverage"] = control_id.is_some().into();
        if value["reconcile"] == true
            || !value["changes"].as_array().is_none_or(Vec::is_empty)
        {
            serde_json::to_writer(&mut output, &value)?;
            writeln!(output)?;
            output.flush()?;
        }
    }
}

#[cfg(test)]
#[path = "watcher__tests/source_tests__shared.rs"]
mod tests;
