use super::{
    Binding, Reply, atom_basis, denied,
    facts::{Facts, Phase},
    invalid, publication_error, unavailable,
};
use crate::{
    State,
    atom_capture::{self, delta::Stale},
    database::{Connection, Result},
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    collections::HashMap,
    io::BufRead,
    time::{Duration, Instant},
};
use uuid::Uuid;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    instance_id: String,
    job_id: Option<String>,
    mode: Mode,
    after: Option<String>,
    limit: Option<u64>,
}

#[derive(Clone, Copy, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
enum Mode {
    Full,
    Delta,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Submission {
    basis: Value,
}

struct Job {
    ticket: Value,
    mode: Mode,
    catalog: String,
    epoch: u64,
    sequence: u64,
    coverage: Vec<String>,
    issued: Instant,
    next: Option<String>,
    finished: bool,
}

#[derive(Default)]
pub(super) struct Jobs {
    registered: HashMap<Uuid, Job>,
    sequence: u64,
}

impl Jobs {
    pub(super) fn complete(&mut self, id: Uuid) {
        if let Some(done) = self.registered.remove(&id) {
            self.registered
                .retain(|_, job| job.sequence > done.sequence);
        }
    }
}

pub(super) fn record_source(conn: &Connection, epoch: u64, paths: &[String]) -> Result<()> {
    atom_capture::admit_revision_role(conn)?;
    conn.exec(
        "CREATE TABLE IF NOT EXISTS ops.c115_audit_order (
            id BOOLEAN PRIMARY KEY, fence UBIGINT NOT NULL, atom_epoch UBIGINT NOT NULL);
         INSERT INTO ops.c115_audit_order VALUES (true, 0, 0) ON CONFLICT DO NOTHING;
         CREATE TABLE IF NOT EXISTS ops.c115_audit_changes (
            epoch UBIGINT PRIMARY KEY, coverage VARCHAR[] NOT NULL)",
    )?;
    conn.execute_write(
        "INSERT INTO ops.c115_audit_changes VALUES (?, ?::JSON::VARCHAR[])",
        &[json!(epoch), json!(serde_json::to_string(paths)?)],
    )?;
    conn.execute_write(
        "DELETE FROM ops.c115_audit_changes WHERE epoch < ?",
        &[json!(epoch.saturating_sub(256))],
    )
}

fn order(conn: &Connection) -> Result<(u64, u64)> {
    let rows =
        conn.read_in_transaction("SELECT fence, atom_epoch FROM ops.c115_audit_order WHERE id")?;
    let [order] = rows.as_slice() else {
        return Err("Committed Atom audit order unavailable".into());
    };
    Ok((
        order[0].as_u64().ok_or("Invalid audit fence")?,
        order[1].as_u64().ok_or("Invalid audit epoch")?,
    ))
}

fn coverage(conn: &Connection, mode: Mode, atom_epoch: u64) -> Result<Vec<String>> {
    if mode == Mode::Full {
        let complete = conn.read_in_transaction(
            "SELECT len(deferred)=0 FROM ops.source_generations WHERE scope='atoms'",
        )?;
        if complete != [vec![json!(true)]] {
            return Err("Full audit requires complete admitted Atom coverage".into());
        }
        return Ok(vec![".".to_owned()]);
    }
    let (_, audited_epoch) = order(conn)?;
    if audited_epoch == 0 {
        return Err("Atom audit requires a full seed".into());
    }
    let rows = conn.read_params_in_transaction(
        "SELECT epoch, coverage FROM ops.c115_audit_changes WHERE epoch > ? ORDER BY epoch",
        &[json!(audited_epoch)],
    )?;
    if rows.len() as u64 != atom_epoch.saturating_sub(audited_epoch) {
        return Err("Atom audit history requires a full seed".into());
    }
    let mut paths = std::collections::BTreeSet::<String>::new();
    for row in rows {
        let scope: Vec<String> = serde_json::from_value(row[1].clone())?;
        if scope.contains(&".".to_owned()) {
            return Err("Atom audit requires a new full seed".into());
        }
        paths.extend(scope);
    }
    Ok(paths.into_iter().collect())
}

