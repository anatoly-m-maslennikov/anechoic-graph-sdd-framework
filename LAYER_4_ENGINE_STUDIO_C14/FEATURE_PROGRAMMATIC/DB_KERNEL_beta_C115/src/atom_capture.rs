use crate::database::{Connection, Result};
use serde_json::{Value, json};
use std::{collections::BTreeMap, path::Path};

pub fn publish<'a>(
    conn: &Connection,
    model_path: &str,
    mut frames: impl Iterator<Item = &'a [u8]>,
) -> Result<()> {
    if frames
        .next()
        .map(serde_json::from_slice::<Value>)
        .transpose()?
        != Some(json!(["status_domains", null]))
    {
        return Err("Unsupported Atom capture header".into());
    }
    let root = Path::new(model_path)
        .parent()
        .ok_or("Capture Model has no fixture root")?;
    let mut atoms = BTreeMap::new();
    let mut containment = BTreeMap::new();
    let mut hashes = BTreeMap::new();
    let mut versions = BTreeMap::new();
    let mut complete = false;
    for frame in frames.by_ref() {
        let frame: Value = serde_json::from_slice(frame)?;
        if frame.is_null() {
            complete = frames.next().is_none();
            break;
        }
        let [kind, record] = frame.as_array().ok_or("Invalid Atom frame")?.as_slice() else {
            return Err("Invalid Atom frame width".into());
        };
        let (table, key, value) = match kind.as_str() {
            Some("atoms") => (&mut atoms, &record["source_path"], record),
            Some("carrier_hashes") => (&mut hashes, &record[0], &record[1]),
            Some("containment") => (&mut containment, &record["source_ref"], record),
            Some("versions") => {
                let path = record[0].as_str().ok_or("Invalid Atom carrier path")?;
                let relative = Path::new(path)
                    .strip_prefix(root)?
                    .to_str()
                    .ok_or("Invalid relative Atom path")?;
                let tuple = &record[1]["@"];
                let version = tuple[1]
                    .as_array()
                    .filter(|v| {
                        tuple[0] == "tuple" && v.len() == 5 && v.iter().all(|part| part.is_i64())
                    })
                    .ok_or("Invalid carrier version")?;
                insert(&mut versions, relative, Value::Array(version.clone()))?;
                continue;
            }
            _ => return Err("Unsupported Atom capture frame".into()),
        };
        insert(
            table,
            key.as_str().ok_or("Invalid Atom frame identity")?,
            value.clone(),
        )?;
    }
    if !complete {
        return Err("Incomplete Atom capture or trailing frames".into());
    }

    let committed =
        conn.read_in_transaction("SELECT relative_path, sha256 FROM src.atom_carriers")?;
    if atoms.len() != committed.len()
        || hashes.len() != committed.len()
        || versions.len() != committed.len()
    {
        return Err("Atom carrier set changes are outside standalone scope".into());
    }
    let mut changed = false;
    for row in &committed {
        let path = row[0].as_str().ok_or("Invalid committed Atom path")?;
        let atom = atoms.get(path).ok_or("Missing Atom carrier")?;
        let hash = hashes
            .get(path)
            .and_then(Value::as_str)
            .filter(|hash| {
                hash.len() == 64
                    && hash
                        .bytes()
                        .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase())
            })
            .ok_or("Invalid Atom digest")?;
        if atom["_source_sha256"] != hash || !versions.contains_key(path) {
            return Err("Atom frames disagree".into());
        }
        if row[1] == hash {
            continue;
        }
        let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
        replace_summary(
            conn,
            path,
            atom,
            containment
                .get(reference)
                .ok_or("Missing Atom containment")?,
            &versions[path],
            hash,
        )?;
        changed = true;
    }
    if changed {
        // Current's native frontier also depends on its Model relation catalog.
        conn.exec("DELETE FROM internal.native_frontier")?;
    }
    Ok(())
}

fn insert(rows: &mut BTreeMap<String, Value>, key: &str, value: Value) -> Result<()> {
    if key.is_empty() || rows.insert(key.to_owned(), value).is_some() {
        return Err("Missing or duplicate Atom frame identity".into());
    }
    Ok(())
}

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

fn replace_summary(
    conn: &Connection,
    path: &str,
    atom: &Value,
    edge: &Value,
    version: &Value,
    hash: &str,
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
        || version[2] != previous["_source_bytes"]
    {
        return Err("Atom change requires broader source admission".into());
    }
    let mut candidate = atom.clone();
    let body = candidate
        .as_object_mut()
        .ok_or("Invalid Atom record")?
        .remove("_content_bytes")
        .ok_or("Missing Atom body")?;
    previous["_source_sha256"] = json!(hash);
    if candidate != previous || body["@"][0] != "bytes" {
        return Err("Atom identity, header, or structure changed".into());
    }
    let encoded = body["@"][1].as_str().ok_or("Invalid Atom body")?;
    let decoded =
        conn.read_params_in_transaction("SELECT decode(from_base64(?))", &[json!(encoded)])?;
    let body = decoded[0][0].as_str().ok_or("Invalid Atom body")?;
    if body.len() != body_before.len() {
        return Err("Atom content change alters size measurements".into());
    }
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
    )
}
