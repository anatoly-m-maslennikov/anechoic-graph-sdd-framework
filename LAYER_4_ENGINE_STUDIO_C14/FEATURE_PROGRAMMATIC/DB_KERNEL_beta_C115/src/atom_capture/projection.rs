use super::*;

fn simple_summary(body: &str) -> Result<&str> {
    let value = body
        .strip_prefix("\n## Summary\n\n")
        .and_then(|s| s.strip_suffix('\n'))
        .ok_or("Only a single plain Summary can change in this standalone capture")?;
    if value.is_empty()
        || value.trim() != value
        || value.contains(['\r', '\n'])
        || value.starts_with('#')
    {
        return Err("Invalid plain Summary".into());
    }
    Ok(value)
}

pub(super) fn replace_summary(
    conn: &Connection,
    path: &str,
    atom: &Value,
    edge: &Value,
    version: &Value,
    hash: &str,
    prefix: &str,
) -> Result<()> {
    let staged = conn.read_params_in_transaction(
        "SELECT parsed::VARCHAR, decode(body), containment::VARCHAR FROM stg.atoms
         WHERE relative_path = ? AND admitted",
        &[json!(path)],
    )?;
    let [prior] = staged.as_slice() else {
        return Err("Missing committed Atom evidence".into());
    };
    let mut previous: Value =
        serde_json::from_str(prior[0].as_str().ok_or("Invalid staged Atom")?)?;
    let body_before = prior[1].as_str().ok_or("Invalid staged body")?;
    let edge_before: Value = serde_json::from_str(prior[2].as_str().ok_or("Invalid containment")?)?;
    let ref_id = atom["ref"].as_str().ok_or("Missing Atom reference")?;
    let template = previous["header_json"]["context"]["template"].as_str();
    if matches!(template, Some("project_manifest" | "component_manifest"))
        || !matches!(
            previous["status_group"].as_str(),
            Some("Current" | "Archived")
        )
        || *edge != edge_before
        || version[2] != atom["_source_bytes"]
    {
        return Err("Atom change requires broader source admission".into());
    }
    let mut candidate = atom.clone();
    let body = candidate
        .as_object_mut()
        .ok_or("Invalid Atom record")?
        .remove("_content_bytes")
        .ok_or("Missing Atom body")?;
    let prior_size = file_size(&previous)?;
    let relation_edit =
        candidate["header_json"]["relations"] != previous["header_json"]["relations"];
    if relation_edit {
        let before = references(&previous)?;
        let after = references(&candidate)?;
        set_references(conn, ref_id, &before, &after, false)?;
        let header = previous["header_json"]
            .as_object_mut()
            .ok_or("Invalid Atom header")?;
        if let Some(relations) = candidate["header_json"].get("relations") {
            header.insert("relations".to_owned(), relations.clone());
        } else {
            header.remove("relations");
        }
    }
    previous["_source_sha256"] = json!(hash);
    previous["_source_bytes"] = atom["_source_bytes"].clone();
    previous["_source_lines"] = atom["_source_lines"].clone();
    if candidate != previous || body["@"][0] != "bytes" {
        return Err("Atom identity, header, or structure changed".into());
    }
    let encoded = body["@"][1].as_str().ok_or("Invalid Atom body")?;
    let decoded =
        conn.read_params_in_transaction("SELECT decode(from_base64(?))", &[json!(encoded)])?;
    let body = decoded[0][0].as_str().ok_or("Invalid Atom body")?;
    let old_summary = simple_summary(body_before)?;
    let summary = simple_summary(body)?;

    let projected = conn.read_params_in_transaction(
        "SELECT to_json(a)::VARCHAR FROM main.atoms a WHERE reference = ?",
        &[json!(ref_id)],
    )?;
    let [row] = projected.as_slice() else {
        return Err("Invalid public Atom reference".into());
    };
    let mut public: Value = serde_json::from_str(row[0].as_str().ok_or("Invalid public Atom")?)?;
    let old_hash = public
        .as_object_mut()
        .ok_or("Invalid public Atom")?
        .remove("hash");
    let calculated =
        conn.read_params_in_transaction("SELECT sha256(?)", &[json!(public.to_string())])?;
    if old_hash.as_ref() != Some(&calculated[0][0])
        || public["content.summary"] != old_summary
        || public
            .as_object()
            .unwrap()
            .keys()
            .filter(|key| key.starts_with("content."))
            .count()
            != 1
    {
        return Err("Unsupported prior Atom projection".into());
    }
    public["content.summary"] = json!(summary);
    if relation_edit {
        let target_rows = projected_references(conn, ref_id)?;
        let relations = public["header.relations"]
            .as_object_mut()
            .ok_or("Invalid public Relations")?;
        if target_rows.is_empty() {
            relations.remove("REFERENCES");
        } else {
            relations.insert("REFERENCES".to_owned(), json!(target_rows));
        }
    }
    conn.execute_write(
        "UPDATE main.atoms SET \"content.summary\" = ?, \"header.relations\" = ?::JSON, hash = sha256(?) WHERE reference = ?",
        &[json!(summary), json!(public["header.relations"].to_string()), json!(public.to_string()), json!(ref_id)],
    )?;
    conn.execute_write(
        "UPDATE stg.atoms SET parsed = ?::JSON, body = from_base64(?) WHERE relative_path = ?",
        &[json!(candidate.to_string()), json!(encoded), json!(path)],
    )?;
    conn.execute_write(
        "UPDATE src.atom_carriers SET sha256 = ?, observed_version = ?::JSON::BIGINT[] WHERE relative_path = ?",
        &[json!(hash), json!(version.to_string()), json!(path)],
    )?;
    size_delta(
        conn,
        prefix,
        atom,
        edge,
        [
            file_size(atom)? - prior_size,
            body.len() as i64 - body_before.len() as i64,
            0,
        ],
    )
}