pub(crate) fn basis(state: &State, binding: &Binding, body: &[u8]) -> Reply {
    let Ok(request) = serde_json::from_slice::<Request>(body) else {
        return invalid();
    };
    if request.instance_id != state.instance {
        return denied();
    }
    let limit = request.limit.unwrap_or(500);
    if !(1..=500).contains(&limit) || request.job_id.is_none() && request.after.is_some() {
        return invalid();
    }
    if let Some(after) = &request.after
        && atom_capture::validate_path(after, false).is_err()
    {
        return invalid();
    }
    let Ok(mut uploads) = state.uploads.lock() else {
        return unavailable();
    };
    let jobs = &mut uploads.1;
    jobs.registered
        .retain(|_, job| job.issued.elapsed() < Duration::from_secs(30 * 60));
    state.read_snapshot(|conn| {
        let pins = atom_basis::read_pins(conn)?;
        let (fence, _) = order(conn)?;
        let new_job = request.job_id.is_none();
        let id = if let Some(id) = &request.job_id {
            Uuid::parse_str(id)?
        } else {
            if jobs.registered.len() >= 4 {
                return Err("Atom audit job capacity reached".into());
            }
            let coverage = coverage(conn, request.mode, pins.atom_epoch)?;
            let sequence = jobs.sequence.max(fence).checked_add(1).ok_or("Audit fence overflow")?;
            let id = Uuid::new_v4();
            let ticket = json!({
                "job_id":id.to_string(), "fence":sequence, "catalog_generation":pins.catalog_generation,
                "atom_epoch":pins.atom_epoch, "project_instance_id":state.instance,
                "endpoint":binding.socket, "kernel":binding.kernel, "caller":"C45",
                "selection":binding.selection, "model_pin":binding.model_pin,
                "structure_sha256":binding.structure_sha256,
                "mode":if request.mode == Mode::Full {"full"} else {"delta"}, "coverage":coverage,
            });
            jobs.sequence = sequence;
            jobs.registered.insert(id, Job {
                ticket, mode:request.mode, catalog:pins.catalog_generation.clone(), epoch:pins.atom_epoch,
                sequence, coverage, issued:Instant::now(), next:None, finished:false,
            });
            id
        };
        let job = jobs.registered.get(&id).ok_or(Stale("Atom audit job is unavailable"))?;
        if job.mode != request.mode || job.catalog != pins.catalog_generation || job.epoch != pins.atom_epoch
            || job.sequence <= fence
        {
            return Err(Box::new(Stale("Atom audit basis has changed")));
        }
        if request.after != job.next || job.finished {
            return Err("Atom audit page cursor differs from the job".into());
        }
        let result = content_page(conn, job, request.after.as_deref(), limit);
        if let Ok(page) = &result {
            let job = jobs.registered.get_mut(&id).unwrap();
            job.next = page["next"].as_str().map(str::to_owned);
            job.finished = job.next.is_none();
        } else if new_job {
            jobs.registered.remove(&id);
        }
        result.map(|result| (200, json!({"result":result})))
    }).unwrap_or_else(publication_error)
}

