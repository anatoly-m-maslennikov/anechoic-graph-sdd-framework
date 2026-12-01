//! Serve C30-selected carrier paths without walking the Project again.

use std::{
    fs::File,
    io::{self, BufRead, Write},
    os::unix::fs::MetadataExt,
    path::{Component, Path},
};

use rustix::fs::{Mode, OFlags, open};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};

use crate::{Result, carrier, limits};

use super::{MAX_FILE_BYTES, protected, read_from};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Batch {
    paths: Vec<String>,
    file_limit: usize,
    remaining: usize,
    parse: bool,
}

#[derive(Serialize)]
struct Row<'a> {
    path: &'a str,
    file_version: Option<&'a str>,
    source_sha256: Option<String>,
    source_bytes: usize,
    source_lines: usize,
    metadata: Option<Value>,
    body: Option<&'a str>,
    error: Option<&'static str>,
    errno: Option<i32>,
}

impl<'a> Row<'a> {
    fn new(path: &'a str) -> Self {
        Self {
            path,
            file_version: None,
            source_sha256: None,
            source_bytes: 0,
            source_lines: 0,
            metadata: None,
            body: None,
            error: None,
            errno: None,
        }
    }
}

fn verify_root(path: &Path, handle: &File) -> Result<()> {
    let initial = handle.metadata()?;
    let current = path.symlink_metadata()?;
    if !current.is_dir()
        || (initial.dev(), initial.ino()) != (current.dev(), current.ino())
    {
        return Err("Project root changed during Studio capture".into());
    }
    Ok(())
}

pub(crate) fn serve_studio(root: &Path) -> Result<()> {
    if !root.is_absolute() || root.canonicalize()? != root || protected(root) {
        return Err("Studio capture requires the admitted Project root".into());
    }
    let handle = File::from(open(
        root,
        OFlags::RDONLY | OFlags::DIRECTORY | OFlags::NOFOLLOW,
        Mode::empty(),
    )?);
    let mut output = io::BufWriter::new(io::stdout().lock());
    write_line(
        &mut output,
        &json!({
            "protocol": 1,
            "batch_rows": limits::BATCH_ROWS,
        }),
    )?;
    output.flush()?;

    for line in io::stdin().lock().lines() {
        let batch: Batch = serde_json::from_str(&line?)?;
        if batch.paths.is_empty() || batch.paths.len() > limits::BATCH_ROWS {
            return Err("Invalid Studio capture batch size".into());
        }
        verify_root(root, &handle)?;
        process_batch(&handle, batch, &mut output)?;
        verify_root(root, &handle)?;
        write_line(&mut output, &json!({"complete": true}))?;
        output.flush()?;
    }
    Ok(())
}

fn process_batch(
    handle: &File,
    batch: Batch,
    output: &mut impl Write,
) -> Result<()> {
    let file_limit = batch
        .file_limit
        .min(MAX_FILE_BYTES)
        .min(limits::BATCH_BYTES);
    let mut remaining = batch.remaining;
    for name in &batch.paths {
        let path = Path::new(name);
        if path.as_os_str().is_empty()
            || protected(path)
            || !path
                .components()
                .all(|part| matches!(part, Component::Normal(_)))
        {
            return Err("Invalid Studio carrier path".into());
        }
        let limit = file_limit.min(remaining);
        match read_from(handle, path, |_| limit) {
            Ok((raw, version)) => {
                remaining -= raw.len();
                let mut row = Row::new(name);
                row.file_version = Some(&version);
                row.source_bytes = raw.len();
                row.source_sha256 =
                    Some(format!("{:x}", Sha256::digest(&raw)));
                if batch.parse {
                    row.source_lines = source_lines(&raw);
                    match carrier::source(&raw) {
                        Ok((body, metadata)) => {
                            row.body = Some(body);
                            row.metadata = Some(metadata);
                        }
                        Err(issue) => row.error = Some(issue),
                    }
                }
                write_line(output, &row)?;
            }
            Err(error) => {
                let mut row = Row::new(name);
                row.errno = error.raw_os_error();
                row.error = Some(match error.kind() {
                    io::ErrorKind::InvalidData if remaining < file_limit => {
                        "max_total_read_bytes"
                    }
                    io::ErrorKind::InvalidData => "max_file_bytes",
                    io::ErrorKind::WouldBlock => "source_changed",
                    io::ErrorKind::NotFound => "missing",
                    _ => "read_error",
                });
                write_line(output, &row)?;
            }
        }
    }
    Ok(())
}

fn write_line(output: &mut impl Write, value: &impl Serialize) -> Result<()> {
    serde_json::to_writer(&mut *output, value)?;
    output.write_all(b"\n")?;
    Ok(())
}

fn source_lines(raw: &[u8]) -> usize {
    raw.iter()
        .enumerate()
        .filter(|&(index, byte)| {
            *byte == b'\n'
                || (*byte == b'\r' && raw.get(index + 1) != Some(&b'\n'))
        })
        .count()
        + usize::from(
            raw.last()
                .is_some_and(|byte| !matches!(byte, b'\r' | b'\n')),
        )
}