fn file_size(atom: &Value) -> Result<i64> {
    atom["_source_bytes"]
        .as_i64()
        .filter(|n| (0..=16 * 1024 * 1024).contains(n))
        .ok_or_else(|| "Invalid Atom carrier size".into())
}

fn is_spec(reference: &str, prefix: &str) -> bool {
    reference.split_once("-S-").is_some_and(|(left, right)| {
        left == prefix && !right.is_empty() && right.bytes().all(|c| c.is_ascii_digit())
    })
}

fn require_simple<'a>(
    atom: &'a Value,
    edge: &Value,
    prefix: &str,
    startup_manifest: bool,
) -> Result<(&'a str, &'a str)> {
    let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
    let exact = atom["_exact_ref"].as_str().ok_or("Missing Atom revision")?;
    let version = atom["version"]
        .as_u64()
        .filter(|n| *n > 0)
        .ok_or("Invalid Atom revision")?;
    let header = &atom["header_json"];
    let identity = header["atom_id"]
        .as_str()
        .or_else(|| header["identity"]["atom_id"].as_str());
    let id = atom["id"].as_str().ok_or("Missing Atom identity")?;
    let archived = atom["status_group"] == "Archived";
    if !is_spec(id, prefix)
        || exact != format!("{id}@{version}")
        || reference != if archived { exact } else { id }
        || identity != Some(id)
        || header["state"]["version"] != version
        || header["state"]["status"] != atom["status"]
        || !header["context"].is_object()
        || !(archived || (atom["status_group"] == "Current" && atom["status"] == "active"))
        || !matches!(
            header["context"]["template"].as_str(),
            None | Some("solution")
        ) && !(startup_manifest && header["context"]["template"] == "project_manifest")
        || !atom["relation_edges_json"]
            .as_array()
            .is_some_and(Vec::is_empty)
        || edge["source_kind"] != "Atom"
        || edge["source_ref"] != reference
        || edge["target_kind"] != "Component"
        || edge["relation_type"] != "CONTAINED_BY"
        || edge["derived"] != false
        || !edge["target_ref"].is_string()
    {
        return Err(
            "Atom add or removal requires a simple Current or Archived SPEC with direct Component containment"
                .into(),
        );
    }
    Ok((reference, exact))
}

