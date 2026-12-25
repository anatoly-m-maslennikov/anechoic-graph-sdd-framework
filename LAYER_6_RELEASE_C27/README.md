# Release

- [Release commands and options](../LAYER_8_PROJECT_DOCUMENTATION_C97/RELEASE.md)
- [Local Release flow and options](../LAYER_8_PROJECT_DOCUMENTATION_C97/LOCAL_RELEASE.md)

To preview a manual commit and push across Git worktrees, run this from the repository root:

```sh
uv run --project LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine \
  --locked --no-compile-bytecode --no-default-groups --group runtime \
  python -B LAYER_6_RELEASE_C27/commit_push_worktrees.py --dry-run
```

Omit `--dry-run` to commit all changes in branch worktrees and push their branches to `origin`.
