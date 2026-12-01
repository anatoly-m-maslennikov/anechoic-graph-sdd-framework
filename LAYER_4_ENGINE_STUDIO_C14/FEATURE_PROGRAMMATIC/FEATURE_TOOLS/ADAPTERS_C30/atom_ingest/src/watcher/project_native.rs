use notify::{Config, EventHandler, RecommendedWatcher, RecursiveMode, Watcher};
use std::{collections::HashSet, path::{Path, PathBuf}};
use walkdir::WalkDir;
use super::source_events::scoped_extra;

pub(super) fn native_paths(
    root: &Path, control: &Path, handler: impl EventHandler,
) -> notify::Result<RecommendedWatcher> {
    let mut watcher = RecommendedWatcher::new(
        handler, Config::default().with_follow_symlinks(false),
    )?;
    let mut watched = HashSet::new();
    sync(root, control, None, &mut watcher, &mut watched)?;
    Ok(watcher)
}

pub(super) fn sync(
    root: &Path, control: &Path, extra: Option<&Path>,
    watcher: &mut RecommendedWatcher, watched: &mut HashSet<PathBuf>,
) -> notify::Result<()> {
    let mut next = HashSet::new();
    let entries = WalkDir::new(root).follow_links(false).into_iter().filter_entry(|entry| {
        entry.path() == root || extra.is_some_and(|p| p.starts_with(entry.path()))
            || scoped_extra(root, control, entry.path(), extra).is_some()
    });
    for entry in entries {
        let entry = entry.map_err(|e| notify::Error::generic(&e.to_string()))?;
        if entry.file_type().is_dir() {
            next.insert(entry.path().to_path_buf());
        }
    }
    for path in next.difference(watched) {
        watcher.watch(path, RecursiveMode::NonRecursive)?;
    }
    for path in watched.difference(&next) {
        if let Err(error) = watcher.unwatch(path) {
            if !matches!(error.kind, notify::ErrorKind::WatchNotFound | notify::ErrorKind::PathNotFound) {
                return Err(error);
            }
        }
    }
    *watched = next;
    Ok(())
}