pub(super) fn manifest_summary(conn: &Connection, atom: &Value) -> Result<String> {
    let tagged = &atom["_content_bytes"]["@"];
    let encoded = tagged[1]
        .as_str()
        .filter(|_| tagged[0] == "bytes")
        .ok_or("Invalid Manifest body")?;
    let body =
        conn.read_params_in_transaction("SELECT decode(from_base64(?))", &[json!(encoded)])?;
    let body = body[0][0].as_str().ok_or("Invalid Manifest body")?;
    let summary = extracted_manifest_summary(body)?;
    Ok(summary.to_owned())
}

fn extracted_manifest_summary(body: &str) -> Result<&str> {
    body.strip_prefix("\n## Summary\n\n")
        .and_then(|text| text.split_once("\n\n## Claim\n"))
        .map(|(summary, _)| summary)
        .filter(|summary| {
            !summary.is_empty() && summary.trim() == *summary && !summary.contains(['\n', '\r'])
        })
        .ok_or_else(|| "Invalid startup Manifest Summary".into())
}

pub(super) enum Admission {
    Retained,
    Startup { manifest: bool },
}

#[allow(clippy::too_many_arguments)]
pub(super) fn add_atom(
    conn: &Connection,
    path: &str,
    atom: &Value,
    edge: &Value,
    version: &Value,
    hash: &str,
    prefix: &str,
    admission: Admission,
) -> Result<()> {
    let startup_manifest = matches!(admission, Admission::Startup { manifest: true });
    let cold = matches!(admission, Admission::Startup { .. });
    let (reference, exact) = require_simple(atom, edge, prefix, startup_manifest)?;
    let component = edge["target_ref"]
        .as_str()
        .ok_or("Missing Atom Component")?;
    if version[2] != atom["_source_bytes"]
        || !conn
            .read_params_in_transaction(
                "SELECT ref FROM internal.reference WHERE kind = 'Component' AND ref = ?",
                &[json!(component)],
            )?
            .iter()
            .any(|row| row[0] == component)
    {
        return Err("New Atom has inconsistent captured carrier or Component".into());
    }
    let encoded = atom["_content_bytes"]["@"][1]
        .as_str()
        .filter(|_| atom["_content_bytes"]["@"][0] == "bytes")
        .ok_or("Invalid Atom body")?;
    let body =
        conn.read_params_in_transaction("SELECT decode(from_base64(?))", &[json!(encoded)])?;
    let body = body[0][0].as_str().ok_or("Invalid Atom body")?;
    let summary = if startup_manifest {
        extracted_manifest_summary(body)?
    } else {
        simple_summary(body)?
    };
    if !startup_manifest
        && atom["content_properties_json"]
            .as_array()
            .is_none_or(|rows| rows.len() != 1 || rows[0]["property_path"] != json!(["summary"]))
    {
        return Err("New Atom does not have one admitted Summary".into());
    }
    super::stage_carrier(conn, path, Some(hash), Some(version), None, None)?;
    super::stage_atom(conn, path, atom, edge, true)?;
    let authored = references(atom)?;
    write_public_atom(conn, path, atom, component, summary, &authored)?;
    conn.execute_write(
        "INSERT INTO internal.native_exact_refs VALUES (?, ?)",
        &[json!(reference), json!(exact)],
    )?;
    conn.execute_write(
        &format!("INSERT INTO internal.{} VALUES ('Atom', ?, 'Component', ?, 'CONTAINED_BY', false, sha256(?))",
            if cold { "edge_1".to_owned() } else { edge_table(conn, "CONTAINED_BY")? }),
        &[json!(reference), json!(component), json!(edge.to_string())])?;
    let inverse = json!({"source_kind":"Component","source_ref":component,"target_kind":"Atom",
        "target_ref":reference,"relation_type":"CONTAINS","derived":true});
    conn.execute_write(
        &format!("INSERT INTO internal.{} VALUES ('Component', ?, 'Atom', ?, 'CONTAINS', true, sha256(?))",
            if cold { "edge_2".to_owned() } else { edge_table(conn, "CONTAINS")? }),
        &[json!(component), json!(reference), json!(inverse.to_string())])?;
    set_references(conn, reference, &BTreeSet::new(), &authored, cold)?;
    size_delta(
        conn,
        prefix,
        atom,
        edge,
        [
            file_size(atom)?,
            body.len() as i64,
            body.lines().count() as i64,
        ],
    )
}

