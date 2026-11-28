use std::{io, os::unix::fs::MetadataExt};

use notify::{
    Config, EventHandler, RecommendedWatcher, RecursiveMode, Watcher,
};

use crate::capture::Capture;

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

pub(super) fn control_identity(capture: &Capture) -> io::Result<(u64, u64)> {
    let metadata = capture.control.symlink_metadata()?;
    if !metadata.is_dir() {
        return Err(io::ErrorKind::NotFound.into());
    }
    Ok((metadata.dev(), metadata.ino()))
}
