---
atom_family: TKT
atom_id: AN-T-4103
container:
  atom: AN-T-4099
priority: 2
context:
  template: work_report
state:
  status: done
  version: 1
  updated_at: '2026-11-28T18:31:08.770932+00:00'
---

## Summary

Record Rust Atom ingestion verification

## Details

The standalone Rust crate reads the Project Manifest, monitors source
changes, and captures, reads, hashes, and parses Atom carriers. It
writes `parsed_files` and `failed_files` directly to DuckDB 2.0.0.
Compile-time row and byte limits bound staging batches. Foreground
commits before Archive. Python and Workbench still own production
Model admission and cross-Atom rules.

The tested revision is `e5265a4fd6`. The frozen Project comparison
on `706211c8f0` matched all 55,267 parsed rows and zero failed rows
against `92b63df4f7`. An earlier malformed-delimiter fixture preserved both existing parsed rows
and staged one `CARRIER_INVALID` row with the source SHA-256.

The crate passed 22 native tests on macOS ARM64 and 23 on Linux ARM64.
Native checks covered file changes, case-only control-directory
renames, hard-link writes within excluded directories, and recovery.
A Linux fixture moved a contributing directory during a scan. The scan
rolled back, then resume staged all 13 sources. The 256-byte build
staged an eligible short path and a separate long-path diagnostic.

### Review trail

Two sets of five Astra 6.2 Max reviews preceded this closure.

| Pass | Fix | Commit |
| --- | --- | --- |
| 1 | Watch coverage, carrier and Manifest validation | e9ed1ed628 |
| 2 | Manifest settings and scalar admission | acb3a562d3 |
| 3 | Native watch path aliases | 87601d534e |
| 4 | Transient and archived hard-link writes | 388281343c |
| 5 | Control directory changes during staging | 92b63df4f7 |

| Pass | Folder | Fix | Commit |
| --- | --- | --- | --- |
| 1 | carrier/scalar → carrier | YAML admission, anchors, timestamps, and document boundaries | 0f3a7a4514 |
| 2 | manifest | Exact root names, both static Manifest forms, and settings compatibility | 862c328d95 |
| 3 | staging | Accurate batch accounting and failed rows at small limits | f69fa09ad7 |
| 4 | capture | Keep valid paths during Linux encoding errors and roll back directory moves | b0d00f9a3a |
| 5 | watcher → crate entry | macOS case-only renames, in-tree hard links, and a bounded write journal | e5265a4fd6 |

### Reuse and limits

- Run `./check.sh` in the Atom ingestion crate. It checks the pinned
  toolchain, formatting, Clippy, package layout, and tests.
- The crate forbids unsafe code, rejects discarded must-use results
  and explicit panics, uses one `__shared` entry per Rust package, and
  checks the 6 KiB module limit and 67 folder and file rule.
- CI verifies diagnostics at a 256-byte batch limit. The fast and full
  image suites audit the candidate's Cargo.lock against RustSec.
- Seed fresh staging before using parser checkpoint revision 7.
  Source paths below the control directory require UTF-8. Literal YAML
  line and paragraph separators produce `YAML_UNSUPPORTED`.
- Resume is required for writes through hard links outside the watch
  tree. The last watcher check bounded path entries to 1,024. It did
  not measure process RSS under sustained retry.
- Production Workbench admission was outside these staging checks.
  AN-T-4102 preserves the separate timing boundaries.
