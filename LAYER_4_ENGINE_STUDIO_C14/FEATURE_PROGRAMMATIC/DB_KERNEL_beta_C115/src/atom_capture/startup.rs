use super::*;

pub(super) fn initialize(
    conn: &Connection,
    generation: &str,
    instance: &str,
    model: &str,
    manifest: &Value,
    edge: &Value,
    summary: &str,
) -> Result<()> {
    let digest = manifest["_source_sha256"]
        .as_str()
        .filter(|digest| valid_digest(digest))
        .ok_or("Invalid startup Manifest digest")?;
    let component = edge["target_ref"]
        .as_str()
        .filter(|id| {
            id.strip_prefix('C').is_some_and(|digits| {
                !digits.is_empty() && digits.bytes().all(|digit| digit.is_ascii_digit())
            })
        })
        .ok_or("Invalid startup Component")?;
    conn.exec(include_str!("startup.sql"))?;
    prepare_diagnostics(conn)?;
    conn.execute_write(
        "INSERT INTO internal.reference VALUES ('Component', ?, sha256(?))",
        &[
            json!(component),
            json!(json!({"kind":"Component","ref":component}).to_string()),
        ],
    )?;
    conn.execute_write(
        "INSERT INTO main.components VALUES (?, ?, NULL, NULL, NULL, NULL, ?, ?, [], false, NULL)",
        &[
            json!(component),
            json!(summary),
            manifest["_exact_ref"].clone(),
            manifest["source_path"].clone(),
        ],
    )?;
    conn.exec(
        "INSERT INTO main.component_metrics SELECT 'C00', kind, 0, 0, 0, 0, 0, NULL, NULL, NULL
         FROM (VALUES ('implementation'), ('test_code'), ('test_assets'), ('tests'),
                      ('implementation_and_tests')) t(kind)",
    )?;
    conn.execute_write(
        "INSERT INTO ops.source_generations VALUES ('atoms', ?::UUID, ?, ?, 'full', 0, 0, 0, ['.'], [])",
        &[json!(generation), json!(digest), json!(model)],
    )?;
    for sql in [
        "INSERT INTO ops.realization_source_generation VALUES
         ('realization', ?::UUID, ?, ?, ?, 'full', [], [], [], [], [], 0, true, 0, current_timestamp)",
        "INSERT INTO ops.realization_binding_generation VALUES
         ('realization_bindings', ?::UUID, ?, ?, ?, [], 0, true)",
    ] {
        conn.execute_write(sql, &[json!(generation), json!(instance), json!(digest), json!(model)])?;
    }
    Ok(())
}

