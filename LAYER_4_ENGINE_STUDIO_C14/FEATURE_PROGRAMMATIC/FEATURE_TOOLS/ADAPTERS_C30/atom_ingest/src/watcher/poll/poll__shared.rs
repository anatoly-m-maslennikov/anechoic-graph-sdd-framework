//! Metadata polling for host and bind-mount filesystems.
#[path = "snapshot.rs"]
mod snapshot;
use super::{identity, source_events::scoped};
use crate::Result;
use serde_json::json;
use std::{
    io::{self, Read, Write},
    path::Path,
    thread,
    time::Duration,
};

pub(super) fn serve(
    root: &Path,
    control: &Path,
    root_id: (u64, u64),
    mut startup_fence: bool,
) -> Result<()> {
    let mut output = io::BufWriter::new(io::stdout().lock());
    let mut previous = None;
    let mut first_after_fence = startup_fence;
    loop {
        if identity(root)? != root_id {
            return Err("Project root changed; restart event source".into());
        }
        match snapshot::scan(root, control) {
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
                let (changes, reconcile) = match previous.as_ref() {
                    Some((old_id, old)) if *old_id == control_id => {
                        snapshot::changes(old, &current)
                    }
                    None => (Vec::new(), true),
                    Some(_) => (Vec::new(), true),
                };
                let reconcile = reconcile || first_after_fence;
                first_after_fence = false;
                if reconcile || !changes.is_empty() {
                    serde_json::to_writer(
                        &mut output,
                        &json!({"project": root, "changes": changes, "reconcile": reconcile, "watch_backend": "poll", "coverage": true}),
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
                    &json!({"project": root, "changes": [], "reconcile": true, "watch_backend": "poll", "coverage": false}),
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