pub(super) fn remove_atom(
    conn: &Connection,
    path: &str,
    prefix: &str,
    retain_rejected: bool,
) -> Result<()> {
    let rows = conn.read_params_in_transaction(
        "SELECT parsed::VARCHAR, containment::VARCHAR, decode(body) FROM stg.atoms
         WHERE relative_path = ? AND admitted",
        &[json!(path)],
    )?;
    let [row] = rows.as_slice() else {
        return Err("Missing prior Atom evidence".into());
    };
    let atom: Value = serde_json::from_str(row[0].as_str().ok_or("Invalid Atom record")?)?;
    let edge: Value = serde_json::from_str(row[1].as_str().ok_or("Invalid Atom containment")?)?;
    let body = row[2].as_str().ok_or("Invalid Atom body")?;
    let (reference, _) = require_simple(&atom, &edge, prefix, false)?;
    let edges = conn.read_params_in_transaction(
        "SELECT source_kind, source_ref, target_kind, target_ref, relation_type, derived FROM main.relations
         WHERE (source_kind = 'Atom' AND source_ref = ?) OR (target_kind = 'Atom' AND target_ref = ?)",
        &[json!(reference), json!(reference)])?;
    let component = &edge["target_ref"];
    let outgoing = vec![
        json!("Atom"),
        json!(reference),
        json!("Component"),
        component.clone(),
        json!("CONTAINED_BY"),
        json!(false),
    ];
    let incoming = vec![
        json!("Component"),
        component.clone(),
        json!("Atom"),
        json!(reference),
        json!("CONTAINS"),
        json!(true),
    ];
    if !edges.contains(&outgoing)
        || !edges.contains(&incoming)
        || edges.iter().any(|edge| {
            edge != &outgoing && edge != &incoming && (edge[4] != "REFERENCES" || edge[5] != false)
        })
    {
        return Err("Cannot remove a carrier with other admitted Relations".into());
    }
    set_references(
        conn,
        reference,
        &references(&atom)?,
        &BTreeSet::new(),
        false,
    )?;
    if retain_rejected {
        conn.execute_write(
            "UPDATE stg.atoms SET admitted = false WHERE relative_path = ?",
            &[json!(path)],
        )?;
    } else {
        conn.execute_write(
            "DELETE FROM stg.atoms WHERE relative_path = ?",
            &[json!(path)],
        )?;
        conn.execute_write(
            "DELETE FROM src.atom_carriers WHERE relative_path = ?",
            &[json!(path)],
        )?;
    }
    for (table, key, value) in [
        ("main.atoms", "reference", reference),
        ("internal.native_exact_refs", "reference", reference),
    ] {
        conn.execute_write(
            &format!("DELETE FROM {table} WHERE {key} = ?"),
            &[json!(value)],
        )?;
    }
    if !edges.iter().any(|edge| {
        edge[4] == "REFERENCES"
            && edge[0] == "Atom"
            && edge[1] != reference
            && edge[2] == "Atom"
            && edge[3] == reference
    }) {
        conn.execute_write(
            "DELETE FROM internal.reference WHERE kind = 'Atom' AND ref = ?",
            &[json!(reference)],
        )?;
    }
    for (label, key) in [("CONTAINED_BY", "source_ref"), ("CONTAINS", "target_ref")] {
        conn.execute_write(
            &format!(
                "DELETE FROM internal.{} WHERE {key} = ?",
                edge_table(conn, label)?
            ),
            &[json!(reference)],
        )?;
    }
    size_delta(
        conn,
        prefix,
        &atom,
        &edge,
        [
            -file_size(&atom)?,
            -(body.len() as i64),
            -(body.lines().count() as i64),
        ],
    )
}

