use super::*;
use sha2::{Digest, Sha256};
use std::{fs::File, io::Write, os::unix::fs::FileExt};

const NATIVE_CONTAINMENT: &str = "IS_CONTAINED_BY";
const LEGACY_CONTAINMENT: &str = "CONTAINED_BY";
const INVERSE: &str = "CONTAINS";

type Edge = (String, String, String, String, String, bool);

pub(super) struct Native {
    containment_label: &'static str,
    inverse: BTreeMap<String, Option<String>>,
    edges: BTreeSet<Edge>,
    components: BTreeSet<String>,
    payloads: File,
    offsets: BTreeMap<String, (u64, usize)>,
    cursor: u64,
}

impl Native {
    pub(super) fn load(
        conn: &Connection,
        binding: &crate::typed_publication::Binding,
    ) -> Result<Option<Self>> {
        let Some((label, inverse)) = model_relations(
            conn,
            binding.profile == crate::typed_publication::Profile::ReducedFixture,
        )?
        else {
            return Ok(None);
        };
        Ok(Some(Self {
            containment_label: label,
            inverse,
            edges: BTreeSet::new(),
            components: conn
                .read_in_transaction("SELECT component_id FROM mrt.project_structure")?
                .into_iter()
                .map(|row| row[0].as_str().unwrap_or_default().to_owned())
                .collect(),
            payloads: tempfile::tempfile_in(binding.socket_directory())?,
            offsets: BTreeMap::new(),
            cursor: 0,
        }))
    }

    pub(super) fn spool(&mut self, path: &str, record: &Value, frame: &[u8]) -> Result<Value> {
        self.payloads.write_all(frame)?;
        self.offsets
            .insert(path.to_owned(), (self.cursor, frame.len()));
        self.cursor += frame.len() as u64;
        Ok(json!({
            "source_path":record["source_path"], "id":record["id"], "ref":record["ref"],
            "_exact_ref":record["_exact_ref"], "version":record["version"], "status":record["status"],
            "status_group":record["status_group"], "_source_sha256":record["_source_sha256"],
            "_source_bytes":record["_source_bytes"], "header_json":record["header_json"],
            "relation_edges_json":record["relation_edges_json"],
        }))
    }

    pub(super) fn record(&self, path: &str) -> Result<Value> {
        let (offset, length) = self
            .offsets
            .get(path)
            .ok_or("Missing captured Atom record")?;
        let mut frame = vec![0; *length];
        self.payloads.read_exact_at(&mut frame, *offset)?;
        let (_, atom): (String, Value) = serde_json::from_slice(&frame)?;
        Ok(atom)
    }

    fn label_tables(&self) -> impl Iterator<Item = (&str, String)> {
        self.inverse
            .keys()
            .enumerate()
            .map(|(index, label)| (label.as_str(), format!("edge_{}", index + 1)))
    }

    pub(super) fn create_edges(&self, conn: &Connection) -> Result<()> {
        let mut views = Vec::new();
        for (_, table) in self.label_tables() {
            conn.exec(&format!(
                "CREATE TABLE IF NOT EXISTS internal.{table} AS SELECT * FROM internal.edge_1 WHERE false"
            ))?;
            views.push(format!(
                "SELECT source_kind, source_ref, target_kind, target_ref, relation_type, derived FROM internal.{table}"
            ));
        }
        conn.exec(&format!(
            "CREATE OR REPLACE VIEW main.relations AS {}",
            views.join(" UNION ALL ")
        ))
    }

    pub(super) fn clear_carriers(&self, conn: &Connection) -> Result<()> {
        conn.exec("DELETE FROM stg.atoms; DELETE FROM src.atom_carriers")?;
        self.reset_projection(conn, None)
    }

