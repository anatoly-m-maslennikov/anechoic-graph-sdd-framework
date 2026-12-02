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

pub(crate) fn register_graph(conn: &Connection) -> Result<()> {
    conn.exec("CREATE PROPERTY GRAPH anechoic VERTEX TABLES (
        internal.reference LABEL Reference, import_nodes LABEL ImportNode
    ) EDGE TABLES (
        internal.edge_1 SOURCE KEY (source_kind, source_ref) REFERENCES internal.reference(kind, ref)
            DESTINATION KEY (target_kind, target_ref) REFERENCES internal.reference(kind, ref) LABEL CONTAINED_BY,
        internal.edge_2 SOURCE KEY (source_kind, source_ref) REFERENCES internal.reference(kind, ref)
            DESTINATION KEY (target_kind, target_ref) REFERENCES internal.reference(kind, ref) LABEL CONTAINS,
        internal.edge_3 SOURCE KEY (source_kind, source_ref) REFERENCES internal.reference(kind, ref)
            DESTINATION KEY (target_kind, target_ref) REFERENCES internal.reference(kind, ref) LABEL \"REFERENCES\",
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
    )")
}

pub(crate) fn prepare_diagnostics(conn: &Connection) -> Result<()> {
    conn.exec(include_str!("startup_diagnostics.sql"))
}
