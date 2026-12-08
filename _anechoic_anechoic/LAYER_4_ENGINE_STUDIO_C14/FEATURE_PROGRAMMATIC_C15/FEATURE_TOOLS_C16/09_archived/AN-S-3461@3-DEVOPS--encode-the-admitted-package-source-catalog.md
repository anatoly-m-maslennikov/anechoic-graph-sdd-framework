---
atom_family: SPEC
atom_id: AN-S-3461
container:
  component: C16
tier: 3
context:
  viewpoint: DevOps
state:
  status: archived
  version: 3
  updated_at: 2026-10-09 22:00:55 +0400
---
## Summary

Encode the admitted package source catalog

# Summary

Encode the admitted package source catalog

## Scope

The package-owned catalog that binds Core, optional extensions, configuration and active Methodology sources to immutable admitted revisions.

## Claim

the INSTALL_TOOLS facade **must** include an admitted `catalog.toml` with a pinned revision and digest for every selected source, and an unknown revision **must** fail before any package, image or target effect.

## Details

Each ordered `[source.<identity>]` record contains `kind`, `revision`, `sha256`, `admission_receipt_sha256`, `visibility`, `selection_default` and package-relative `path`. Core is required; optional extensions and configuration may be catalogued as available. `selection_default = false` and `visibility = private` never cause target autoloading; target selection is an explicit validated target-context choice.

For the explicitly admitted local Core, selected active Methodology and declared support snapshots, `revision` may equal their exact lowercase 64-hex content digest. `admission_receipt_sha256` hashes the actual retained admission record, which binds the Operator command, selected source identity and exact snapshot digest. It is not the source digest repeated as a substitute for an admission record.

The retained record is canonical UTF-8 JSON with sorted object keys, compact separators, `ensure_ascii=false` and `allow_nan=false`, without a self-checksum member or trailing newline. It has exactly `schema_version = 1`, `operation = "admit_package_sources"`, `operator`, `command_ref`, `action_run_id`, `snapshot_sha256` and `sources`. `operator`, `command_ref` and `action_run_id` identify the verified Operator command and its admitted Action Run; they contain references, not raw command text or credentials.

Each identity-ordered `sources` member has exactly `identity`, `kind`, `revision`, `sha256`, `visibility`, `selection_default` and `path`, matching the corresponding catalog descriptor except for its receipt hash. Identities are unique. `snapshot_sha256` is the SHA-256 of the canonical JSON `sources` array. The shared record may admit Core, selected active Methodology and declared support in one commanded Action; their catalog records reference the same receipt rather than duplicating the command record.

The actual receipt bytes are retained at `admissions/<admission_receipt_sha256>.json` and included in the package manifest. A package reader reopens that exact regular member, checks its byte hash, closed schema and source-snapshot checksum, then matches every catalog record to exactly one receipt source descriptor. Missing records, malformed records, hash-only substitutes or mismatched descriptors fail before package reuse. This proof carrier references the canonical Action/Journal evidence; it is not another Journal or a test result.

The catalog SHA-256 is carried by the package manifest, candidate seal, package-current selector and target installation result. Empty, symbolic, mutable-tag, unresolved, duplicate or content-mismatched revisions are not pins. No caller-provided catalog replaces the sealed catalog.