fn content_page(conn: &Connection, job: &Job, after: Option<&str>, limit: u64) -> Result<Value> {
    let fields = conn.read_in_transaction(
        "SELECT column_name FROM information_schema.columns
         WHERE table_catalog=current_database() AND table_schema='main' AND table_name='atoms'
           AND starts_with(column_name, 'content.') ORDER BY ordinal_position",
    )?;
    let fields = fields
        .iter()
        .map(|row| {
            let name = row[0].as_str().ok_or("Invalid projected Content column")?;
            Ok(format!(
                "'{}', \"{}\"",
                name.replace('\'', "''"),
                name.replace('"', "\"\"")
            ))
        })
        .collect::<Result<Vec<_>>>()?
        .join(", ");
    let sql = format!(
        "WITH projected AS (
            SELECT CASE WHEN relative_path='.' THEN filename ELSE relative_path || '/' || filename END AS path,
                   relative_path, filename, json_object({fields})::VARCHAR AS content
            FROM main.atoms WHERE status_group <> 'Archived'
         ), scoped AS (
            SELECT * FROM projected WHERE path > ? AND EXISTS (
                SELECT 1 FROM unnest(?::JSON::VARCHAR[]) c(scope)
                WHERE scope='.' OR path=scope OR starts_with(path, scope || '/'))
            ORDER BY path LIMIT ?
         ), ordered AS (
            SELECT *, row_number() OVER by_path AS ordinal, lead(path) OVER by_path AS next,
                sum(octet_length(encode(content)) + octet_length(encode(to_json(relative_path)::VARCHAR))
                    + octet_length(encode(to_json(filename)::VARCHAR)) + 6) OVER by_path AS bytes
            FROM scoped WINDOW by_path AS (ORDER BY path)
         )
         SELECT path, relative_path, filename, content, next FROM ordered
         WHERE ordinal <= ? AND (bytes <= 8388608 OR ordinal=1) ORDER BY path"
    );
    let rows = conn.read_params_in_transaction(
        &sql,
        &[
            json!(after.unwrap_or_default()),
            json!(serde_json::to_string(&job.coverage)?),
            json!(limit + 1),
            json!(limit),
        ],
    )?;
    let next = rows
        .last()
        .filter(|row| !row[4].is_null())
        .map(|row| row[0].clone());
    let rows = rows
        .into_iter()
        .map(|row| {
            let content: Value =
                serde_json::from_str(row[3].as_str().ok_or("Invalid projected Content row")?)?;
            Ok(json!([row[1], row[2], content]))
        })
        .collect::<Result<Vec<_>>>()?;
    Ok(json!({"basis":job.ticket,"rows":rows,"next":next}))
}

pub(super) fn check(conn: &Connection, jobs: &Jobs, submission: &Submission) -> Result<Uuid> {
    let id = Uuid::parse_str(
        submission.basis["job_id"]
            .as_str()
            .ok_or("Missing audit job ID")?,
    )?;
    let job = jobs
        .registered
        .get(&id)
        .ok_or(Stale("Atom audit job is unavailable"))?;
    let pins = atom_basis::read_pins(conn)?;
    let (fence, published_epoch) = order(conn)?;
    let superseded = job.mode == Mode::Full
        && jobs.registered.values().any(|other| {
            other.mode == Mode::Full && other.sequence > job.sequence && other.epoch >= job.epoch
        });
    if !job.finished
        || superseded
        || job.ticket != submission.basis
        || job.catalog != pins.catalog_generation
        || job.sequence <= fence
        || job.issued.elapsed() >= Duration::from_secs(30 * 60)
        || (job.epoch != pins.atom_epoch && (job.mode != Mode::Full || job.epoch < published_epoch))
    {
        return Err(Box::new(Stale("Atom audit basis has changed")));
    }
    Ok(id)
}

pub(super) fn publish(
    conn: &Connection,
    jobs: &Jobs,
    binding: &Binding,
    submission: &Submission,
    stream: impl BufRead,
    prefixed: bool,
) -> Result<(Uuid, Value)> {
    let id = check(conn, jobs, submission)?;
    let job = &jobs.registered[&id];
    let (facts, mut rest) = Facts::read(stream, prefixed, None)?;
    facts.check(binding, Phase::AsyncAudit)?;
    if !rest.fill_buf()?.is_empty() {
        return Err("Audit publication accepts only covered audit rows".into());
    }
    facts.apply_audit(conn, binding, &job.coverage)?;
    crate::atom_capture::refresh_issue_revisions(conn)?;
    conn.execute_write(
        "UPDATE ops.c115_audit_order SET fence=?, atom_epoch=? WHERE id",
        &[json!(job.sequence), json!(job.epoch)],
    )?;
    let pins = atom_basis::read_pins(conn)?;
    Ok((
        id,
        json!({"job_id":id.to_string(),"status":"ready","atom_epoch":job.epoch,
        "pending":pins.atom_epoch != job.epoch}),
    ))
}