fn edge_table(conn: &Connection, label: &str) -> Result<String> {
    let table = conn.read_params_in_transaction(
        "SELECT table_name FROM main.__duckpgq_internal
         WHERE property_graph = 'anechoic' AND schema = 'internal' AND NOT is_vertex_table AND label = ?",
        &[json!(label)],
    )?;
    let [row] = table.as_slice() else {
        return Err("Missing registered Atom Relation".into());
    };
    row[0]
        .as_str()
        .filter(|name| {
            name.strip_prefix("edge_").is_some_and(|number| {
                !number.is_empty() && number.bytes().all(|c| c.is_ascii_digit())
            })
        })
        .map(str::to_owned)
        .ok_or_else(|| "Invalid registered Atom Relation table".into())
}

fn write_public_atom(
    conn: &Connection,
    path: &str,
    atom: &Value,
    component: &str,
    summary: &str,
    authored: &BTreeSet<Target>,
) -> Result<()> {
    let columns = conn.read_in_transaction(
        "SELECT column_name, data_type FROM information_schema.columns
         WHERE table_catalog = current_database() AND table_schema = 'main'
          AND table_name = 'atoms' ORDER BY ordinal_position",
    )?;
    let (directory, filename) = path.rsplit_once('/').unwrap_or((".", path));
    let mut record = serde_json::Map::new();
    let mut fields = Vec::new();
    let mut casts = Vec::new();
    let mut values = Vec::new();
    for column in columns {
        let name = column[0].as_str().ok_or("Invalid public Atom field")?;
        let kind = column[1].as_str().ok_or("Invalid public Atom type")?;
        if name == "hash" {
            continue;
        }
        let value = match name {
            "relative_path" => json!(directory),
            "filename" => json!(filename),
            "status_group" => atom["status_group"].clone(),
            "reference" => atom["ref"].clone(),
            "content.summary" => json!(summary),
            "header.relations" => {
                let mut value = json!({"CONTAINED_BY":[{"kind":"Component","reference":component,"derived":false}]});
                if !authored.is_empty() {
                    value["REFERENCES"] =
                        json!(authored.iter().map(Target::public).collect::<Vec<_>>());
                }
                value
            }
            _ if name.starts_with("header.") => name["header.".len()..]
                .split('.')
                .fold(&atom["header_json"], |header, part| &header[part])
                .clone(),
            _ => return Err("Unsupported public Atom projection field".into()),
        };
        let param = match kind {
            "JSON" if !value.is_null() => json!(value.to_string()),
            "JSON" => Value::Null,
            "VARCHAR" if value.is_null() || value.is_string() => value.clone(),
            "BIGINT" if value.is_null() || value.is_i64() => value.clone(),
            _ => return Err("Unsupported public Atom field value".into()),
        };
        record.insert(name.to_owned(), value);
        fields.push(format!("\"{}\"", name.replace('"', "\"\"")));
        casts.push(format!("?::{kind}"));
        values.push(param);
    }
    if !record.contains_key("content.summary") || !record.contains_key("reference") {
        return Err("Unsupported public Atom projection".into());
    }
    fields.push("hash".to_owned());
    casts.push("sha256(?)".to_owned());
    values.push(json!(Value::Object(record).to_string()));
    conn.execute_write(
        &format!(
            "INSERT INTO main.atoms ({}) VALUES ({})",
            fields.join(","),
            casts.join(",")
        ),
        &values,
    )
}

