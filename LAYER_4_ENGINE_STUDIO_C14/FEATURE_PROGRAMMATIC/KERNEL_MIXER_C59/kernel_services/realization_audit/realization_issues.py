"""Read findings on admitted Realization data and their Package owners."""


def create_realization_issues(connection):
    connection.execute("""
        CREATE OR REPLACE VIEW mrt.issues_realization AS
        SELECT p.package_key, f.source_key, f.relative_path, f.line, f."column",
               'forbidden_import' AS code, f.reason AS diagnostic
          FROM int.code_access_findings f
          LEFT JOIN int.realization_nodes n ON n.node_key = f.source_key
          LEFT JOIN mrt.packages p ON p.package_key =
               CASE WHEN n.kind = 'package' THEN n.node_key ELSE n.package_key END
         WHERE f.status = 'denied'
        UNION ALL
        SELECT p.package_key, f.source_key, f.relative_path, f.line, NULL,
               'state_effect', coalesce(f.detail, f.violations::VARCHAR)
          FROM int.state_effect_findings f
          LEFT JOIN int.realization_nodes n ON n.node_key = f.source_key
          LEFT JOIN mrt.packages p ON p.package_key =
               CASE WHEN n.kind = 'package' THEN n.node_key ELSE n.package_key END
         WHERE json_array_length(f.violations) > 0
        UNION ALL
        SELECT NULL, NULL, NULL, NULL, NULL,
               'analysis_pending', f.detail
          FROM int.state_effect_findings f WHERE f.status = 'pending'
        UNION ALL
        SELECT p.package_key, p.package_key, p.relative_path, NULL, NULL,
               a.test_issue, a.test_issue
          FROM int.package_audit a JOIN mrt.packages p USING (package_key)
         WHERE a.test_issue IS NOT NULL
        UNION ALL
        SELECT p.package_key, p.package_key, p.relative_path, NULL, NULL,
               'missing_spec_target', json_extract_string(pin.value, '$.reference')
          FROM int.package_audit a JOIN mrt.packages p USING (package_key),
               json_each(a.pin_issues) pin
         WHERE a.binding_status = 'valid'
           AND json_extract_string(pin.value, '$.reason') = 'missing'
    """)
    connection.execute("""
        CREATE OR REPLACE VIEW mrt.issues_packages AS
        SELECT * FROM mrt.issues_realization WHERE package_key IS NOT NULL
    """)