    fn reset_projection(&self, conn: &Connection, paths: Option<&BTreeSet<&str>>) -> Result<()> {
        conn.execute_write(
            "WITH projected AS (
                SELECT relative_path, filename,
                    CASE WHEN relative_path='.' THEN filename ELSE relative_path || '/' || filename END AS path
                FROM main.atom_schema_issues WHERE issue_category='undeclared_relation'
             )
             DELETE FROM main.atom_schema_issues issue USING projected p
             WHERE issue.relative_path=p.relative_path AND issue.filename=p.filename AND issue_category='undeclared_relation' AND (
               ? OR EXISTS (SELECT 1 FROM unnest(coalesce(?::JSON::VARCHAR[], [])) t(scope)
                   WHERE p.path=scope OR starts_with(p.path, scope || '/'))
                 OR NOT EXISTS (SELECT 1 FROM stg.atoms s WHERE s.admitted AND s.relative_path=p.path)
             )
             ",
            &[json!(paths.is_none()), json!(serde_json::to_string(&paths)?)]
        )?;
        conn.exec(
            "DELETE FROM internal.native_exact_refs; DELETE FROM internal.native_frontier;
             DELETE FROM internal.reference WHERE kind = 'Atom' OR
                 (kind = 'Component' AND ref NOT IN (SELECT component_id FROM mrt.project_structure));
             UPDATE main.component_metrics SET spec_full_kb = 0, spec_body_kb = 0, spec_body_lines = 0,
                spec_full_kb_ratio = 0 / nullif(realization_kb, 0),
                spec_body_kb_ratio = 0 / nullif(realization_kb, 0),
                spec_body_lines_ratio = 0 / nullif(realization_lines, 0)",
        )?;
        for (_, table) in self.label_tables() {
            conn.exec(&format!("DELETE FROM internal.{table}"))?;
        }
        Ok(())
    }

    fn add_edge(&mut self, from: (&str, &str), to: (&str, &str), label: &str) {
        self.edges.insert((
            from.0.into(),
            from.1.into(),
            to.0.into(),
            to.1.into(),
            label.into(),
            false,
        ));
        if let Some(inverse) = &self.inverse[label] {
            self.edges.insert((
                to.0.into(),
                to.1.into(),
                from.0.into(),
                from.1.into(),
                inverse.clone(),
                true,
            ));
        }
    }

    pub(super) fn collect(
        &mut self,
        conn: &Connection,
        atoms: &BTreeMap<String, Value>,
        containment: &BTreeMap<String, Value>,
        versions: &BTreeMap<String, Value>,
        prefix: &str,
        paths: Option<&BTreeSet<&str>>,
    ) -> Result<()> {
        for (path, atom) in atoms {
            let (reference, _) = identity(atom, prefix)?;
            let edge = containment
                .get(reference)
                .ok_or("Missing Atom containment")?;
            let target = edge["target_ref"]
                .as_str()
                .ok_or("Missing containment target")?;
            let kind = edge["target_kind"]
                .as_str()
                .ok_or("Missing containment target kind")?;
            let header = &atom["header_json"];
            let container = header
                .get("container")
                .unwrap_or(&header["context"]["container"]);
            if edge["source_kind"] != "Atom"
                || edge["source_ref"] != reference
                || edge["relation_type"] != "CONTAINED_BY"
                || edge["derived"] != false
                || !match kind {
                    "Atom" => {
                        projection::reference_kind(target)? == "Atom"
                            && container["atom"] == target
                            && target != reference
                    }
                    "Component" => {
                        projection::reference_kind(target)? == "Component"
                            && (self.components.contains(target)
                                || (atom["status_group"] != "Current"
                                    && container["component"] == target))
                    }

                    _ => false,
                }
                || versions[path][2] != atom["_source_bytes"]
                || !atom["relation_edges_json"]
                    .as_array()
                    .is_some_and(Vec::is_empty)
            {
                return Err(
                    format!("Unsupported captured Atom containment or evidence at {path}").into(),
                );
            }
            projection::file_size(atom)?;
            self.add_edge(("Atom", reference), (kind, target), self.containment_label);
            let Some(relations) = atom["header_json"].get("relations") else {
                continue;
            };
            let relations = relations
                .as_object()
                .ok_or("Invalid authored Relation map")?;
            let (citation, derived) = if self.inverse.get("IS_REFERENCE").and_then(Option::as_deref)
                == Some("HAS_REFERENCE")
            {
                ("IS_REFERENCE", "HAS_REFERENCE")
            } else {
                ("HAS_REFERENCE", "IS_REFERENCE_FOR")
            };
            let has_citation = self.inverse.contains_key(citation);
            if has_citation && relations.contains_key(derived) {
                return Err(format!("Native relation {derived} is derived").into());
            }
            let report = paths.is_none_or(|paths| super::delta::covered(path, paths));
            let mut undeclared = BTreeSet::new();
            for (label, targets) in relations {
                let label = if has_citation && label == "REFERENCES" {
                    citation
                } else {
                    self.authored_label(label)
                };
                for value in targets
                    .as_array()
                    .ok_or("Invalid authored Relation targets")?
                {
                    let target = value
                        .as_str()
                        .filter(|value| !value.is_empty())
                        .ok_or("Invalid authored Relation target")?;
                    let kind = projection::reference_kind(target)?;
                    if self.inverse.contains_key(label) {
                        self.add_edge(("Atom", reference), (kind, target), label);
                    } else if report {
                        undeclared.insert(label);
                    }
                }
            }
            let (directory, filename) = path.rsplit_once('/').unwrap_or((".", path));
            for label in undeclared {
                conn.execute_write(
                            "INSERT INTO main.atom_schema_issues VALUES (?, ?, ?, 'undeclared_relation', 'relations', ?, NULL, ?)",
                            &[atom["_exact_ref"].clone(), json!(directory), json!(filename), json!(label),
                                json!(format!("Undeclared native relation: {label}"))],
                )?;
            }
        }
        Ok(())
    }

    fn authored_label<'a>(&self, label: &'a str) -> &'a str {
        if self.inverse.contains_key(label) {
            return label;
        }
        match label {
            "ADVANCES" if self.inverse.contains_key("SERVES") => "SERVES",
            "IS_ADVANCED_BY" if self.inverse.contains_key("IS_SERVED_BY") => "IS_SERVED_BY",
            "REFINES" if self.inverse.contains_key("CONTRIBUTES_TO") => "CONTRIBUTES_TO",
            "IS_REFINED_BY" | "RECEIVES_CONTRIBUTION_FROM"
                if self.inverse.contains_key("HAS_CONTRIBUTION") =>
            {
                "HAS_CONTRIBUTION"
            }
            "IS_REFINED_BY" if self.inverse.contains_key("RECEIVES_CONTRIBUTION_FROM") => {
                "RECEIVES_CONTRIBUTION_FROM"
            }
            other => other,
        }
    }

    pub(super) fn persist_edges(&self, conn: &Connection) -> Result<()> {
        for (label, table) in self.label_tables() {
            let mut batch = Vec::new();
            for edge in self.edges.iter().filter(|edge| edge.4 == label) {
                batch.push(edge);
                if batch.len() == 1000 {
                    insert_edges(conn, &table, &batch)?;
                    batch.clear();
                }
            }
            if !batch.is_empty() {
                insert_edges(conn, &table, &batch)?;
            }
        }
        conn.exec(
            "INSERT OR IGNORE INTO internal.reference
             SELECT kind, ref, sha256(json_object('kind', kind, 'ref', ref)::VARCHAR)
             FROM (SELECT source_kind kind, source_ref ref FROM main.relations
                UNION SELECT target_kind kind, target_ref ref FROM main.relations)
             WHERE ref IS NOT NULL",
        )
    }

    pub(super) fn refresh_staged(
        &mut self,
        conn: &Connection,
        prefix: &str,
        paths: &BTreeSet<&str>,
    ) -> Result<()> {
        self.reset_projection(conn, Some(paths))?;
        let mut headers = header_projection::Headers::start(conn)?;
        let mut references = BTreeSet::new();
        let mut after = Value::Null;
        loop {
            let mut atoms = BTreeMap::new();
            let mut containment = BTreeMap::new();
            let mut versions = BTreeMap::new();
            // Bound each page by rows and source bytes. An admitted record may fill a page alone.
            conn.scan_in_transaction(
                "WITH candidates AS (
                    SELECT relative_path, strlen(relative_path) + strlen(parsed::VARCHAR)
                         + strlen(containment::VARCHAR)
                         + coalesce(strlen(to_json(observed_version)::VARCHAR), 0) AS bytes
                    FROM stg.atoms JOIN src.atom_carriers USING (relative_path)
                    WHERE admitted AND (?::VARCHAR IS NULL OR relative_path > ?)
                    ORDER BY relative_path LIMIT 256
                 ), page AS (
                    SELECT relative_path FROM candidates
                    QUALIFY sum(bytes) OVER (ORDER BY relative_path ROWS UNBOUNDED PRECEDING) <= 2097152
                         OR row_number() OVER (ORDER BY relative_path) = 1
                 )
                 SELECT relative_path,
                    json_merge_patch(parsed, '{\"content_properties_json\":null,\"hash\":null}'::JSON)::VARCHAR,
                    containment::VARCHAR, observed_version
                 FROM page JOIN stg.atoms USING (relative_path)
                           JOIN src.atom_carriers USING (relative_path)
                 ORDER BY relative_path",
                &[after.clone(), after.clone()],
                |row| {
                    let path = row[0].as_str().ok_or("Missing committed Atom path")?;
                    let atom: Value =
                        serde_json::from_str(row[1].as_str().ok_or("Missing committed Atom")?)?;
                    let edge: Value =
                        serde_json::from_str(row[2].as_str().ok_or("Missing committed containment")?)?;
                    let reference = atom["ref"].as_str().ok_or("Missing committed reference")?;
                    if reference.is_empty() || !references.insert(reference.to_owned()) {
                        return Err("Missing or duplicate Atom frame identity".into());
                    }
                    insert(&mut containment, reference, edge)?;
                    insert(&mut atoms, path, atom)?;
                    insert(&mut versions, path, row[3].clone())?;
                    Ok(())
                },
            )?;
            let Some(path) = atoms.last_key_value().map(|(path, _)| path) else {
                break;
            };
            after = json!(path);
            self.collect(conn, &atoms, &containment, &versions, prefix, Some(paths))?;
            headers.add(conn, &atoms)?;
        }
        self.persist_edges(conn)?;
        header_projection::publish(conn, headers, Some(paths))?;
        conn.exec(include_str!("native_metadata.sql"))
    }

    pub(super) fn materialize(
        &self,
        conn: &Connection,
        atoms: &BTreeMap<String, Value>,
        containment: &BTreeMap<String, Value>,
        versions: &BTreeMap<String, Value>,
        hashes: &BTreeMap<String, Value>,
    ) -> Result<()> {
        let mut batch = Vec::new();
        let mut bytes = 0;
        for (path, index) in atoms {
            let reference = index["ref"].as_str().ok_or("Invalid Atom reference")?;
            let mut atom = self.record(path)?;
            let body = atom
                .as_object_mut()
                .ok_or("Invalid Atom record")?
                .remove("_content_bytes")
                .ok_or("Missing Atom body")?;
            let encoded = body["@"][1]
                .as_str()
                .filter(|_| body["@"][0] == "bytes")
                .ok_or("Invalid Atom body")?;
            bytes += self.offsets[path].1;
            batch.push(json!([
                path,
                hashes[path],
                versions[path],
                atom["id"],
                atom["_exact_ref"],
                atom["status_group"],
                atom,
                encoded,
                containment[reference]
            ]));
            if bytes >= 2 * 1024 * 1024 {
                stage_batch(conn, &batch)?;
                batch.clear();
                bytes = 0;
            }
        }
        if !batch.is_empty() {
            stage_batch(conn, &batch)?;
        }
        let mut headers = header_projection::Headers::start(conn)?;
        headers.add(conn, atoms)?;
        header_projection::publish(conn, headers, None)?;
        conn.exec(include_str!("native_metadata.sql"))
    }
}

