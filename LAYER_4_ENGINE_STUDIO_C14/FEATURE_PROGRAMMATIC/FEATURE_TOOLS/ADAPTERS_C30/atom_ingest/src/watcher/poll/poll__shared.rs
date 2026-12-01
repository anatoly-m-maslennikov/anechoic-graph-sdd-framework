//! Metadata polling for host and bind-mount filesystems.
#[path = "snapshot.rs"]
mod snapshot;
use super::identity;
use crate::Result;
use serde_json::json;
use std::{
    io::{self, Write},
    path::Path,
    thread,
    time::Duration,
};

pub(super) fn serve(
    root: &Path,
    control: &Path,
    root_id: (u64, u64),
    extra: Option<&Path>,
) -> Result<()> {
    let mut output = io::BufWriter::new(io::stdout().lock());
    let mut previous = None;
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
                lost |= reconcile && changes.is_empty();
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
        thread::sleep(Duration::from_secs(1));
    }
}
