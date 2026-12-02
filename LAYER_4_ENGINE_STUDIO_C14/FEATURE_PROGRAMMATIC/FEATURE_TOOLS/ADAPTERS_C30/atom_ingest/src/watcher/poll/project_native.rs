use super::source_events::scoped_extra;
use notify::{RecommendedWatcher, RecursiveMode, Watcher};
#[cfg(test)]
use notify::{Config, EventHandler};
use std::{
    collections::HashSet,
    path::{Path, PathBuf},
};
use walkdir::WalkDir;

#[cfg(test)]
pub(super) fn native_paths(
    root: &Path,
    control: &Path,
    handler: impl EventHandler,
) -> notify::Result<RecommendedWatcher> {
    let mut watcher = RecommendedWatcher::new(
        handler,
        Config::default().with_follow_symlinks(false),
    )?;
    let mut watched = HashSet::new();
    sync(root, control, None, &mut watcher, &mut watched)?;
    Ok(watcher)
}

pub(super) fn sync(
    root: &Path,
    control: &Path,
    extra: Option<&Path>,
    watcher: &mut RecommendedWatcher,
    watched: &mut HashSet<PathBuf>,
) -> notify::Result<()> {
    let mut next = HashSet::new();
    let entries = WalkDir::new(root)
        .follow_links(false)
        .into_iter()
        .filter_entry(|entry| {
            entry.path() == root
                || extra.is_some_and(|p| p.starts_with(entry.path()))
                || scoped_extra(root, control, entry.path(), extra).is_some()
        });
    for entry in entries {
        let entry =
            entry.map_err(|e| notify::Error::generic(&e.to_string()))?;
        if entry.file_type().is_dir() {
            next.insert(entry.path().to_path_buf());
        }
    }
    for path in next.difference(watched) {
        watcher.watch(path, RecursiveMode::NonRecursive)?;
    }
    for path in watched.difference(&next) {
        if let Err(error) = watcher.unwatch(path) {
            if !matches!(
                error.kind,
                notify::ErrorKind::WatchNotFound
                    | notify::ErrorKind::PathNotFound
            ) {
                return Err(error);
            }
        }
    }
    *watched = next;
    Ok(())
}

pub(super) fn refresh(
    root: &Path,
    control: &Path,
    extra: Option<&Path>,
    events: &[notify::Event],
    coverage: &mut bool,
    control_id: Option<(u64, u64)>,
    watcher: &mut RecommendedWatcher,
    watched: &mut HashSet<PathBuf>,
) -> crate::Result<()> {
    use std::os::unix::fs::MetadataExt;
    if events.iter().any(|event| {
        matches!(event.kind, notify::EventKind::Modify(_))
            && event.paths.iter().any(|path| {
                match std::fs::symlink_metadata(path) {
                    Ok(meta) => meta.is_file() && meta.nlink() > 1,
                    Err(_) => true,
                }
            })
    }) {
        *coverage = true;
    }
    if *coverage {
        for path in watched.drain() {
            if let Err(error) = watcher.unwatch(&path) {
                if !matches!(
                    error.kind,
                    notify::ErrorKind::WatchNotFound
                        | notify::ErrorKind::PathNotFound
                ) {
                    return Err(error.into());
                }
            }
        }
    }
    if *coverage
        || events.iter().any(|event| {
            matches!(
                event.kind,
                notify::EventKind::Create(_)
                    | notify::EventKind::Remove(_)
                    | notify::EventKind::Modify(
                        notify::event::ModifyKind::Name(_)
                    )
            )
        })
    {
        sync(root, control, extra, watcher, watched)?;
        if let Some(id) = control_id {
            if super::identity(control)? != id {
                return Err(
                    "control directory changed; restart event source".into()
                );
            }
        }
    }
    Ok(())
}