type Inverses = BTreeMap<String, Option<String>>;

fn model_relations(conn: &Connection, fixture: bool) -> Result<Option<(&'static str, Inverses)>> {
    let rows = conn.read_in_transaction(
            "SELECT json_extract(model, '$.bindings.endpoints')::VARCHAR FROM ontology.applicable_model",
        )?;
    let [row] = rows.as_slice() else {
        return Err("Committed Model relation catalog is unavailable".into());
    };
    let endpoints: Value =
        serde_json::from_str(row[0].as_str().ok_or("Invalid Model relation catalog")?)?;
    let map = endpoints
        .as_object()
        .ok_or("Invalid Model relation catalog")?;
    let containment = if map.contains_key(NATIVE_CONTAINMENT) {
        NATIVE_CONTAINMENT
    } else if fixture {
        return Ok(None);
    } else if map.contains_key(LEGACY_CONTAINMENT) {
        LEGACY_CONTAINMENT
    } else {
        return Err("Admitted Model lacks containment relations".into());
    };
    let mut inverse = BTreeMap::new();
    for (name, value) in map {
        if name.is_empty()
            || !name
                .bytes()
                .all(|byte| byte.is_ascii_uppercase() || byte.is_ascii_digit() || byte == b'_')
        {
            return Err("Unsupported Model relation label".into());
        }
        let reversed = value[1]
            .as_bool()
            .ok_or("Invalid Model relation orientation")?;
        let field = if reversed {
            "relation_name"
        } else {
            "inverse_alias"
        };
        let paired = value[0][field].as_str();
        if paired.is_some_and(|other| other == name || !map.contains_key(other)) {
            return Err("Unsupported Model relation inverse".into());
        }
        inverse.insert(name.to_owned(), paired.map(str::to_owned));
    }
    if inverse.get(containment).and_then(Option::as_deref) != Some(INVERSE)
        || inverse.get(INVERSE).and_then(Option::as_deref) != Some(containment)
        || inverse.iter().any(|(name, other)| {
            other
                .as_ref()
                .is_some_and(|other| inverse[other].as_ref() != Some(name))
        })
    {
        return Err("Invalid Model relation inverses".into());
    }
    Ok(Some((containment, inverse)))
}

