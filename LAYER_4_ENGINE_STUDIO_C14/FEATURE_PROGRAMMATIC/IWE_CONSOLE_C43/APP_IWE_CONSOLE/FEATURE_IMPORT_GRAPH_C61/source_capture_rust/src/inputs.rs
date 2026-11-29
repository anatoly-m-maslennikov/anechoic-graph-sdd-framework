use std::{
    fs::File,
    io::{self, Read},
    os::unix::fs::MetadataExt,
    path::{Component, Path},
};

use rustix::fs::{Mode, OFlags, open, openat};

const MAX_SOURCE_BYTES: u64 = 4 * 1024 * 1024;
const DIRECTORY_FLAGS: OFlags = OFlags::RDONLY
    .union(OFlags::DIRECTORY)
    .union(OFlags::NOFOLLOW)
    .union(OFlags::NONBLOCK);

pub(super) fn open_root(path: &Path) -> io::Result<File> {
    Ok(File::from(open(path, DIRECTORY_FLAGS, Mode::empty())?))
}

fn identity(
    meta: &std::fs::Metadata,
) -> (u64, u64, u32, u64, i64, i64, i64, i64) {
    (
        meta.dev(),
        meta.ino(),
        meta.mode(),
        meta.size(),
        meta.mtime(),
        meta.mtime_nsec(),
        meta.ctime(),
        meta.ctime_nsec(),
    )
}

pub(super) fn read(root: &File, relative: &Path) -> io::Result<String> {
    let mut directory = None;
    let parent = relative.parent().ok_or(io::ErrorKind::InvalidInput)?;
    for part in parent.components() {
        let Component::Normal(part) = part else {
            return Err(io::ErrorKind::InvalidInput.into());
        };
        directory = Some(File::from(openat(
            directory.as_ref().unwrap_or(root),
            part,
            DIRECTORY_FLAGS,
            Mode::empty(),
        )?));
    }
    let name = relative.file_name().ok_or(io::ErrorKind::InvalidInput)?;
    let mut file = File::from(openat(
        directory.as_ref().unwrap_or(root),
        name,
        OFlags::RDONLY | OFlags::NOFOLLOW | OFlags::NONBLOCK,
        Mode::empty(),
    )?);
    let before = file.metadata()?;
    if !before.is_file() || before.len() > MAX_SOURCE_BYTES {
        return Err(io::ErrorKind::InvalidData.into());
    }
    let mut source = String::new();
    file.by_ref()
        .take(MAX_SOURCE_BYTES + 1)
        .read_to_string(&mut source)?;
    if source.len() as u64 > MAX_SOURCE_BYTES
        || identity(&before) != identity(&file.metadata()?)
    {
        return Err(io::ErrorKind::InvalidData.into());
    }
    Ok(source)
}
