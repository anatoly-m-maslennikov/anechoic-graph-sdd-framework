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