pub(crate) fn graph_edges(
    conn: &Connection,
    admitted: Option<&crate::typed_publication::Binding>,
) -> Result<Vec<(String, String)>> {
    if let Some(binding) = admitted
        && let Some((_, inverse)) = model_relations(
            conn,
            binding.profile == crate::typed_publication::Profile::ReducedFixture,
        )?
    {
        return Ok(inverse
            .into_keys()
            .enumerate()
            .map(|(index, label)| (label, format!("edge_{}", index + 1)))
            .collect());
    }
    Ok(vec![
        ("CONTAINED_BY".into(), "edge_1".into()),
        ("CONTAINS".into(), "edge_2".into()),
        ("REFERENCES".into(), "edge_3".into()),
    ])
}

fn stage_batch(conn: &Connection, batch: &[Value]) -> Result<()> {
    let rows = json!(serde_json::to_string(batch)?);
    conn.execute_write(
        "INSERT INTO src.atom_carriers
         SELECT r->>0, r->>1, (r->2)::BIGINT[], NULL, NULL FROM unnest(?::JSON[]) t(r)",
        std::slice::from_ref(&rows),
    )?;
    conn.execute_write(
        "INSERT INTO stg.atoms
         SELECT r->>0, r->>3, r->>4, r->>5, r->6, encode(decode(from_base64(r->>7))), r->8, true
         FROM unnest(?::JSON[]) t(r)",
        &[rows],
    )
}

