---
atom_family: SPEC
atom_id: AN-S-1817
container:
  component: C9
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 20
  updated_at: 2026-10-29 07:17:28 +0400
---
## Summary

Verify Updated At refresh and semantic Versioning

# Summary

Verify Updated At refresh and semantic Versioning

## Scope

accepted Markdown Atom Carrier edits classified by governed meaning.

## Claim

the Evaluation **must** accept **only** an actual same-ID edit that refreshes `updated_at` **and** increments Version by exactly **`1`**, regardless of semantic change class. an exact no-op retains Version **and** Updated At; required predecessor history retains its exact prior bytes.

## Details

### Test case

- apply a formatting-only edit, a lossless Entity-name edit, **and** an equivalent refinement; verify an actual refreshed timestamp **and** Version incremented by exactly **`1`** for **every** edit.
- apply a semantic revision; verify an actual refreshed timestamp **and** the next Version.
- archive a current predecessor; verify `status: Archived`, the predecessor's unchanged Version and Updated At, **and** preservation of body, Summary, identity, **and** **all** other metadata. the resulting Archive Carrier uses the predecessor's version-qualified identity; archival alone does not increment Version or refresh Updated At. verify that its prior Revision is retained as exact bytes, including its prior Version, Status **and** Updated At.
- apply an exact no-op; verify unchanged bytes, Version **and** Updated At.

### Acceptance criteria

- reject an actual accepted edit whose `updated_at` does **not** identify its actual Project-time edit instant **or** whose Version increment is other than exactly **`1`**.
- reject a no-op that changes Version **or** Updated At.
- reject retained predecessor history whose bytes, Version, Status **or** Updated At differ from its exact prior Revision.

the checked rules are `CA-D-270-CORE_META_MODEL-DELIVERY--serialize-atom-revision-metadata-in-frontmatter`, `CA-R-1432-CORE_META_MODEL-GENERAL-REQUIREMENT--classify-admitted-atom-changes-by-semantic-effect`, `CA-R-1788-CORE_META_MODEL-RULE--refresh-updated-at-whenever-an-atom-changes`, and `CA-O-051-PROJECT_CONFIGURATION-ACTION--persist-atom-replacement-through-ordered-carrier-transitions`. CA-R-1433 is retained only as retired historical evidence, not a current Version exception.
