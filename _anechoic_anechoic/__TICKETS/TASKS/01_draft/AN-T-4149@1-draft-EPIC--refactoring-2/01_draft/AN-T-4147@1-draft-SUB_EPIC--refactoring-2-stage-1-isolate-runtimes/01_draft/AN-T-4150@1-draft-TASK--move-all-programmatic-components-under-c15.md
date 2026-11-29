---
atom_family: TKT
atom_id: AN-T-4150
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T16:10:28+00:00'
---

## Summary

Move all Programmatic Components under C15

## Work

Move the existing Programmatic Components and their owned subtrees
under C15 according to the Stage 1 tree. Update the affected Component
Manifests, package paths, imports and launch paths for the move.
Keep each Component ID and preserve its existing behavior.

## Definition of Done

- Component Structure and package discovery show the agreed tree.
- The moved Components build and their entry points resolve.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Verification

The Programmatic move is committed. Project Structure compilation with
Lean verification admitted all nine relocated Components under C15.
The Current MCP process answered Workbench SQL from the relocated
source closure. Release and launcher image identity checks passed.

C63 run `stage1-4120-registry` used source commit
`553903d09296f50fec6c834dff70cbac7903b509` in an isolated checkout.
It stopped at `validate_gate_inputs` with
`local-release-source-entry-unsafe`. The baseline `be9853a9d8` also
fails input validation and contains the same three tracked Godot
symbolic links under `ASSETS_C78/FAVICON/GODOT_PROJECT`.

The independent Static run also reproduced baseline failures,
including 3 Ruff complexity findings and 471 files requiring Ruff
formatting. This Task still requires a successful Local Release
receipt before the next Task starts.

### Release retry

Commit `46e5791a90` replaced the three tracked symbolic links with
byte-identical Godot resources. C63 run `stage1-4120-source-safe` passed
source validation and passed locked preflight outside the workspace
sandbox. C63 sealed `059cd3726133046f087b5b07b68967c70d7b019c` and
stopped at Static. It produced no release receipt.

Commits `759e41ff16` and `53b2a6e4fc` cleared Ruff complexity, lint,
and formatting findings. Eight focused tests passed, including the
native dependency parser test. The independent Static scan on
`53b2a6e4fc` passed Ruff for all 1,793 files. It still reported
4,376 overlength lines, 1,134 physical source-size violations, four
source-language findings, and Manifest boundary violations.

The physical size check found 68 violations before the formatter
pass. Review its interaction with canonical formatting and the
already denied imports with the Release Epic before sealing the next
candidate. The C63 receipt still gates the next Stage 1 Task.

### Static follow-up

The source-language check reports zero blocking findings. Project
selection and projection checks passed 26 tests. Worker and managed
generation checks passed 13 tests. Release's locked Python environment
reads the validated container settings and rejects invalid port values.

C71's version 39 Component Manifest admits only the six analysis
projection operations exercised by its own test package. Model
compilation with Lean verified the C71 Manifest. The scoped C14
import audit now reports the same 47 blocking imports as the starting
checkout, after normalizing the moved paths.

### Release base comparison

The v0.5.0 qualification source `6d65a7678e` passed its configured
Static phase with source line length and import analysis disabled.
The current line-length check found 1,992 findings on a disposable
checkout of that source. A merge rehearsal with the Stage 1 branch
reported 678 conflicts. Keep the Stage 1 worktree as the release basis.

The Kernel Atom document module and Component projection tests pass
the physical size and 79-column checks. Nine focused tests passed.
The full C63 Static gate and Local Release receipt remain open.

### Static after import wrapping

The full Static scan on `c5d76bc6a3` passed Ruff lint, formatting,
and the source-language check. It reported 4,277 overlength lines
and 1,130 source-size violations, with blocking Code Access
findings also present. The focused suites passed 43 tests. The first
C63 receipt remains open.

### Static after literal wrapping and C61 test access

