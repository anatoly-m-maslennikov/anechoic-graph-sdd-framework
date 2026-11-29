use std::{
    fs::File,
    io::{self, Read},
    path::{Component, Path},
};

use rustix::fs::{
    AtFlags, FileType, Mode, OFlags, Stat, fstat, openat, statat,
};

pub(super) fn open_directory(
    root: &File,
    path: &Path,
) -> io::Result<Option<File>> {
    let mut directory = None;
    for part in path.components() {
        let Component::Normal(name) = part else {
            return Err(io::ErrorKind::InvalidInput.into());
        };
        let parent = directory.as_ref().unwrap_or(root);
        directory = Some(File::from(openat(
            parent,
            name,
            OFlags::RDONLY
                | OFlags::NOFOLLOW
                | OFlags::NONBLOCK
                | OFlags::DIRECTORY,
            Mode::empty(),
        )?));
    }
    Ok(directory)
}

pub(super) fn read_from(
    root: &File,
    path: &Path,
    limit: impl FnOnce(usize) -> usize,
) -> io::Result<(Vec<u8>, String)> {
    let parent = path.parent().ok_or(io::ErrorKind::InvalidInput)?;
    let directory = match open_directory(root, parent) {
        Err(error)
            if error.kind() == io::ErrorKind::NotADirectory
                || error.raw_os_error()
                    == Some(rustix::io::Errno::LOOP.raw_os_error()) =>
        {
            return Err(io::ErrorKind::NotFound.into());
        }
        result => result?,
    };
    let parent = directory.as_ref().unwrap_or(root);
    let name = path.file_name().ok_or(io::ErrorKind::InvalidInput)?;
    let info = statat(parent, name, AtFlags::SYMLINK_NOFOLLOW)?;
    if FileType::from_raw_mode(info.st_mode) != FileType::RegularFile {
        return Err(io::ErrorKind::NotFound.into());
    }
    read_file(parent, path, limit)
}

pub(super) fn read_file(
    parent: &File,
    path: &Path,
    limit: impl FnOnce(usize) -> usize,
) -> io::Result<(Vec<u8>, String)> {
    let name = path.file_name().ok_or(io::ErrorKind::InvalidInput)?;
    let flags = OFlags::RDONLY | OFlags::NOFOLLOW | OFlags::NONBLOCK;
    let mut file =
        File::from(match openat(parent, name, flags, Mode::empty()) {
            Err(rustix::io::Errno::LOOP) => {
                return Err(io::ErrorKind::NotFound.into());
            }
            result => result?,
        });
    let metadata = fstat(&file)?;
    if FileType::from_raw_mode(metadata.st_mode) != FileType::RegularFile {
        return Err(io::ErrorKind::NotFound.into());
    }
    let version = file_version(&metadata);
    let source_version = version_text(version);
    let limit = limit(source_version.len()) as u64;
    let size = u64::try_from(metadata.st_size)
        .map_err(|_| io::ErrorKind::InvalidData)?;
    if size > limit {
        return Err(io::ErrorKind::InvalidData.into());
    }
    let mut raw = Vec::with_capacity(size as usize);
    file.by_ref().take(limit + 1).read_to_end(&mut raw)?;
    if raw.len() as u64 > limit {
        return Err(io::ErrorKind::InvalidData.into());
    }
    if version != file_version(&fstat(&file)?) {
        return Err(io::ErrorKind::WouldBlock.into());
    }
    Ok((raw, source_version))
}

pub(super) fn file_version(info: &Stat) -> [i128; 7] {
    [
        i128::from(info.st_dev),
        i128::from(info.st_ino),
        i128::from(info.st_size),
        i128::from(info.st_mtime),
        i128::from(info.st_mtime_nsec),
        i128::from(info.st_ctime),
        i128::from(info.st_ctime_nsec),
    ]
}

pub(super) fn version_text(
    [device, inode, size, mtime, mtime_ns, ctime, ctime_ns]: [i128; 7],
) -> String {
    format!("{device}:{inode}:{size}:{mtime}:{mtime_ns}:{ctime}:{ctime_ns}")
}