fn size_delta(
    conn: &Connection,
    prefix: &str,
    atom: &Value,
    edge: &Value,
    delta: [i64; 3],
) -> Result<()> {
    if atom["status_group"] != "Current"
        || delta == [0; 3]
        || !atom["id"].as_str().is_some_and(|id| is_spec(id, prefix))
    {
        return Ok(());
    }
    let component = edge["target_ref"]
        .as_str()
        .filter(|_| edge["target_kind"] == "Component")
        .ok_or("Atom size change requires direct Component containment")?;
    let [carrier, body, lines] = delta;
    conn.execute_write(
        "UPDATE main.component_metrics SET
         spec_full_kb = (round(spec_full_kb * 1000) + ?) / 1000,
         spec_body_kb = (round(spec_body_kb * 1000) + ?) / 1000,
         spec_body_lines = spec_body_lines + ?,
         spec_full_kb_ratio = (round(spec_full_kb * 1000) + ?) / nullif(round(realization_kb * 1000), 0),
         spec_body_kb_ratio = (round(spec_body_kb * 1000) + ?) / nullif(round(realization_kb * 1000), 0),
         spec_body_lines_ratio = (spec_body_lines + ?) / nullif(realization_lines, 0)
         WHERE component_id = ?",
        &[json!(carrier),json!(body),json!(lines),json!(carrier),json!(body),json!(lines),json!(component)],
    )
}

pub(super) fn register_reference(conn: &Connection, reference: &str) -> Result<()> {
    conn.execute_write(
        "INSERT OR IGNORE INTO internal.reference VALUES ('Atom', ?, sha256(?))",
        &[
            json!(reference),
            json!(json!({"kind":"Atom","ref":reference}).to_string()),
        ],
    )
}

#[derive(Eq, PartialEq, Ord, PartialOrd)]
struct Target {
    kind: &'static str,
    reference: String,
}

impl Target {
    fn public(&self) -> Value {
        json!({"kind":self.kind,"reference":self.reference,"derived":false})
    }

    fn edge(&self, source: &str) -> Value {
        json!({"source_kind":"Atom","source_ref":source,"target_kind":self.kind,
            "target_ref":self.reference,"relation_type":"REFERENCES","derived":false})
    }
}

fn references(atom: &Value) -> Result<BTreeSet<Target>> {
    let Some(relations) = atom["header_json"].get("relations") else {
        return Ok(BTreeSet::new());
    };
    let relations = relations
        .as_object()
        .ok_or("Invalid authored Relation map")?;
    if relations.keys().any(|key| key != "REFERENCES") {
        return Err(
            "Standalone authored Relation changes require the registered REFERENCES label".into(),
        );
    }
    let Some(targets) = relations.get("REFERENCES") else {
        return Ok(BTreeSet::new());
    };
    let targets = targets.as_array().ok_or("Invalid REFERENCES targets")?;
    let values: BTreeSet<_> = targets
        .iter()
        .map(|value| {
            let reference = value.as_str().ok_or("Invalid REFERENCES target")?;
            let kind = if reference.strip_prefix('C').is_some_and(digits) {
                "Component"
            } else {
                let (base, revision) = reference
                    .split_once('@')
                    .map_or((reference, None), |(base, version)| (base, Some(version)));
                let mut parts = base.split('-');
                if !parts.next().is_some_and(|prefix| {
                    !prefix.is_empty() && prefix.bytes().all(|byte| byte.is_ascii_uppercase())
                }) || !parts
                    .next()
                    .is_some_and(|group| matches!(group, "S" | "T" | "P" | "C"))
                    || !parts.next().is_some_and(digits)
                    || parts.next().is_some()
                    || revision.is_some_and(|version| {
                        !digits(version.strip_suffix("-draft").unwrap_or(version))
                            || version.starts_with('0')
                    })
                {
                    return Err("Invalid REFERENCES target".into());
                }
                "Atom"
            };
            Ok(Target {
                kind,
                reference: reference.to_owned(),
            })
        })
        .collect::<Result<_>>()?;
    if values.len() != targets.len() {
        return Err("Duplicate REFERENCES target".into());
    }
    Ok(values)
}

