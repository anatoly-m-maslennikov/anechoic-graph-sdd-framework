---
atom_family: SPEC
atom_id: AN-S-3297
container:
  component: C65
tier: 0
context:
  template: component_contract
  viewpoint: DES
relations:
  ANSWERS:
  - AN-S-3296
state:
  status: archived
  version: 7
  updated_at: '2026-11-23T13:45:43.309920+00:00'
---
## Summary

Install the shared runtime

## Guarantee

Run from the Framework checkout root.

```sh
setup="$PWD/LAYER_5_USER_SETUP_C65"
UV_PROJECT_ENVIRONMENT="$setup/.venv-setup" \
  uv run --project "$PWD/LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/setup" \
    --locked --python 3.14 --managed-python --no-env-file \
    python -B -E "$setup/setup.py" install [--project PATH | --projects-root PATH] [--settings PATH] [--port PORT] [--workbench-storage disk|memory] [--journal-storage files|duckdb] [--init-project --name NAME --prefix PREFIX] [--agent codex]
```

C65 imports no code from other Components. It calls C27 `build-image` through managed `uv` in `release`. It calls the C21 shared MCP launcher through managed `uv` in `prod` and uses host Docker. It may call the Codex CLI when Codex is selected.

The `--codex` option is an alias for `--agent codex`. Before reporting success, C65 requests MCP verification through the C21 launcher. C21 opens the session from the host through the published port. For `--project`, C21 also calls the read-only `query_schema` tool for the selected Project.

C65 owns machine-local `runtime.toml` with the Project mount, port, and storage defaults. New settings use port 8092, disk Workbench storage, and file Journal storage. Existing Projects keep their own settings. Only `--init-project` writes Project initialization files.

`--agent codex` installs the MCP entry and `PreToolUse` hook at the Codex user scope. The hook derives the active Git worktree for each request. No Project-local hook is required.

## References

AN-S-3296, AN-S-3288@8, and AN-S-3310@6.
