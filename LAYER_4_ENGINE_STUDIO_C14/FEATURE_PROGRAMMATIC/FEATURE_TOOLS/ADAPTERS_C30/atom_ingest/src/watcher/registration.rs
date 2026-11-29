use std::io;

use duckdb::Connection;

use notify::{
    Config, EventHandler, RecommendedWatcher, RecursiveMode, Watcher,
};

use crate::{Result, capture::Capture};

pub(super) fn native_watch(
    capture: &Capture,
    handler: impl EventHandler,
) -> notify::Result<RecommendedWatcher> {
    let mut watcher = RecommendedWatcher::new(
        handler,
        Config::default().with_follow_symlinks(false),
    )?;
    watcher.watch(&capture.root, RecursiveMode::NonRecursive)?;
    watcher.watch(&capture.control, RecursiveMode::Recursive)?;
    Ok(watcher)
}

pub(super) fn reconcile(
    capture: &Capture,
    connection: &mut Connection,
    watcher: &mut RecommendedWatcher,
    watched: &mut Option<(u64, u64)>,
    coverage_lost: bool,
) -> Result<()> {
    capture.verify_root()?;
    let current = match capture.control_identity() {
        Ok(current) => current,
        Err(error) if error.kind() == io::ErrorKind::NotFound => {
            let had_watch = watched.is_some();
            clear_watch(capture, watcher, watched)?;
            let removed = capture.withdraw(connection)?;
            if had_watch || removed > 0 {
                eprintln!(
                    "control directory unavailable; withdrew {removed} staged rows"
                );
            }
            return Ok(());
        }
        Err(error) => return Err(error.into()),
    };
    if coverage_lost || Some(current) != *watched {
        clear_watch(capture, watcher, watched)?;
        watcher.watch(&capture.control, RecursiveMode::Recursive)?;
        *watched = Some(current);
        if capture.control_identity()? != current {
            return Err(io::Error::from(io::ErrorKind::WouldBlock).into());
        }
    }
    capture.reconcile(connection)?;
    Ok(())
}

fn clear_watch(
    capture: &Capture,
    watcher: &mut RecommendedWatcher,
    watched: &mut Option<(u64, u64)>,
) -> notify::Result<()> {
    if watched.is_none() {
        return Ok(());
    }
    match watcher.unwatch(&capture.control) {
        Ok(()) => {}
        Err(error)
            if matches!(
                error.kind,
                notify::ErrorKind::WatchNotFound
                    | notify::ErrorKind::PathNotFound
            ) => {}
        Err(error) => return Err(error),
    }
    *watched = None;
    Ok(())
}