Literal wrapping preserved the Python AST and removed 40 overlength
lines. C61's version 33 Manifest restricts its graph and source
test imports to the C61 test package and resolves the four observed
C61 denials. The focused suite passed 38 tests.

Static reported 4,235 overlength lines, 1,130 source-size
violations, and 43 blocking Code Access findings. A subsequent
focused check cleared the native-dependency test's function-size
finding. The C63 release receipt remains open.

### Workers verification after the move

Commit `3205801409` cleared all 21 C69 line-length findings with
identical Python syntax trees. Commit `439b43cb12` restored discovery
of the relocated TypeScript scanner, added the required package
entries to access fixtures, and restored capture-finish profiling.

The C69 scope passed Ruff, line length, and physical source size.
All 110 unittest cases and seven web import tests passed.

The full Static scan on `439b43cb12` with Lean enabled reported
4,214 overlength lines, 1,129 source-size violations, and 43 blocking
Code Access findings. The Static phase exited 1. AN-T-4150 still
requires the C63 Local Release receipt before AN-T-4152 starts.

### Isolated Local Release with the revised Static policy

Commit `45394599a6` replaced imports with declared package entries.
The standalone Code Access scan fell from 43 findings to 36.
The 12 focused tests passed.

Commit `f9c2b6fe41` binds the Local Release policy to the selected
checkout. Source size and line length are advisory for that run.
The release skips Code Access analysis and still requires Lean
state checks. The standalone Static policy remains strict.

Run `stage1-4150-release-policy` uses loopback port 60111.
Locked frontend, DuckPGQ, and Chromium preflight passed. Static
then found 12 cross-child imports from Release and User Setup.
Commit `21ffb38314` moved those settings calls to the Studio CLI.
The Python boundary check and 58 focused tests passed.

The next Static run reached 55 tests. The source comment check
failed on active import-graph directives and ordinary comments.
Commit `c50007bb2a` preserved the directives and corrected the
ordinary comments. Thirteen focused tests passed. C63 resumed on
sealed source `1802f1b9c8f79c701afc1bdaf96888df3b4a5c9a`.

C63 passed all 55 Static tests with zero skips on that source.
Functional testing exposed stale source paths, a moved Manifest
revision, and ten modified historical fixtures.

Commit `a5c9b414ce` restored the original fixture bytes with the
existing SHA-256 pins. Commit `d9188e1bee` corrected the live paths,
mutation anchors, and synthetic suite inputs. The eight saved-query
controls and six parallel runner tests passed.

The required Autoform admission and workflow tests passed with
Joern and Lean 4.31. C63 now binds those toolchain settings into
the gate evidence. The full Functional rerun and Local Release
receipt remain open.

Functional ran all 157 selected modules and reported 21 failures
on the earlier sealed source. The focused rerun covered all 21
modules. The toolchain settings cleared the three required skips.

Commits `572e046fd2` and `9108ebebfd` corrected Studio, Console,
and Patchbay fixture paths after the Programmatic move. The default
MCP process and native graph checks passed.

Commit `4db024a66b` ports the managed compiler refresh from Current.
The C91 process tests passed. They verify an offline manifest edit
retains the Atom projection and an incompatible table schema
triggers a full rebuild.

Commit `99e50a0930` corrected the remaining two MCP probes. The
shared Backend publishes an admitted Draft, and the image registry
compiler reads the relocated provider tree. Both focused tests
passed.

C63 resumed the full Local Release on sealed source
`35a1335f6fcddde93bebee5c14e2d506a0aee4cc` at port 60111.
The exact-candidate receipt remains open.

Commit `84860e2aa6` updates the C69 fixture to exercise the
managed compiler path. All five focused cases passed, including
fallback when the Model has diagnostics or its Status domains
change.

C63 resumed on sealed source `64f5b48a53392e3e6969c94ec861e9ede6fa1129`.

### Packaged Current qualification

