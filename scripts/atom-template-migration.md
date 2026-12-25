# One-off Atom template migration

Use the C213 **effective Model tree JSON** for this Project, from the same checkout and with its Project Config overlays, if any. The migration reads the export's `templates` catalog; a canonical-only export is not a substitute when the Project has overlays. The canonical compiler entry point for a project without overlays is `ENGINE_STUDIO_C200/PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine/verify.py` (`LEAN MODEL.json --blueprint FORMAL_LEAN --compile-only`). Use the project's pinned Lean toolchain and Blueprint.

## Preview and apply

Use a Python environment with PyYAML; the local runtime launcher environment is one option.

```sh
PY=.anechoic_runtime/launcher-venv/bin/python
MODEL=/absolute/path/to/effective-model.json
"$PY" -B scripts/migrate_atom_templates.py \
  --project-root "$PWD" --model "$MODEL" --diff > /tmp/atom-template-plan.json
```

The plan scans root Atom carriers and the control tree, including drafts and ready Atoms. It skips archive directories without reading them, skips archived status anywhere else, and does not scan historical reference copies, migration receipts, or journals. It fixes unambiguous spelling differences in template IDs and section headings, and can rename `Formal Manifest` to `Formal Declaration` when the remaining sections already match a current layout. It preserves unchanged content and metadata, including fenced code, and does not create revisions or archive entries.

Exit status `2` means at least one carrier needs review. No changes can be applied while any blocker remains. For a reviewed native carrier rewrite, write the complete replacement Markdown beside a JSON manifest, then pass `--replacements /path/to/review.json` on both preview and apply. Example:

```json
{
  "_anechoic_anechoic/path/AN-S-123-NODE_MANIFEST--example.md": {
    "before": "SOURCE_SHA256_FROM_BLOCKED_SOURCE_SHA256",
    "file": "AN-S-123-reviewed.md",
    "name": "AN-S-123-NODE_DECLARATION--example.md"
  }
}
```

`name` is optional and only supports a noncolliding rename within the same directory, with no companion directory present. The script will not invent missing prose or Lean, move a carrier between directories, or migrate legacy Header schemas. Resolve those separately and rerun the preview. The offline layout checks do not replace engine validation of formal declarations, placement, or graph semantics.

Commit existing changes to the control tree and root Markdown **before** applying, then regenerate the preview against that commit. Review the diff and copy `plan_sha256` from the JSON report:

```sh
"$PY" -B scripts/migrate_atom_templates.py \
  --project-root "$PWD" --model "$MODEL" --apply PLAN_SHA256
```

Run against a quiescent checkout. There are no backups, rollback commands, or automatic commits. An I/O failure can leave a partial batch; Git is the recovery point. After applying, rerun the preview **without** consumed replacement entries, run normal Project validation and rebuild generated projections through the runtime as needed, then commit the migration separately.

Tests: `"$PY" -B scripts/test_migrate_atom_templates.py -v`.