fn digits(value: &str) -> bool {
    !value.is_empty() && value.bytes().all(|byte| byte.is_ascii_digit())
}

fn require_target(conn: &Connection, target: &Target) -> Result<()> {
    if conn
        .read_params_in_transaction(
            "SELECT ref FROM internal.reference WHERE kind = ? AND ref = ?",
            &[json!(target.kind), json!(target.reference)],
        )?
        .is_empty()
    {
        return Err("REFERENCES target is outside the admitted fixture graph".into());
    }
    Ok(())
}

fn set_references(
    conn: &Connection,
    source: &str,
    before: &BTreeSet<Target>,
    after: &BTreeSet<Target>,
    cold: bool,
) -> Result<()> {
    if before == after {
        return Ok(());
    }
    let table = if cold {
        "edge_3".to_owned()
    } else {
        edge_table(conn, "REFERENCES")?
    };
    if !cold && !conn.read_in_transaction(
        "SELECT label FROM main.__duckpgq_internal WHERE property_graph = 'anechoic' AND schema = 'internal'
         AND (label IN ('IS_REFERENCE', 'HAS_REFERENCE', 'IS_REFERENCE_FOR') OR
             (label = 'REFERENCES' AND is_vertex_table))"
    )?.is_empty() {
        return Err("The checkpoint uses a different authored reference catalog".into());
    }
    let actual = projected_references(conn, source)?;
    if actual != before.iter().map(Target::public).collect::<Vec<_>>() {
        return Err("Committed REFERENCES differ from the carrier basis".into());
    }
    for target in before.difference(after) {
        conn.execute_write(
            &format!(
                "DELETE FROM internal.{table} WHERE source_kind = 'Atom' AND source_ref = ?
                 AND target_kind = ? AND target_ref = ? AND NOT derived"
            ),
            &[json!(source), json!(target.kind), json!(target.reference)],
        )?;
        if target.kind == "Atom" {
            conn.execute_write(
                "DELETE FROM internal.reference r WHERE r.kind = 'Atom' AND r.ref = ?
                   AND NOT EXISTS (SELECT 1 FROM main.atoms WHERE reference = r.ref)
                   AND NOT EXISTS (SELECT 1 FROM main.relations WHERE
                       (source_kind = 'Atom' AND source_ref = r.ref) OR (target_kind = 'Atom' AND target_ref = r.ref))",
                &[json!(target.reference)],
            )?;
        }
    }
    for target in after.difference(before) {
        if target.kind == "Atom" {
            register_reference(conn, &target.reference)?;
        } else {
            require_target(conn, target)?;
        }
        conn.execute_write(
            &format!("INSERT INTO internal.{table} VALUES ('Atom', ?, ?, ?, 'REFERENCES', false, sha256(?))"),
            &[json!(source), json!(target.kind), json!(target.reference), json!(target.edge(source).to_string())],
        )?;
    }
    Ok(())
}

fn projected_references(conn: &Connection, source: &str) -> Result<Vec<Value>> {
    conn.read_params_in_transaction(
        "SELECT target_kind, target_ref, derived FROM main.relations
         WHERE source_kind = 'Atom' AND source_ref = ? AND relation_type = 'REFERENCES'
         ORDER BY target_kind, target_ref, derived",
        &[json!(source)],
    )
    .map(|targets| {
        targets
            .into_iter()
            .map(|row| json!({"kind":row[0],"reference":row[1],"derived":row[2]}))
            .collect()
    })
}
