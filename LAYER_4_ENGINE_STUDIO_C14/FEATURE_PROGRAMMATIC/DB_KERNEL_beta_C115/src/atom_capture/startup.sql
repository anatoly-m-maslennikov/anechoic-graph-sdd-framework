-- Schema for cold, disposable startup with the supported capture fields.

CREATE SCHEMA IF NOT EXISTS src;
CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS ops;

CREATE SCHEMA internal;
CREATE SCHEMA realization_internal;
CREATE SCHEMA _anechoic_import_cache;

CREATE TABLE internal.edge_1(
    source_kind VARCHAR, source_ref VARCHAR, target_kind VARCHAR, target_ref VARCHAR,
    relation_type VARCHAR NOT NULL, derived BOOLEAN NOT NULL, hash VARCHAR NOT NULL
);
CREATE TABLE internal.edge_2(
    source_kind VARCHAR, source_ref VARCHAR, target_kind VARCHAR, target_ref VARCHAR,
    relation_type VARCHAR NOT NULL, derived BOOLEAN NOT NULL, hash VARCHAR NOT NULL
);
CREATE TABLE internal.edge_3(
    source_kind VARCHAR, source_ref VARCHAR, target_kind VARCHAR, target_ref VARCHAR,
    relation_type VARCHAR NOT NULL, derived BOOLEAN NOT NULL, hash VARCHAR NOT NULL
);

CREATE TABLE internal.native_exact_refs(reference VARCHAR, exact_ref VARCHAR);

CREATE TABLE internal.native_frontier(frontier VARCHAR NOT NULL);

CREATE TABLE internal.reference(kind VARCHAR,
    "ref" VARCHAR,
    hash VARCHAR NOT NULL, PRIMARY KEY(kind, "ref"));

CREATE TABLE atoms(relative_path VARCHAR,
    filename VARCHAR, status_group VARCHAR NOT NULL,
    reference VARCHAR, "header.atom_family" VARCHAR, "header.atom_id" VARCHAR, "header.container.component" VARCHAR, "header.context.container" JSON, "header.context.container.component" VARCHAR, "header.context.lens" VARCHAR, "header.context.template" VARCHAR, "header.identity.atom_id" VARCHAR, "header.state.status" VARCHAR, "header.state.updated_at" VARCHAR, "header.state.version" BIGINT, "header.tier" BIGINT, "content.summary" VARCHAR, "header.relations" JSON NOT NULL,
    hash VARCHAR NOT NULL, PRIMARY KEY(relative_path, filename));

CREATE TABLE component_metrics(component_id VARCHAR,
    denominator VARCHAR, spec_full_kb DOUBLE, spec_body_kb DOUBLE, spec_body_lines BIGINT, realization_kb DOUBLE, realization_lines BIGINT, spec_full_kb_ratio DOUBLE, spec_body_kb_ratio DOUBLE, spec_body_lines_ratio DOUBLE);

CREATE TABLE component_seeds(seed_id VARCHAR, parent_component_id VARCHAR, manifest_ref VARCHAR,
    purpose VARCHAR, has_solution BOOLEAN);

CREATE TABLE components(component_id VARCHAR,
    "name" VARCHAR, parent_component_id VARCHAR,
    layer BIGINT, lens_whitelist VARCHAR[],
    boundaries JSON, manifest_ref VARCHAR, manifest_path VARCHAR, purpose_refs VARCHAR[], has_contract BOOLEAN,
    purpose VARCHAR);

CREATE TABLE scope_units("name" VARCHAR PRIMARY KEY, scope_unit_id VARCHAR UNIQUE, parent_name VARCHAR, declared_label VARCHAR,
    ordered BOOLEAN NOT NULL, order_number BIGINT, declaration_source_path VARCHAR NOT NULL UNIQUE, declaration_version BIGINT NOT NULL,
    relations JSON NOT NULL,
    hash VARCHAR NOT NULL);

CREATE TABLE ops.source_generations("scope" VARCHAR PRIMARY KEY,
    generation UUID NOT NULL, manifest_sha256 VARCHAR NOT NULL, model_sha256 VARCHAR, capture_mode VARCHAR NOT NULL, carrier_count BIGINT NOT NULL, parsed_count BIGINT NOT NULL, issue_count BIGINT NOT NULL,
    coverage VARCHAR[],
    "deferred" VARCHAR[]);

CREATE TABLE src.atom_carriers(relative_path VARCHAR PRIMARY KEY, sha256 VARCHAR, observed_version BIGINT[], classified_template VARCHAR, read_error VARCHAR);

