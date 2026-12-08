---
atom_family: SPEC
atom_id: AN-S-3517
container:
  component: C16
tier: 3
context:
  viewpoint: DevOps
state:
  status: archived
  version: 2
  updated_at: 2026-10-14 20:53:35 +0400
---
## Summary

Encode the current reusable package selector

# Summary

Encode the current reusable package selector

## Scope

The single installation-owned pointer to an admitted reusable package.

## Claim

the INSTALL_TOOLS facade **must** publish `.anechoic_install/current.toml` **only after** reopening an admitted package, Full Gate and immutable-image proof, and **must** make the file the sole current-package selector.

## Details

The closed TOML keys are `schema_version = 1`, `package_manifest_sha256`, `release_relpath`, `framework_version`, `version_toml_sha256`, `source_catalog_sha256`, `full_gate_receipt_sha256` and `image_digest`. `release_relpath` is exactly `releases/<package_manifest_sha256>` relative to `.anechoic_install`; all digest values are lowercase 64-hex and `image_digest` is immutable. Extra, missing or inconsistent keys reject rather than falling back to a checkout, tag or ambient package.

The selector is written atomically under CA-D-603's per-Project installation lock after the package tree, manifest rows, full-gate receipt and image proof are re-read. A target runtime selector may reference this package digest, but no target selector can make an unselected package current.
