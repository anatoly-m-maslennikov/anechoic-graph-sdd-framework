use notify::{
    Config, EventHandler, RecommendedWatcher, RecursiveMode, Watcher,
};
use std::path::Path;

pub(super) fn native_paths(
    root: &Path,
    control: &Path,
    handler: impl EventHandler,
) -> notify::Result<RecommendedWatcher> {
    let mut watcher = RecommendedWatcher::new(
        handler,
        Config::default().with_follow_symlinks(false),
    )?;
    watcher.watch(root, RecursiveMode::NonRecursive)?;
    watcher.watch(control, RecursiveMode::Recursive)?;
    Ok(watcher)
}