pub(crate) fn seed_components(conn: &Connection) -> Result<()> {
    conn.exec("INSERT INTO internal.reference
        SELECT 'Component', component_id, sha256(component_id) FROM mrt.project_structure c
        WHERE NOT EXISTS (SELECT 1 FROM internal.reference r WHERE r.kind='Component' AND r.ref=c.component_id)")?;
    conn.exec(
        "INSERT INTO main.components
        SELECT component_id, json_extract_string(fields, '$.name'), parent,
            try_cast(json_extract(fields, '$.layer') AS BIGINT),
            try_cast(json_extract(fields, '$.lens_whitelist') AS VARCHAR[]),
            json_extract(fields, '$.boundaries'), ref, source_path, [], false, NULL
        FROM mrt.project_structure c
        WHERE NOT EXISTS (SELECT 1 FROM main.components m WHERE m.component_id=c.component_id)",
    )?;
    conn.exec("INSERT INTO main.component_metrics
        SELECT component_id, kind, 0, 0, 0, 0, 0, NULL, NULL, NULL
        FROM mrt.project_structure c CROSS JOIN
        (VALUES ('implementation'), ('test_code'), ('test_assets'), ('tests'), ('implementation_and_tests')) t(kind)
        WHERE NOT EXISTS (SELECT 1 FROM main.component_metrics m WHERE m.component_id=c.component_id AND m.denominator=t.kind)")
}

pub(crate) fn register_graph(conn: &Connection, labels: &[(String, String)]) -> Result<()> {
    let edges: Vec<String> = labels.iter().filter(|(label, _)| !label.eq_ignore_ascii_case("imports")).map(|(label, table)| format!(
        "internal.{table} SOURCE KEY (source_kind, source_ref) REFERENCES internal.reference(kind, ref)
        DESTINATION KEY (target_kind, target_ref) REFERENCES internal.reference(kind, ref) LABEL \"{label}\"",
    )).collect();
    conn.exec(&format!("CREATE PROPERTY GRAPH anechoic VERTEX TABLES (
        internal.reference LABEL Reference, import_nodes LABEL ImportNode
    ) EDGE TABLES (
        {},
        import_edges SOURCE KEY (source_key) REFERENCES import_nodes(node_key)
            DESTINATION KEY (target_key) REFERENCES import_nodes(node_key) LABEL Imports,
        realization_internal.package_tests SOURCE KEY (source_key) REFERENCES import_nodes(node_key)
            DESTINATION KEY (target_key) REFERENCES import_nodes(node_key) LABEL TESTS,
        realization_internal.package_tested_by SOURCE KEY (source_key) REFERENCES import_nodes(node_key)
            DESTINATION KEY (target_key) REFERENCES import_nodes(node_key) LABEL IS_TESTED_BY,
        realization_internal.component_tests SOURCE KEY (source_key) REFERENCES import_nodes(node_key)
            DESTINATION KEY (target_kind, target_key) REFERENCES internal.reference(kind, ref) LABEL TESTS_COMPONENT,
        realization_internal.component_tested_by SOURCE KEY (source_kind, source_key) REFERENCES internal.reference(kind, ref)
            DESTINATION KEY (target_key) REFERENCES import_nodes(node_key) LABEL COMPONENT_IS_TESTED_BY
    )", edges.join(", ")))
}

pub(crate) fn prepare_diagnostics(conn: &Connection) -> Result<()> {
    conn.exec(include_str!("startup_diagnostics.sql"))
}

#[derive(serde::Deserialize, serde::Serialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Selection {
    pub(crate) root: std::path::PathBuf,
    control_root: std::path::PathBuf,
    pub(crate) control_relative: std::path::PathBuf,
    pub(crate) instance_id: String,
    project_name: String,
    pub(crate) project_prefix: String,
    pub(crate) manifest_path: std::path::PathBuf,
    pub(crate) manifest_ref: String,
    pub(crate) manifest_sha256: String,
    #[serde(default, rename = "parameters")]
    parameters: BTreeMap<String, Value>,
    host_root: Option<std::path::PathBuf>,
    pub(crate) structure_snapshot: Option<std::path::PathBuf>,
}

pub fn capture_root(model: &str) -> Result<&Path> {
    let path = Path::new(model);
    if !path.is_absolute()
        || path
            .components()
            .any(|part| part == std::path::Component::ParentDir)
    {
        return Err("Invalid startup Model path".into());
    }
    let parent = path.parent().ok_or("Capture Model has no Project root")?;
    if parent.ends_with(".anechoic_tmp/manifest_runtime") {
        return parent
            .parent()
            .and_then(Path::parent)
            .ok_or_else(|| "Capture Model has no Project root".into());
    }
    Ok(parent)
}

impl Selection {
    pub(crate) fn check_observed_schema_mode(&self) -> Result<()> {
        let Some(runtime) = self.parameters.get("runtime") else {
            return Ok(());
        };
        let runtime = runtime
            .as_object()
            .ok_or("Invalid Project Runtime settings")?;
        let settings = runtime
            .get("iwe_console")
            .or_else(|| runtime.get("workbench"));
        if let Some(settings) = settings
            && let Some(mode) = settings
                .as_object()
                .ok_or("Invalid Workbench settings")?
                .get("schema_mode")
            && mode.as_u64() != Some(2)
        {
            return Err("Selected C115 requires observed Header schema mode 2".into());
        }
        Ok(())
    }

    pub fn check_binding(&self, instance: &str, root: &Path, model: &str) -> Result<()> {
        use std::path::Component;
        if self.instance_id != instance
            || self.root != root
            || !matches!(
                self.control_relative.components().next(),
                Some(Component::Normal(_))
            )
            || self.control_relative.components().count() != 1
            || self.control_root != root.join(&self.control_relative)
            || !(self.manifest_path.parent() == Some(root)
                || self.manifest_path.parent() == Some(&self.control_root))
            || self
                .host_root
                .as_ref()
                .is_some_and(|path| !path.is_absolute())
            || self
                .structure_snapshot
                .as_ref()
                .is_some_and(|path| path != &Path::new(model).join("structure.json"))
            || self.project_name.trim().is_empty()
            || !valid_digest(&self.manifest_sha256)
        {
            return Err("Startup selection Project or Model binding differs".into());
        }
        Ok(())
    }

    pub fn check_manifest(&self, atoms: &BTreeMap<String, Value>) -> Result<()> {
        let path = self
            .manifest_path
            .strip_prefix(&self.root)?
            .to_str()
            .ok_or("Invalid startup Manifest path")?;
        validate_path(path, false)?;
        let atom = atoms
            .get(path)
            .ok_or("Startup selection Manifest is absent")?;
        let prefix = atom["id"]
            .as_str()
            .and_then(|id| id.rsplit_once("-S-"))
            .map(|(prefix, _)| prefix);
        if prefix != Some(&self.project_prefix)
            || atom["header_json"]["context"]["template"] != "project_manifest"
            || atom["status_group"] != "Current"
            || atom["_exact_ref"] != self.manifest_ref
            || atom["_source_sha256"] != self.manifest_sha256
        {
            return Err("Startup selection Manifest binding differs".into());
        }
        Ok(())
    }
}

#[derive(serde::Deserialize, serde::Serialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct StatusDomains {
    #[serde(rename = "C")]
    c: Vec<String>,
    #[serde(rename = "P")]
    p: Vec<String>,
    #[serde(rename = "S")]
    s: Vec<String>,
    #[serde(rename = "T")]
    t: Vec<String>,
}

impl StatusDomains {
    pub fn from_header(raw: &[u8]) -> Result<Option<Self>> {
        let (field, mut domains): (&str, Option<Self>) = serde_json::from_slice(raw)?;
        if field != "status_domains" {
            return Err("Unsupported Atom capture header".into());
        }
        if let Some(domains) = &mut domains {
            domains.normalize()?;
        }
        Ok(domains)
    }

    pub(crate) fn normalize(&mut self) -> Result<()> {
        for family in [&mut self.c, &mut self.p, &mut self.s, &mut self.t] {
            family.sort();
            if family.is_empty()
                || family.windows(2).any(|pair| pair[0] == pair[1])
                || family
                    .iter()
                    .any(|value| value.is_empty() || value.trim() != value)
            {
                return Err("Invalid Atom capture Status domain".into());
            }
        }
        Ok(())
    }

    pub fn check_atom(&self, atom: &Value) -> Result<()> {
        let mut id = atom["id"].as_str().unwrap_or_default().rsplitn(3, '-');
        let number = id.next().unwrap_or_default();
        let family = match id.next() {
            Some("C") => &self.c,
            Some("P") => &self.p,
            Some("S") => &self.s,
            Some("T") => &self.t,
            _ => return Err("Unknown Atom Status family".into()),
        };
        let status = atom["status"].as_str().ok_or("Missing Atom Status")?;
        let group = match status {
            "draft" => "Draft",
            "archived" => "Archived",
            _ => "Current",
        };
        if number.is_empty()
            || !number.bytes().all(|byte| byte.is_ascii_digit())
            || id.next().is_none_or(str::is_empty)
            || !family.iter().any(|admitted| admitted == status)
            || atom["status_group"] != group
            || atom["header_json"]["state"]["status"] != status
        {
            return Err("Atom Status is outside its capture family domain".into());
        }
        Ok(())
    }
}
