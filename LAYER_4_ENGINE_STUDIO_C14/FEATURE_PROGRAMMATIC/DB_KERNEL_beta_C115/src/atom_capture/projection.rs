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
        || previous["status_group"] != "Current"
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
    conn.execute_write(
        "UPDATE main.atoms SET \"content.summary\" = ?, hash = sha256(?) WHERE reference = ?",
        &[json!(summary), json!(public.to_string()), json!(ref_id)],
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

fn require_simple<'a>(atom: &'a Value, edge: &Value, prefix: &str) -> Result<(&'a str, &'a str)> {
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
    if !is_spec(reference, prefix)
        || atom["id"] != reference
        || exact != format!("{reference}@{version}")
        || identity != Some(reference)
        || header["state"]["version"] != version
        || header["state"]["status"] != "active"
        || atom["status"] != "active"
        || !header["context"].is_object()
        || atom["status_group"] != "Current"
        || !matches!(
            header["context"]["template"].as_str(),
            None | Some("solution")
        )
        || !header
            .get("relations")
            .is_none_or(|value| value.as_object().is_some_and(|value| value.is_empty()))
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
            "Atom add or removal requires a simple Current SPEC with direct Component containment"
                .into(),
        );
    }
    Ok((reference, exact))
}

pub(super) fn add_atom(
    conn: &Connection,
    path: &str,
    atom: &Value,
    edge: &Value,
    version: &Value,
    hash: &str,
    prefix: &str,
) -> Result<()> {
    let (reference, exact) = require_simple(atom, edge, prefix)?;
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
    let summary = simple_summary(body)?;
    if atom["content_properties_json"]
        .as_array()
        .is_none_or(|rows| rows.len() != 1 || rows[0]["property_path"] != json!(["summary"]))
    {
        return Err("New Atom does not have one admitted Summary".into());
    }
    let mut parsed = atom.clone();
    parsed
        .as_object_mut()
        .ok_or("Invalid Atom record")?
        .remove("_content_bytes");
    conn.execute_write(
        "INSERT INTO src.atom_carriers VALUES (?, ?, ?::JSON::BIGINT[], NULL, NULL)",
        &[json!(path), json!(hash), json!(version.to_string())],
    )?;
    conn.execute_write(
        "INSERT INTO stg.atoms VALUES (?, ?, ?, 'Current', ?::JSON, from_base64(?), ?::JSON, true)",
        &[
            json!(path),
            json!(reference),
            json!(exact),
            json!(parsed.to_string()),
            json!(encoded),
            json!(edge.to_string()),
        ],
    )?;

    write_public_atom(conn, path, atom, component, summary)?;
    conn.execute_write(
        "INSERT INTO internal.native_exact_refs VALUES (?, ?)",
        &[json!(reference), json!(exact)],
    )?;
    conn.execute_write(
        "INSERT INTO internal.reference VALUES ('Atom', ?, sha256(?))",
        &[
            json!(reference),
            json!(json!({"kind":"Atom","ref":reference}).to_string()),
        ],
    )?;
    conn.execute_write(
        &format!("INSERT INTO internal.{} VALUES ('Atom', ?, 'Component', ?, 'CONTAINED_BY', false, sha256(?))",
            edge_table(conn, "CONTAINED_BY")?),
        &[json!(reference), json!(component), json!(edge.to_string())])?;
    let inverse = json!({"source_kind":"Component","source_ref":component,"target_kind":"Atom",
        "target_ref":reference,"relation_type":"CONTAINS","derived":true});
    conn.execute_write(
        &format!("INSERT INTO internal.{} VALUES ('Component', ?, 'Atom', ?, 'CONTAINS', true, sha256(?))",
            edge_table(conn, "CONTAINS")?),
        &[json!(component), json!(reference), json!(inverse.to_string())])?;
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

pub(super) fn remove_atom(conn: &Connection, path: &str, prefix: &str) -> Result<()> {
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
    let (reference, _) = require_simple(&atom, &edge, prefix)?;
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
    if edges.len() != 2 || !edges.contains(&outgoing) || !edges.contains(&incoming) {
        return Err("Cannot remove a carrier with other admitted Relations".into());
    }
    for (table, key, value) in [
        ("src.atom_carriers", "relative_path", path),
        ("stg.atoms", "relative_path", path),
        ("main.atoms", "reference", reference),
        ("internal.native_exact_refs", "reference", reference),
    ] {
        conn.execute_write(
            &format!("DELETE FROM {table} WHERE {key} = ?"),
            &[json!(value)],
        )?;
    }
    conn.execute_write(
        "DELETE FROM internal.reference WHERE kind = 'Atom' AND ref = ?",
        &[json!(reference)],
    )?;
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
            "status_group" => json!("Current"),
            "reference" => atom["ref"].clone(),
            "content.summary" => json!(summary),
            "header.relations" => {
                json!({"CONTAINED_BY":[{"kind":"Component","reference":component,"derived":false}]})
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
    if delta == [0; 3] || !atom["id"].as_str().is_some_and(|id| is_spec(id, prefix)) {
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