pub(super) fn manifest_summary(conn: &Connection, atom: &Value) -> Result<String> {
    let encoded = atom["_content_bytes"]["@"][1]
        .as_str()
        .ok_or("Invalid Manifest body")?;
    let rows =
        conn.read_params_in_transaction("SELECT decode(from_base64(?))", &[json!(encoded)])?;
    let text = rows[0][0].as_str().ok_or("Invalid Manifest body")?;
    let record = atom["content_properties_json"]
        .as_array()
        .ok_or("Invalid Manifest sections")?
        .iter()
        .find(|record| record["property_path"] == json!(["summary"]))
        .ok_or("Missing Manifest Summary")?;
    let start = record["_body_start_line"]
        .as_u64()
        .ok_or("Invalid Manifest Summary start")? as usize;
    let end = record["_end_line"]
        .as_u64()
        .ok_or("Invalid Manifest Summary end")? as usize;
    let lines: Vec<_> = text.split_inclusive('\n').collect();
    Ok(lines
        .get(start..end)
        .ok_or("Invalid Manifest Summary span")?
        .concat()
        .trim()
        .to_owned())
}

fn identity<'a>(atom: &'a Value, prefix: &str) -> Result<(&'a str, &'a str)> {
    let id = atom["id"].as_str().ok_or("Missing Atom identifier")?;
    let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
    let exact = atom["_exact_ref"]
        .as_str()
        .ok_or("Missing exact Atom reference")?;
    let header = &atom["header_json"];
    let family = id
        .strip_prefix(prefix)
        .and_then(|rest| rest.strip_prefix('-'))
        .and_then(|rest| rest.split_once('-'))
        .map(|(family, _)| family)
        .ok_or("Atom identifier is outside the admitted Project")?;
    let expected_family = match family {
        "S" => "SPEC",
        "T" => "TKT",
        "C" | "P" => "PROJECT_CONFIG",
        _ => return Err("Unsupported Atom family".into()),
    };
    let authored_id = header["atom_id"]
        .as_str()
        .or_else(|| header["identity"]["atom_id"].as_str())
        .or_else(|| header["identity"]["id"].as_str());
    let version = atom["version"]
        .as_u64()
        .filter(|n| *n > 0)
        .ok_or("Invalid Atom revision")?;
    let draft = atom["status_group"] == "Draft";
    let expected_exact = format!("{id}@{version}{}", if draft { "-draft" } else { "" });
    if (!header["atom_family"].is_null() && header["atom_family"] != expected_family)
        || authored_id != Some(id)
        || header["state"]["version"] != version
        || exact != expected_exact
        || reference
            != if atom["status_group"] == "Current" {
                id
            } else {
                exact
            }
    {
        return Err("Unsupported Atom identity or carrier revision".into());
    }
    Ok((reference, exact))
}

fn insert_edges(conn: &Connection, table: &str, batch: &[&Edge]) -> Result<()> {
    let rows = batch.iter().map(|(source_kind, source_ref, target_kind, target_ref, relation_type, derived)| {
        let value = json!({"source_kind":source_kind, "source_ref":source_ref, "target_kind":target_kind,
            "target_ref":target_ref, "relation_type":relation_type, "derived":derived});
        json!([source_kind, source_ref, target_kind, target_ref, relation_type, derived, format!("{:x}", Sha256::digest(value.to_string()))])
    }).collect::<Vec<_>>();
    conn.execute_write(
        &format!("INSERT INTO internal.{table} SELECT r->>0, r->>1, r->>2, r->>3, r->>4, (r->>5)::BOOLEAN, r->>6
            FROM unnest(?::JSON[]) t(r)"),
        &[json!(serde_json::to_string(&rows)?)],
    )
}
