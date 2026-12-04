use super::super::source_events::scoped_extra;
use super::{changed_directory, identity};
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, HashMap},
    io,
    os::unix::fs::MetadataExt,
    path::Path,
};
use walkdir::WalkDir;

#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Entry {
    id: (u64, u64),
    version: (u64, i64, i64, i64, i64),
    directory: bool,
}
type Snapshot = BTreeMap<String, Entry>;

#[cfg(test)]
pub(super) fn scan(
    root: &Path,
    control: &Path,
) -> io::Result<((u64, u64), Snapshot)> {
    scan_extra(root, control, None)
}

pub(super) fn scan_extra(
    root: &Path,
    control: &Path,
    extra: Option<&Path>,
) -> io::Result<((u64, u64), Snapshot)> {
    let control_id = identity(control)?;
    let mut result = Snapshot::new();
    let entries = WalkDir::new(root)
        .follow_links(false)
        .into_iter()
        .filter_entry(|entry| {
            entry.path() == root
                || extra.is_some_and(|p| p.starts_with(entry.path()))
                || entry.path().to_str().is_none()
                || scoped_extra(root, control, entry.path(), extra).is_some()
        });
    for entry in entries {
        let entry = entry.map_err(io::Error::other)?;
        let path = entry.path();
        if path == root
            || (extra.is_some_and(|p| p != path && p.starts_with(path))
                && scoped_extra(root, control, path, extra).is_none())
        {
            continue;
        }
        let Some(relative) = scoped_extra(root, control, path, extra) else {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "non-UTF-8 source path",
            ));
        };
        let meta = entry.metadata().map_err(io::Error::other)?;
        if meta.file_type().is_symlink() {
            continue;
        }
        result.insert(
            relative,
            Entry {
                id: (meta.dev(), meta.ino()),
                version: (
                    meta.len(),
                    meta.mtime(),
                    meta.mtime_nsec(),
                    meta.ctime(),
                    meta.ctime_nsec(),
                ),
                directory: meta.is_dir(),
            },
        );
    }
    for (path, entry) in &result {
        if entry.directory {
            let observed = identity(&root.join(path))?;
            if observed != entry.id {
                return Err(changed_directory(path, entry.id, observed));
            }
        }
    }
    if identity(control)? != control_id {
        return Err(io::Error::new(
            io::ErrorKind::WouldBlock,
            "control directory changed during scan",
        ));
    }
    Ok((control_id, result))
}

pub(super) fn changes(old: &Snapshot, new: &Snapshot) -> (Vec<Value>, bool) {
    let mut removed: BTreeMap<_, _> = old
        .iter()
        .filter(|(path, _)| !new.contains_key(*path))
        .map(|(path, entry)| (path.clone(), entry))
        .collect();
    let mut added: BTreeMap<_, _> = new
        .iter()
        .filter(|(path, _)| !old.contains_key(*path))
        .map(|(path, entry)| (path.clone(), entry))
        .collect();
    if removed.len() + added.len() > 128 {
        return (Vec::new(), true);
    }
    let mut old_ids: HashMap<_, Vec<_>> = HashMap::new();
    let mut new_ids: HashMap<_, Vec<_>> = HashMap::new();
    // Count all paths, including unchanged hard links, before claiming a pair.
    for (path, entry) in old {
        old_ids.entry(entry.id).or_default().push(path);
    }
    for (path, entry) in new {
        new_ids.entry(entry.id).or_default().push(path);
    }
    let mut events = Vec::new();
    let mut ambiguous = false;
    for (path, entry) in &removed {
        if let Some(to) = new_ids.get(&entry.id)
            && (old_ids[&entry.id].len() != 1
                || to.len() != 1
                || added
                    .get(to[0])
                    .is_some_and(|next| next.directory != entry.directory))
        {
            ambiguous = true;
        }
        if let (Some(from), Some(to)) =
            (old_ids.get(&entry.id), new_ids.get(&entry.id))
            && from.len() == 1
            && to.len() == 1
            && added.contains_key(to[0])
            && new[to[0]].directory == entry.directory
        {
            events
                .push(json!({"kind": "rename_both", "paths": [path, to[0]]}));
        }
    }
    for event in &events {
        if let (Some(from), Some(to)) =
            (event["paths"][0].as_str(), event["paths"][1].as_str())
        {
            removed.remove(from);
            added.remove(to);
        }
    }
    if events.len() + removed.len() + added.len() > 64 {
        return (Vec::new(), true);
    }
    ambiguous |= added.values().any(|entry| new_ids[&entry.id].len() > 1);
    events.extend(
        removed
            .keys()
            .map(|path| json!({"kind":"remove", "paths":[path]})),
    );
    events.extend(
        added
            .keys()
            .map(|path| json!({"kind":"create", "paths":[path]})),
    );
    for (path, entry) in new {
        if let Some(prior) = old.get(path)
            && (prior.directory != entry.directory
                || (entry.directory && prior.id != entry.id))
        {
            ambiguous = true;
        }
        if old.get(path).is_some_and(|prior| prior != entry)
            && !entry.directory
        {
            ambiguous |= old
                .get(path)
                .is_some_and(|prior| old_ids[&prior.id].len() > 1)
                || new_ids[&entry.id].len() > 1;
            events.push(json!({"kind":"modify", "paths":[path]}));
            if events.len() > 64 {
                return (Vec::new(), true);
            }
        }
    }
    (events, ambiguous)
}

#[cfg(test)]
#[path = "snapshot__tests/snapshot_tests__shared.rs"]
mod tests;