CREATE TABLE stg.atoms(relative_path VARCHAR PRIMARY KEY, atom_id VARCHAR NOT NULL, exact_ref VARCHAR NOT NULL, status_group VARCHAR NOT NULL,
    parsed JSON NOT NULL,
    body BLOB NOT NULL,
    containment JSON NOT NULL,
    admitted BOOLEAN DEFAULT(true));

CREATE TABLE _anechoic_import_cache.sites(path VARCHAR,
    ordinal INTEGER,
    module VARCHAR NOT NULL,
    "name" VARCHAR,
    "level" INTEGER NOT NULL,
    line INTEGER NOT NULL,
    "column" INTEGER NOT NULL, type_only BOOLEAN NOT NULL, previous_image BOOLEAN NOT NULL, PRIMARY KEY(path, ordinal));

CREATE TABLE _anechoic_import_cache.sources(path VARCHAR PRIMARY KEY,
    "language" VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    signature VARCHAR NOT NULL, error_message VARCHAR);

CREATE TABLE _anechoic_import_cache."version"("version" INTEGER NOT NULL);

CREATE TABLE boundary_declarations(owner_kind VARCHAR NOT NULL, owner_id VARCHAR NOT NULL, node_key VARCHAR, parent_id VARCHAR, relative_path VARCHAR, spec_ref VARCHAR NOT NULL,
    layer BIGINT,
    code JSON,
    state JSON,
    io JSON);

CREATE TABLE call_sites(occurrence_key VARCHAR PRIMARY KEY, source_key VARCHAR NOT NULL, target_key VARCHAR, relative_path VARCHAR NOT NULL,
    line BIGINT NOT NULL,
    "column" BIGINT NOT NULL, written_target VARCHAR NOT NULL,
    transport VARCHAR NOT NULL, resolution_status VARCHAR NOT NULL, caller_component VARCHAR, caller_runtime VARCHAR, provider_component VARCHAR, provider_runtime VARCHAR, interface_name VARCHAR);

CREATE TABLE code_access_findings(source_key VARCHAR NOT NULL, relative_path VARCHAR NOT NULL,
    line BIGINT,
    "column" BIGINT, written_specifier VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    reason VARCHAR NOT NULL);

CREATE TABLE implementation_rmedo(owner_path VARCHAR, sidecar_path VARCHAR, entry_kind VARCHAR, atom_id VARCHAR,
    "version" INTEGER);

CREATE TABLE import_edges(source_key VARCHAR, target_key VARCHAR, occurrence_key VARCHAR,
    derived BOOLEAN NOT NULL, PRIMARY KEY(source_key, target_key, occurrence_key));

CREATE TABLE import_nodes(node_key VARCHAR PRIMARY KEY,
    kind VARCHAR NOT NULL,
    "language" VARCHAR, relative_path VARCHAR, scan_status VARCHAR, package_key VARCHAR, package_type VARCHAR);

CREATE TABLE import_read_issues(relative_path VARCHAR PRIMARY KEY, error_message VARCHAR NOT NULL);

CREATE TABLE module_imports(occurrence_key VARCHAR PRIMARY KEY, source_key VARCHAR NOT NULL, target_key VARCHAR, written_specifier VARCHAR NOT NULL,
    line BIGINT,
    "column" BIGINT, resolution_status VARCHAR NOT NULL, type_only BOOLEAN NOT NULL);

CREATE TABLE package_audit(package_key VARCHAR, relative_path VARCHAR, has_internal BOOLEAN, has_public BOOLEAN, has_spec_bind BOOLEAN, binding_status VARCHAR, all_pins_active BOOLEAN, pin_issues JSON, contract_ref VARCHAR, contract_covered BOOLEAN, test_issue VARCHAR, component_contracts JSON);

CREATE TABLE state_effect_findings(source_key VARCHAR, relative_path VARCHAR,
    "language" VARCHAR,
    "action" VARCHAR,
    line BIGINT,
    "input" JSON,
    status VARCHAR, dead_end BOOLEAN,
    events JSON,
    violations JSON,
    detail VARCHAR);

CREATE TABLE test_edges(source_key VARCHAR, target_key VARCHAR, PRIMARY KEY(source_key, target_key));

CREATE TABLE tested_by_edges(source_key VARCHAR, target_key VARCHAR, PRIMARY KEY(source_key, target_key));

CREATE TABLE ops.realization_binding_generation("scope" VARCHAR PRIMARY KEY,
    generation UUID NOT NULL, instance_id VARCHAR NOT NULL, manifest_sha256 VARCHAR NOT NULL, model_sha256 VARCHAR,
    coverage VARCHAR[] NOT NULL, binding_count BIGINT NOT NULL, hashes_complete BOOLEAN NOT NULL);

