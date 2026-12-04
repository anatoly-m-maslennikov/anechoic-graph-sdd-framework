use super::{Binding, Reply, denied, invalid, unavailable};
use crate::{
    State,
    atom_capture::{delta, validate_path},
    database::{Connection, Result},
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, BTreeSet},
    path::Path,
};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Submission {
    catalog_generation: String,
    atom_epoch: u64,
    scope: Scope,
    operation: Capture,
    pub(super) paths: Vec<String>,
}

impl Submission {
    pub(super) fn contains_event(
        &self,
        operation: &str,
        old: Option<&str>,
        new: Option<&str>,
    ) -> bool {
        self.scope.events.iter().any(|event| {
            let name = match event.operation {
                Change::Create => "create",
                Change::Update => "update",
                Change::Remove => "remove",
                Change::Rename => "rename",
                Change::Move => "move",
            };
            name == operation
                && event.new_path.as_deref() == new
                && (event.old_path.as_deref() == old
                    || (name == "update" && old.is_none() && event.old_path.as_deref() == new))
        })
    }

    pub(super) fn mirrors_watcher(&self) -> bool {
        !self.scope.events.is_empty()
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct BasisRequest {
    instance_id: String,
    scope: Scope,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Scope {
    events: Vec<Event>,
    directories: Vec<String>,
    #[serde(default)]
    full: bool,
    #[serde(default)]
    archive: bool,
}

#[derive(Deserialize)]
#[serde(rename_all = "snake_case")]
enum Change {
    Create,
    Update,
    Remove,
    Rename,
    Move,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Event {
    operation: Change,
    old_path: Option<String>,
    new_path: Option<String>,
}

#[derive(Deserialize, serde::Serialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
enum Capture {
    Capture,
    CaptureDelta,
}

pub(super) struct Pins {
    pub(super) catalog_generation: String,
    pub(super) atom_epoch: u64,
    pub(super) graph_epoch: u64,
}

pub(super) fn read_pins(conn: &Connection) -> Result<Pins> {
    let rows = conn.read_in_transaction(
        "SELECT g.id, e.atom_epoch, e.graph_epoch FROM ontology.applicable_model g CROSS JOIN ops.c115_rebuild_basis e",
    )?;
    let [row] = rows.as_slice() else {
        return Err("Committed publication basis unavailable".into());
    };
    Ok(Pins {
        catalog_generation: row[0]
            .as_str()
            .ok_or("Committed catalog unavailable")?
            .to_owned(),
        atom_epoch: row[1].as_u64().ok_or("Committed Atom epoch unavailable")?,
        graph_epoch: row[2].as_u64().ok_or("Committed Graph epoch unavailable")?,
    })
}

pub(crate) fn basis(state: &State, binding: &Binding, body: &[u8]) -> Reply {
    let Ok(request) = serde_json::from_slice::<BasisRequest>(body) else {
        return invalid();
    };
    if request.instance_id != state.instance {
        return denied();
    }
    state
        .read_snapshot(|conn| {
            let pins = read_pins(conn)?;
            let capture = resolve(conn, binding, &request.scope);
            Ok(match capture {
                Ok(capture) => (
                    200,
                    json!({"result":{
                        "catalog_generation":pins.catalog_generation, "atom_epoch":pins.atom_epoch,
                        "model_pin":binding.model_pin, "capture":capture.map(|value| value.request)
                    }}),
                ),
                Err(error) if error.is::<delta::Stale>() => super::stale(&error.to_string()),
                Err(error) => super::failure(400, "value_error", &error.to_string()),
            })
        })
        .unwrap_or_else(|_| unavailable())
}

struct Resolved {
    operation: Capture,
    paths: BTreeSet<String>,
    request: Value,
}

fn covers(scope: &str, path: &str) -> bool {
    Path::new(path).starts_with(scope)
}

fn carrier_prior(conn: &Connection, paths: &BTreeSet<String>, manifest: &str) -> Result<Value> {
    let mut addressed = Vec::new();
    let mut versions = BTreeMap::new();
    let mut hashes = BTreeMap::new();
    let mut classified = BTreeMap::new();
    conn.scan_in_transaction(
        "SELECT relative_path, observed_version, sha256, classified_template
         FROM src.atom_carriers ORDER BY relative_path",
        &[],
        |row| {
            let path = row[0].as_str().ok_or("Invalid committed carrier path")?;
            let in_scope = paths.iter().any(|scope| covers(scope, path));
            if (in_scope || path == manifest) && !row[1].is_null() {
                versions.insert(path.to_owned(), row[1].clone());
            }
            if in_scope {
                addressed.push(path.to_owned());
                if !row[2].is_null() {
                    hashes.insert(path.to_owned(), row[2].clone());
                }
                if !row[3].is_null() {
                    classified.insert(path.to_owned(), row[3].clone());
                }
            }
            Ok(())
        },
    )?;
    Ok(json!({"paths":addressed, "versions":versions, "hashes":hashes, "classified":classified}))
}

#[cfg(test)]
mod carrier_scan_tests {
    use super::*;
    use crate::database::Database;

    #[test]
    fn bounded_carrier_scan_matches_small_and_handles_large_basis() -> Result<()> {
        let database = Database::open(":memory:", "")?;
        let conn = database.connect()?;
        conn.exec("CREATE SCHEMA src")?;
        conn.exec("CREATE TABLE src.atom_carriers(relative_path VARCHAR, observed_version VARCHAR, sha256 VARCHAR, classified_template VARCHAR)")?;
        conn.exec("INSERT INTO src.atom_carriers SELECT 'root/' || lpad(i::VARCHAR, 6, '0') || repeat('x', 150), CASE WHEN i % 2 = 0 THEN 'v' ELSE NULL END, 'hash', CASE WHEN i % 3 = 0 THEN 'class' ELSE NULL END FROM range(100) t(i)")?;
        conn.exec("INSERT INTO src.atom_carriers VALUES ('manifest', 'pinned', NULL, NULL)")?;
        conn.exec("INSERT INTO src.atom_carriers VALUES ('rooted/not-a-child.md', 'v', 'h', 'c'), ('root/é.md', NULL, NULL, NULL)")?;
        let sql = "SELECT relative_path, observed_version, sha256, classified_template FROM src.atom_carriers ORDER BY relative_path";
        let small = conn.read_in_transaction(sql)?;
        let paths = BTreeSet::from(["root".to_owned()]);
        let prior = carrier_prior(&conn, &paths, "manifest")?;
        let mut addressed = Vec::new();
        let mut versions = BTreeMap::new();
        let mut hashes = BTreeMap::new();
        let mut classified = BTreeMap::new();
        for row in &small {
            let path = row[0].as_str().ok_or("Invalid path")?;
            let in_scope = paths.iter().any(|scope| covers(scope, path));
            if (in_scope || path == "manifest") && !row[1].is_null() {
                versions.insert(path, &row[1]);
            }
            if in_scope {
                addressed.push(path);
                if !row[2].is_null() {
                    hashes.insert(path, &row[2]);
                }
                if !row[3].is_null() {
                    classified.insert(path, &row[3]);
                }
            }
        }
        assert_eq!(
            prior,
            json!({"paths":addressed, "versions":versions, "hashes":hashes, "classified":classified})
        );
        conn.begin()?;
        assert_eq!(carrier_prior(&conn, &paths, "manifest")?, prior);
        let writer = database.connect()?;
        writer.exec("INSERT INTO src.atom_carriers VALUES ('root/new.md', 'v', 'h', 'c')")?;
        assert_eq!(carrier_prior(&conn, &paths, "manifest")?, prior);
        conn.exec("ROLLBACK")?;
        assert_ne!(carrier_prior(&conn, &paths, "manifest")?, prior);
        writer.exec("DELETE FROM src.atom_carriers WHERE relative_path = 'root/new.md'")?;
        conn.exec("INSERT INTO src.atom_carriers SELECT 'large/' || lpad(i::VARCHAR, 6, '0') || repeat('y', 150), 'v', repeat('h', 64), 'class' FROM range(50000) t(i)")?;
        let error = conn.read_in_transaction(sql).unwrap_err();
        assert_eq!(error.to_string(), "read result exceeds limit");
        assert_eq!(carrier_prior(&conn, &paths, "manifest")?, prior);
        conn.exec("CREATE SCHEMA ops")?;
        conn.exec("CREATE TABLE ops.source_generations(scope VARCHAR, deferred VARCHAR[])")?;
        conn.exec("INSERT INTO ops.source_generations VALUES ('atoms', []::VARCHAR[])")?;
        conn.exec("CREATE TABLE ops.ingestion_issues_atoms(code VARCHAR, attempted BOOLEAN)")?;
        let binding: Binding = serde_json::from_value(json!({
            "kernel":"C115", "socket":"/p/sock",
            "selection":{
                "root":"/p", "control_root":"/p/root", "control_relative":"root",
                "instance_id":"instance", "project_name":"P", "project_prefix":"P",
                "manifest_path":"/p/manifest", "manifest_ref":"P-S-1",
                "manifest_sha256":"digest", "parameters":{}, "host_root":null,
                "structure_snapshot":null
            },
            "model_pin":["/p/model", "digest", "digest"], "structure_sha256":"digest",
            "realization_options":null,
            "status_domains":{"C":[],"P":[],"S":[],"T":[]}
        }))?;
        let scope: Scope = serde_json::from_value(json!({
            "events":[{"operation":"update", "old_path":null, "new_path":"root"}],
            "directories":["root"]
        }))?;
        let watcher = resolve(&conn, &binding, &scope)?.ok_or("missing watcher basis")?;
        assert_eq!(watcher.request["prior"], prior);
        assert_eq!(watcher.request["paths"], json!(["root"]));
        conn.begin()?;
        conn.exec("INSERT INTO ops.ingestion_issues_atoms VALUES ('unrelated', true)")?;
        let staged = resolve(&conn, &binding, &scope)?.ok_or("missing staged watcher basis")?;
        assert_eq!(staged.request, watcher.request);
        conn.exec("ROLLBACK")?;
        assert!(conn.read("SELECT repeat('z', 9000000)").is_err());
        Ok(())
    }
}

fn resolve(conn: &Connection, binding: &Binding, scope: &Scope) -> Result<Option<Resolved>> {
    if (scope.archive || scope.full)
        && (!scope.events.is_empty()
            || !scope.directories.is_empty()
            || (scope.archive && scope.full))
    {
        return Err("Invalid full or Archive Atom capture scope".into());
    }
    let rows = conn
        .read_in_transaction("SELECT deferred FROM ops.source_generations WHERE scope = 'atoms'")?;
    let [generation] = rows.as_slice() else {
        return Err("Committed Atom generation unavailable".into());
    };
    let pending: BTreeSet<String> = serde_json::from_value(generation[0].clone())?;
    if scope.archive && pending.is_empty() {
        return Ok(None);
    }
    let mut endpoints = BTreeMap::<&str, bool>::new();
    for event in &scope.events {
        let old = event.old_path.as_deref();
        let new = event.new_path.as_deref();
        let valid = match event.operation {
            Change::Create => old.is_none() && new.is_some(),
            Change::Update => new.is_some() && (old.is_none() || old == new),
            Change::Remove => old.is_some() && new.is_none(),
            Change::Rename | Change::Move => old.is_some() && new.is_some() && old != new,
        };
        if !valid {
            return Err("Invalid Atom source event endpoints".into());
        }
        if let Some(path) = new {
            validate_path(path, false)?;
            endpoints.entry(path).or_insert(false);
        }
        if let Some(path) = old {
            validate_path(path, false)?;
            endpoints.insert(path, true);
        }
    }
    let directories: BTreeSet<_> = scope.directories.iter().map(String::as_str).collect();
    if directories.len() != scope.directories.len()
        || directories.iter().any(|path| {
            !endpoints.contains_key(path)
                || !Path::new(path).starts_with(&binding.selection.control_relative)
                || !binding.source_path(path)
        })
    {
        return Err("Invalid Atom source directory hints".into());
    }
    if !scope.archive && !scope.full && !endpoints.keys().any(|path| binding.source_path(path)) {
        return Ok(None);
    }
    let old_paths: Vec<_> = endpoints
        .iter()
        .filter_map(|(path, old)| (*old && binding.source_path(path)).then_some(*path))
        .collect();
    let mut old_directories = BTreeSet::new();
    if !old_paths.is_empty() {
        conn.scan_in_transaction(
            "SELECT relative_path FROM src.atom_carriers ORDER BY relative_path",
            &[],
            |row| {
                let carrier = row[0].as_str().ok_or("Invalid committed carrier path")?;
                for path in &old_paths {
                    if carrier != *path && covers(path, carrier) {
                        old_directories.insert(*path);
                    }
                }
                Ok(())
            },
        )?;
    }
    let mut paths = if scope.archive {
        pending.clone()
    } else {
        BTreeSet::new()
    };
    for (path, old) in endpoints {
        if binding.source_path(path)
            && (path.ends_with(".md")
                || directories.contains(path)
                || (old && old_directories.contains(path)))
        {
            paths.insert(path.to_owned());
        }
    }
    if paths.is_empty() && !scope.full {
        return Ok(None);
    }
    if !scope.archive
        && (scope.full && !pending.is_empty()
            || paths.iter().any(|path| {
                pending
                    .iter()
                    .any(|archive| covers(path, archive) || covers(archive, path))
            }))
    {
        return Err(Box::new(delta::Stale(
            "Complete the committed Archive scope first",
        )));
    }
    let duplicate = conn.read_in_transaction(
        "SELECT count(*) FROM ops.ingestion_issues_atoms WHERE NOT attempted AND starts_with(code, 'duplicate_')",
    )? != vec![vec![json!(0)]];
    if duplicate && !scope.full {
        return Err(Box::new(delta::Stale(if scope.archive {
            "Archive delta requires an unambiguous carrier basis"
        } else {
            "Explicit full reconciliation is required for a duplicate carrier basis"
        })));
    }
    let mut request = json!({
        "operation":"capture", "binding":binding.capture_binding(), "domains":binding.status_domains
    });
    if scope.full {
        return Ok(Some(Resolved {
            operation: Capture::Capture,
            paths: BTreeSet::new(),
            request,
        }));
    }
    request["operation"] = json!("capture_delta");
    request["paths"] = json!(paths);
    request["prior"] = carrier_prior(conn, &paths, binding.manifest_path())?;
    Ok(Some(Resolved {
        operation: Capture::CaptureDelta,
        paths,
        request,
    }))
}

pub(super) fn check(conn: &Connection, binding: &Binding, submission: &Submission) -> Result<Pins> {
    let pins = read_pins(conn)?;
    if pins.catalog_generation != submission.catalog_generation
        || pins.atom_epoch != submission.atom_epoch
    {
        return Err(Box::new(delta::Stale("Atom publication basis has changed")));
    }
    let resolved = resolve(conn, binding, &submission.scope)?
        .ok_or("Atom publication has no admitted capture scope")?;
    if resolved.operation != submission.operation
        || !resolved.paths.iter().eq(submission.paths.iter())
    {
        return Err("Atom publication differs from the admitted capture scope".into());
    }
    Ok(pins)
}

pub(super) fn publish(
    conn: &Connection,
    binding: &Binding,
    generation: &str,
    submission: &Submission,
    stream: impl std::io::BufRead,
) -> Result<Pins> {
    let mut pins = check(conn, binding, submission)?;
    pins.atom_epoch = delta::publish_admitted(
        conn,
        generation,
        binding,
        pins.atom_epoch,
        &submission.paths,
        submission.scope.archive,
        submission.operation == Capture::Capture,
        stream,
    )?;
    Ok(pins)
}
