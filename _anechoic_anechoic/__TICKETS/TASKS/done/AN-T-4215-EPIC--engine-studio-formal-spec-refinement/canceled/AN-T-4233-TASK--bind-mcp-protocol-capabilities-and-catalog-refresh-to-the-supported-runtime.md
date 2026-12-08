---
atom_family: TKT
atom_id: AN-T-4233
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: canceled
  version: 1
  updated_at: '2026-12-03T17:51:09.905092+00:00'
---
## Summary

Bind MCP protocol capabilities and catalog refresh to the supported runtime

## Finding

AN-S-1383@26 describes Tools, Prompts and Workflows. AN-S-1385@22 requires the actual negotiated protocol capabilities. AN-S-1550@13 describes a server-side hot reload and a Tool-list change notice. AN-S-1936@11 requires a normal runtime restart for installed code changes. The Specs leave the supported catalog-only refresh case and client discovery evidence unclear.

## Done when

Compare the published initialization capabilities and callable surfaces for the exact accepted C21 candidate in its supported modes. Bind each advertised capability to its declared owner. Describe a hot reload or change notification only where the accepted runtime supports it. Distinguish server publication, notification, and observed client discovery. Keep the installed-code restart rule and Project-bound invocation authority. AN-T-4229 owns exact Tool catalog comparison.