CREATE TABLE ops.realization_source_generation("scope" VARCHAR PRIMARY KEY,
    generation UUID NOT NULL, instance_id VARCHAR NOT NULL, manifest_sha256 VARCHAR NOT NULL, model_sha256 VARCHAR, capture_mode VARCHAR NOT NULL,
    complete VARCHAR[] NOT NULL,
    incomplete VARCHAR[] NOT NULL,
    replaced VARCHAR[] NOT NULL,
    reused VARCHAR[] NOT NULL,
    removed VARCHAR[] NOT NULL, source_count BIGINT NOT NULL, hashes_complete BOOLEAN NOT NULL, issue_count BIGINT NOT NULL, observed_at TIMESTAMP WITH TIME ZONE NOT NULL);

CREATE TABLE realization_internal.component_tested_by(source_kind VARCHAR, source_key VARCHAR, target_key VARCHAR);

CREATE TABLE realization_internal.component_tests(source_key VARCHAR, target_kind VARCHAR, target_key VARCHAR);

CREATE TABLE realization_internal.package_tested_by(source_key VARCHAR, target_key VARCHAR);

CREATE TABLE realization_internal.package_tests(source_key VARCHAR, target_key VARCHAR);

CREATE TABLE src.realization_sources(relative_path VARCHAR PRIMARY KEY, sha256 VARCHAR,
    signature VARCHAR NOT NULL);

CREATE TABLE stg.realization_bindings(relative_path VARCHAR PRIMARY KEY, owner_path VARCHAR NOT NULL,
    signature VARCHAR NOT NULL, sha256 VARCHAR,
    status VARCHAR NOT NULL,
    pins STRUCT(section VARCHAR, atom_id VARCHAR,
    "version" INTEGER)[] NOT NULL);

CREATE TABLE stg.realization_files(relative_path VARCHAR PRIMARY KEY,
    "language" VARCHAR NOT NULL,
    status VARCHAR NOT NULL, error_message VARCHAR,
    imports STRUCT(module VARCHAR,
    "name" VARCHAR,
    "level" INTEGER,
    line INTEGER,
    "column" INTEGER, type_only BOOLEAN, previous_image BOOLEAN)[] NOT NULL,
    forwarded STRUCT("source" VARCHAR,
    "name" VARCHAR,
    line INTEGER,
    "column" INTEGER)[] NOT NULL, named_uses STRUCT("name" VARCHAR,
    line INTEGER,
    "column" INTEGER)[] NOT NULL);


CREATE TABLE IF NOT EXISTS atom_schema_issues(
    reference VARCHAR, relative_path VARCHAR, filename VARCHAR, issue_category VARCHAR,
    property VARCHAR, observed VARCHAR, expected VARCHAR, diagnostic VARCHAR
);
CREATE TABLE IF NOT EXISTS atom_parse_issues AS SELECT * FROM atom_schema_issues WHERE false;
CREATE TABLE IF NOT EXISTS atom_declared_carrier_issues AS SELECT * FROM atom_schema_issues WHERE false;
CREATE TABLE IF NOT EXISTS atom_physical_carrier_issues AS SELECT * FROM atom_schema_issues WHERE false;
CREATE TABLE IF NOT EXISTS atom_duplicate_revision_issues AS
    SELECT * FROM atom_schema_issues WHERE false;
CREATE VIEW native_references AS
    SELECT relative_path, filename, status_group, reference,
           CASE WHEN status_group = 'Current' THEN reference END AS stable_ref, exact_ref
    FROM atoms JOIN internal.native_exact_refs USING (reference);
CREATE VIEW relations AS
    SELECT source_kind, source_ref, target_kind, target_ref, relation_type, derived
    FROM internal.edge_1
    UNION ALL SELECT source_kind, source_ref, target_kind, target_ref, relation_type, derived FROM internal.edge_2
    UNION ALL SELECT source_kind, source_ref, target_kind, target_ref, relation_type, derived FROM internal.edge_3;
CREATE VIEW package_imports AS
    SELECT e.source_key, e.target_key, count(DISTINCT e.occurrence_key) AS occurrence_count
    FROM import_edges e JOIN import_nodes src ON e.source_key = src.node_key
                        JOIN import_nodes dst ON e.target_key = dst.node_key
    WHERE src.kind = 'package' AND dst.kind = 'package'
    GROUP BY e.source_key, e.target_key;
INSERT INTO _anechoic_import_cache.version VALUES (5);
