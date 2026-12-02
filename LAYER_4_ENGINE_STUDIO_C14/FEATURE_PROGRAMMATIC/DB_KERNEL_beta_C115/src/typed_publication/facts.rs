use super::Binding;
use crate::{
    atom_capture,
    database::{Connection, Result},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{collections::BTreeSet, io::BufRead};

const MAX_ROWS: usize = 100_000;
pub(super) const AUDIT_ROLES: [&str; 4] = [
    "atom_parse_issues",
    "atom_schema_issues",
    "atom_declared_carrier_issues",
    "atom_physical_carrier_issues",
];

#[derive(Clone, Copy, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
enum WatcherMode {
    Snapshot,
    Delta,
}

#[derive(Default, Deserialize)]
#[serde(deny_unknown_fields)]
struct Coverage {
    watcher: Option<WatcherMode>,
    live_runs: bool,
    runtime_diagnostics: bool,
    audit_roles: BTreeSet<String>,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Watcher {
    observed_at: String,
    operation: String,
    old_path: Option<String>,
    new_path: Option<String>,
}

type AuditRow = [Option<String>; 8];

#[derive(Default)]
pub(super) struct Facts {
    coverage: Coverage,
    watcher: Vec<Watcher>,
    live_runs: Vec<[String; 4]>,
    runtime: Vec<[Option<String>; 7]>,
    audit: [Vec<AuditRow>; 4],
}

#[derive(Clone, Copy)]
pub(super) enum Phase<'a> {
    Startup,
    Atom { watcher: bool },
    Rebuild(&'a str),
    AsyncAudit,
}

impl Facts {
    pub(super) fn read(mut stream: impl BufRead, prefixed: bool) -> Result<(Self, impl BufRead)> {
        let mut facts = Self::default();
        if prefixed {
            let mut frames = atom_capture::frames::read(&mut stream);
            let (marker, coverage): (String, Coverage) =
                serde_json::from_slice(&frames.next().ok_or("Missing publication facts header")??)?;
            if marker != "publication_facts"
                || coverage
                    .audit_roles
                    .iter()
                    .any(|role| !AUDIT_ROLES.contains(&role.as_str()))
            {
                return Err("Invalid publication facts coverage".into());
            }
            facts.coverage = coverage;
            loop {
                let (role, row): (String, Value) = serde_json::from_slice(
                    &frames
                        .next()
                        .ok_or("Missing publication facts terminator")??,
                )?;
                match role.as_str() {
                    "publication_facts_end" if row.is_null() => break,
                    "change_log" if facts.coverage.watcher.is_some() => {
                        push(&mut facts.watcher, row)?
                    }
                    "live_runs" if facts.coverage.live_runs => push(&mut facts.live_runs, row)?,
                    "runtime_diagnostics" if facts.coverage.runtime_diagnostics => {
                        push(&mut facts.runtime, row)?
                    }
                    role if facts.coverage.audit_roles.contains(role) => {
                        let idx = AUDIT_ROLES
                            .iter()
                            .position(|candidate| *candidate == role)
                            .unwrap();
                        push(&mut facts.audit[idx], row)?;
                    }
                    _ => return Err("Unexpected publication fact role".into()),
                }
            }
        }
        Ok((facts, stream))
    }

    pub(super) fn check(&self, binding: &Binding, phase: Phase<'_>) -> Result<()> {
        let coverage = &self.coverage;
        let watcher_required =
            matches!(phase, Phase::Startup | Phase::Rebuild("all" | "change_log"));
        let live = matches!(phase, Phase::Rebuild("all" | "live_runs"));
        let runtime = matches!(phase, Phase::Rebuild("all" | "runtime_diagnostics"));
        if (binding.audit_facts
            && watcher_required
            && coverage.watcher != Some(WatcherMode::Snapshot))
            || (coverage.watcher.is_some()
                && !watcher_required
                && !matches!(phase, Phase::Atom { watcher: true }))
            || (watcher_required && coverage.watcher == Some(WatcherMode::Delta))
            || (coverage.live_runs && !live)
            || (binding.audit_facts && live && !coverage.live_runs)
            || (coverage.runtime_diagnostics && !runtime)
            || (binding.audit_facts && runtime && !coverage.runtime_diagnostics)
        {
            return Err(
                "Missing required observation snapshot or unexpected observation scope".into(),
            );
        }
        if matches!(phase, Phase::AsyncAudit) && coverage.audit_roles.len() != AUDIT_ROLES.len() {
            return Err("Atom audit requires explicit coverage of all four audit roles".into());
        }
        for role in &coverage.audit_roles {
            if !matches!(
                phase,
                Phase::Startup
                    | Phase::Atom { .. }
                    | Phase::AsyncAudit
                    | Phase::Rebuild("all" | "atoms")
            ) && !matches!(phase, Phase::Rebuild(target) if target == role)
            {
                return Err("Unexpected Atom audit role for publication scope".into());
            }
        }
        for row in &self.watcher {
            check_timestamp(&row.observed_at)?;
            match (
                row.operation.as_str(),
                row.old_path.as_deref(),
                row.new_path.as_deref(),
            ) {
                ("create" | "update", None, Some(_))
                | ("remove", Some(_), None)
                | ("rename" | "move", Some(_), Some(_)) => {}
                _ => return Err("Invalid watcher observation event".into()),
            }
            for path in row.old_path.iter().chain(row.new_path.iter()) {
                atom_capture::validate_path(path, false)?;
            }
        }
        for row in &self.runtime {
            if let Some(at) = &row[0] {
                check_timestamp(at)?;
            }
            if row[5]
                .as_deref()
                .is_some_and(|prefix| prefix != binding.selection.project_prefix)
                || row[6]
                    .as_deref()
                    .is_some_and(|instance| instance != binding.selection.instance_id)
            {
                return Err("Foreign runtime observation binding".into());
            }
        }
        Ok(())
    }

    pub(super) fn check_watcher_batch(
        &self,
        submission: &super::atom_basis::Submission,
    ) -> Result<()> {
        if self.coverage.watcher == Some(WatcherMode::Delta)
            && self.watcher.iter().any(|row| {
                !submission.contains_event(
                    &row.operation,
                    row.old_path.as_deref(),
                    row.new_path.as_deref(),
                )
            })
        {
            return Err("Watcher observation is outside the admitted Atom batch".into());
        }
        Ok(())
    }

    pub(super) fn has_watcher(&self) -> bool {
        self.coverage.watcher.is_some()
    }

    pub(super) fn apply_observations(&self, conn: &Connection) -> Result<()> {
        if let Some(mode) = self.coverage.watcher {
            if mode == WatcherMode::Snapshot {
                conn.exec("DELETE FROM ops.change_log")?;
            }
            for rows in self.watcher.chunks(500) {
                conn.execute_write(
                    "INSERT INTO ops.change_log SELECT
                       (r->>'observed_at')::TIMESTAMPTZ, r->>'operation', r->>'old_path', r->>'new_path'
                     FROM unnest(?::JSON[]) t(r)",
                    &[json!(serde_json::to_string(rows)?)],
                )?;
            }
            conn.exec(
                "DELETE FROM ops.change_log WHERE observed_at < current_timestamp - INTERVAL 48 HOURS;
                 DELETE FROM ops.change_log WHERE rowid IN (
                   SELECT rowid FROM ops.change_log ORDER BY observed_at DESC, rowid DESC OFFSET 100000)",
            )?;
        }
        if self.coverage.live_runs {
            replace_rows(
                conn,
                "ops.live_runs",
                "r->>0, r->>1, r->>2, r->>3",
                &self.live_runs,
            )?;
        }
        if self.coverage.runtime_diagnostics {
            replace_rows(
                conn,
                "ops.runtime_observations",
                "(r->>0)::TIMESTAMPTZ, r->>1, r->>2, r->>3, r->>4, r->>5, r->>6",
                &self.runtime,
            )?;
        }
        Ok(())
    }

    pub(super) fn apply_audit(
        &self,
        conn: &Connection,
        binding: &Binding,
        coverage: &[String],
    ) -> Result<()> {
        let full = coverage == ["."];
        for (index, role) in AUDIT_ROLES.iter().enumerate() {
            if !self.coverage.audit_roles.contains(*role) {
                continue;
            }
            let table = format!("main.{role}");
            if full {
                conn.exec(&format!("DELETE FROM {table}"))?;
            } else {
                conn.execute_write(
                    &format!("DELETE FROM {table} WHERE EXISTS (
                        SELECT 1 FROM unnest(?::JSON::VARCHAR[]) c(path)
                        WHERE (CASE WHEN relative_path='.' THEN filename ELSE relative_path || '/' || filename END)=path
                           OR starts_with((CASE WHEN relative_path='.' THEN filename ELSE relative_path || '/' || filename END), path || '/'))"),
                    &[json!(serde_json::to_string(coverage)?)],
                )?;
            }
            for rows in self.audit[index].chunks(500) {
                for row in rows {
                    let dir = row[1].as_deref().ok_or("Missing audit directory")?;
                    let file = row[2]
                        .as_deref()
                        .filter(|name| !name.contains('/'))
                        .ok_or("Invalid audit filename")?;
                    let path = if dir == "." {
                        file.to_owned()
                    } else {
                        format!("{dir}/{file}")
                    };
                    atom_capture::validate_path(&path, false)?;
                    if !binding.source_path(&path)
                        || !path.ends_with(".md")
                        || (!full
                            && !coverage.iter().any(|root| {
                                path == *root
                                    || path.strip_prefix(root).is_some_and(|s| s.starts_with('/'))
                            }))
                    {
                        return Err("Atom audit row is outside admitted coverage".into());
                    }
                }
                insert_rows(
                    conn,
                    &table,
                    "r->>0, r->>1, r->>2, r->>3, r->>4, r->>5, r->>6, r->>7",
                    rows,
                )?;
            }
        }
        Ok(())
    }
}

fn push<T: serde::de::DeserializeOwned>(rows: &mut Vec<T>, row: Value) -> Result<()> {
    if rows.len() >= MAX_ROWS {
        return Err("Publication fact role exceeds its row limit".into());
    }
    rows.push(serde_json::from_value(row)?);
    Ok(())
}

fn check_timestamp(value: &str) -> Result<()> {
    let offset = value
        .as_bytes()
        .get(value.len().saturating_sub(6)..)
        .is_some_and(|tail| {
            tail.len() == 6
                && matches!(tail[0], b'+' | b'-')
                && tail[3] == b':'
                && [tail[1], tail[2], tail[4], tail[5]]
                    .iter()
                    .all(u8::is_ascii_digit)
        });
    if value.contains('T') && (value.ends_with('Z') || offset) {
        Ok(())
    } else {
        Err("Observation timestamp requires an explicit offset".into())
    }
}

fn replace_rows<T: Serialize>(
    conn: &Connection,
    table: &str,
    fields: &str,
    rows: &[T],
) -> Result<()> {
    conn.exec(&format!("DELETE FROM {table}"))?;
    for batch in rows.chunks(500) {
        insert_rows(conn, table, fields, batch)?;
    }
    Ok(())
}

fn insert_rows<T: Serialize>(
    conn: &Connection,
    table: &str,
    fields: &str,
    rows: &[T],
) -> Result<()> {
    conn.execute_write(
        &format!("INSERT INTO {table} SELECT {fields} FROM unnest(?::JSON[]) t(r)"),
        &[json!(serde_json::to_string(rows)?)],
    )
}