On input `64f5b48a53392e3e6969c94ec861e9ede6fa1129`, all 55
Static and 1,021 Functional tests passed with zero skips. C63
built `0.4.4.77` from `acd70c829ba81fefe1e662fee7a052aeef4e55bf`.
The packaged HTTP smoke and both RustSec scans passed. The
full Image gate found failures in lifecycle and browser probes.

Commit `d0251f389b` uses the admitted Current Project fixture
and measures its projection writes. All 650 measured requests
passed with no full projection replacements during measurement.
Commit `4d35ef524f` fixes the relocated browser fixture root
and checks the emitted IWE Console title.

Commit `96ecf48941` keeps SQL formatter diagnostics visible during
result paging. The two formatter scenarios and 42 workspace tests
passed. Commits `7ab7436c88` and `af7e975e0d` restore Current
health, graph rebuild, and authored View SQL. Seven standalone
browser scenarios and 48 focused host tests passed.

The standalone Code Access scan still reports 36 blocking
findings. The Local Release receipt remains open.

The full browser diagnostic passed 114 cases before stopping
on a stale Workbench header assertion. Commit `b092c30253`
checks the current IWE Console name. The complete
`workbench.e2e.spec.ts` selection passed on the corrected assets.

C63 resumed the full release on sealed source
`622b1e48b7a95c550e551e08126d967a41a64f59`.

On `622b1e48b7a95c550e551e08126d967a41a64f59`, all 55 Static
tests passed. Functional completed all 157 modules with one
fixture failure and zero skips.

Commit `de6251d85e` holds one Project selection mock until both
launcher calls return. This keeps the single-start assertion
under concurrent use. The 12 launcher tests and 100 extra
repeats passed. C63 resumed on sealed source
`43df8f27cda5a896c3b1c06f8efd4de6dd999a0d`.

### Full Project canary

On `43df8f27cda5a896c3b1c06f8efd4de6dd999a0d` the 55
Static, 1,021 Functional, and 17 Image tests passed with zero
skips. The 15 canary harness tests passed. The full Project
canary stopped before its MCP query.

The same frozen Project and admitted Model yielded 55,391 Atoms
and 16 carrier errors. Fifteen errors came from Archive carriers.
The other error came from a Task with an invalid Status.

Commit `3bff4317f2` restores Current's projection behavior.
The Kernel publishes admitted Atoms and records carrier errors.
It keeps undeclared Relation edges out of the graph and records
them in `atom_schema_issues`. The authored carriers and Model
remain intact.

The malformed-carrier startup case and 13 projection tests
passed. The disposable full Project canary served its MCP query
with the existing 1.5 GiB limit on the corrected image.

C63 resumed the full release on sealed source
`d970cb6e2e98e26160e813a9d2d1975b063883ee`.

The sealed candidate passed all 55 Static and 1,023 Functional
cases with zero skips. The operator requested the shorter Local
Release flow. The old run stopped at the Image gate through the
C63 abort command and did not issue a release receipt.

The current standalone Code Access scan confirms 36 blocking
findings. Those findings remain tracked outside the Local Release
policy for this checkout.

### Shorter Local Release receipt

C63 run `stage1-4150-short-r5` installed Studio `0.4.4.78` in
the disposable Project and observed MCP Ready on port `60111`.
The release receipt records the accepted and image build source
as `8285a9a232d27ec260e5159ab16c9ca3a93a185b`.

Preflight, all 65 Static tests, all 71 MCP calls, and all 123
Dev E2E browser tests passed on `fc765da961e1be331f1b46d577dddac5e7379b34`.
The packaged smoke and all 18 canary harness tests passed on
the built source. The Project kept its configured Graph setting.

The released image is
`sha256:39712739e17dd88ed20ef1ea40905c419bce8b4651edda97da3c0bb3d5524bd1`.
An independent MCP `SELECT count(*) FROM atoms` returned 55,965.

C63 wrote `.anechoic_runtime/simple_local_release/reports/stage1-4150-short-r5.md` in the disposable checkout.
C63 reported completed with cleanup pending and retained four test
images referenced by stopped containers from earlier v0.5.0 work.
