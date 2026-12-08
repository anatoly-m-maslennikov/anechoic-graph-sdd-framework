---
atom_family: SPEC
atom_id: AN-S-3084
concern:
  subject: Executable File
  path: Model/Carrier/Filesystem/File
  relation: is_narrower_than
container:
  component: C61
tier: 2
context:
  viewpoint: SWD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3084@5
state:
  status: draft
  version: 6
  updated_at: '2026-12-02T09:20:18.856656+00:00'
---

## Summary

Select source files and extract static imports

## Claim

### Prose Claim

Scan the selected Project's live working tree recursively from its root. Skip dot folders. Recognize executable files by source type, shebang, or executable mode. Recognized source counts even without executable permission. Include all recognized languages independently of parser support. Keep traversal within the Project root. Exclude dependencies, generated and archived copies, caches, and runtime output even when Git tracks them. Apply Git ignore rules to untracked files in a Git Project. The Import Graph configuration can include named authored files that those rules omit. The source boundary and excluded directories still apply.

The first delivery uses Python's standard-library AST parser, which is available in the native Workbench runtime. Inventory JavaScript, TypeScript, and Svelte files, including `.js`, `.mjs`, `.ts`, and `.svelte`, from the first scan. Mark these files unsupported in the first delivery. A later parser must support static imports in JavaScript, TypeScript, and Svelte script blocks. Mark a recognized file without a parser as unsupported. Retain files with zero imports, parse errors, or read errors and distinguish these cases. For a read or parse failure, report the file path and error to stderr.

Read source without executing it. Extract Python `import` and `from … import` statements, including relative imports. For JavaScript and TypeScript, extract static import declarations, including side-effect imports. Include imports in conditional blocks where permitted. Exclude comments, exports, re-exports, dynamic loads, and other execution relationships. An occurrence records source syntax. Mark it type-only only when the whole import is type-only. Keep a mixed value-and-type declaration as a single value occurrence.

## Details

### Reuse Source Capture and watcher inputs

For AN-T-4208, reuse the existing Rust capture helpers and Tree-sitter
grammars through the current Realization source loader. Receive
Project-relative batches through C45 as specified in AN-T-4201. Preserve
the source selection rules above, source locations, and staged graph
inputs. Compare full and incremental results on the same fixtures.

## References

[Tier 1 Decision AN-S-3083](../__DES/AN-S-3083-DES-DECISION--extend-workbench-with-the-import-graph.md), [Spec Proposal CA-A-1467](../../../../../archives/.anechoic_legacy/CA-SU-14_LAYER_2_FRAMEWORK_ENGINE/02_analysis_and_advisory/000_draft/CA-A-1467@1-draft-FRAMEWORK_ENGINE-SPEC_PROPOSAL--derive-a-module-and-package-import-graph-from-project-source.md).
