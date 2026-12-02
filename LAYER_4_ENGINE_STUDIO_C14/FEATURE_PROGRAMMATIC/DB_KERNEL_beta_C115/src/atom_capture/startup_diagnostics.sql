CREATE TABLE IF NOT EXISTS ops.ingestion_issues_atoms(ordinal BIGINT PRIMARY KEY, relative_path VARCHAR,
    code VARCHAR NOT NULL,
    message VARCHAR NOT NULL, atom_ref VARCHAR, related_paths VARCHAR[] NOT NULL,
    attempted BOOLEAN DEFAULT(false),
    stage VARCHAR);

CREATE TABLE IF NOT EXISTS ops.ingestion_issues_realization(relative_path VARCHAR,
    stage VARCHAR,
    code VARCHAR,
    diagnostic VARCHAR,
    attempted BOOLEAN, PRIMARY KEY(relative_path, stage, code, diagnostic, attempted));

CREATE TABLE IF NOT EXISTS ops.runtime_diagnostics(operation VARCHAR PRIMARY KEY,
    code VARCHAR NOT NULL,
    message VARCHAR NOT NULL, observed_at TIMESTAMP WITH TIME ZONE NOT NULL);

CREATE TABLE IF NOT EXISTS ops.change_log(
    observed_at TIMESTAMPTZ NOT NULL, operation VARCHAR NOT NULL, old_path VARCHAR, new_path VARCHAR);
CREATE TABLE IF NOT EXISTS ops.live_runs(
    run_id VARCHAR, session_id VARCHAR, tool VARCHAR, status VARCHAR);
CREATE TABLE IF NOT EXISTS ops.runtime_observations(
    observed_at TIMESTAMPTZ, name VARCHAR, outcome VARCHAR, returned_outcome VARCHAR,
    error_category VARCHAR, project_prefix VARCHAR, project_instance_id VARCHAR);

CREATE VIEW IF NOT EXISTS main.change_log AS SELECT * FROM ops.change_log;
CREATE VIEW IF NOT EXISTS main.live_runs AS SELECT * FROM ops.live_runs;
CREATE VIEW IF NOT EXISTS main.runtime_diagnostics AS SELECT * FROM ops.runtime_observations;
