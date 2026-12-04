//! Metadata polling for host and bind-mount filesystems.
#[path = "snapshot.rs"]
mod snapshot;
use super::identity;
use crate::Result;
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{
    io::{self, Read, Write},
    path::Path,
    thread,
    time::Duration,
};

fn changed_directory(
    path: &str,
    previous: (u64, u64),
    observed: (u64, u64),
) -> io::Error {
    io::Error::new(
        io::ErrorKind::WouldBlock,
        format!(
            "source directory changed during scan: path_sha256={:x} previous={}:{} observed={}:{}",
            Sha256::digest(path.as_bytes()),
            previous.0,
            previous.1,
            observed.0,
            observed.1
        ),
    )
}

pub(super) fn serve(
    root: &Path,
    control: &Path,
    root_id: (u64, u64),
    extra: Option<&Path>,
    mut startup_fence: bool,
) -> Result<()> {
    let mut output = io::BufWriter::new(io::stdout().lock());
    let mut previous = None;
    let mut first_after_fence = startup_fence;
    loop {
        if identity(root)? != root_id {
            return Err("Project root changed; restart event source".into());
        }
        match snapshot::scan_extra(root, control, extra) {
            Ok((control_id, current)) => {
                if identity(root)? != root_id {
                    return Err(
                        "Project root changed; restart event source".into()
                    );
                }
                if startup_fence {
                    previous = Some((control_id, current));
                    io::stdin().read_exact(&mut [0])?;
                    startup_fence = false;
                    continue;
                }
                let mut lost = previous
                    .as_ref()
                    .is_none_or(|(old_id, _)| *old_id != control_id);
                let (changes, reconcile) = match previous.as_ref() {
                    Some((old_id, old)) if *old_id == control_id => {
                        snapshot::changes(old, &current)
                    }
                    None => (Vec::new(), true),
                    Some(_) => (Vec::new(), true),
                };
                let reconcile = reconcile || first_after_fence;
                first_after_fence = false;
                lost |= reconcile;
                if reconcile || !changes.is_empty() {
                    serde_json::to_writer(
                        &mut output,
                        &json!({"project": root, "changes": changes, "reconcile": reconcile, "coverage_lost": lost, "watch_backend": "poll", "coverage": true}),
                    )?;
                    writeln!(output)?;
                    output.flush()?;
                }
                previous = Some((control_id, current));
            }
            Err(error) => {
                eprintln!("event source coverage lost: {error}");
                serde_json::to_writer(
                    &mut output,
                    &json!({"project": root, "changes": [], "reconcile": true, "coverage_lost": true, "watch_backend": "poll", "coverage": false}),
                )?;
                writeln!(output)?;
                output.flush()?;
                previous = None;
            }
        }
        if startup_fence {
            io::stdin().read_exact(&mut [0])?;
            startup_fence = false;
        }
        thread::sleep(Duration::from_secs(1));
    }
}
