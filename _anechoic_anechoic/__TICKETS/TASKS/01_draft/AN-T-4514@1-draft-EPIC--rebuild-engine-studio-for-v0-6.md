---
atom_family: TKT
atom_id: AN-T-4514
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-21T07:30:55Z'
---

## Summary

Rebuild Engine Studio for v0.6

## Task

Map Programmatic Beta Studio from the compiled Model, Project Structure, and Formal Specs. Stage 1 is the v0.6 MVP.

## Decomposition

### MVP scope

Finish the DB Server and DB Adapter from the existing database work.
Prepare the Project database and use its committed Model. Initialize it
with the shipped Canonical Model when needed. Wire the ANECHOIC Loader,
Atom projection, and the Model, Structure, and Formal Spec builders.
Verify their published outputs before wiring the Atom Revision Lifecycle
Tools, Backend API, and MCP.

Use the Stage 1 acceptance trace below. Fix observed defects in the
step that caused them. Keep the declared typed errors and native
transaction behavior. Track extended failure scenarios and remaining
proof gaps in
[AN-T-4515](../../ISSUES/01_draft/AN-T-4515@1-draft-PROBLEM--stage-1-formal-spec-checks-miss-required-evidence.md).

### Stage 1 implementation handoff

Use the Active Programmatic Beta Spec at `9c8009e04490200e7c02755e152af28c6b235a1e` as
the verified implementation baseline. The Active inventory has 37 callable Endpoints
and one bootstrap Seed. C211 uses one narrow Loader. Begin with the DB
Server and Adapters, then wire staging and Atom projection, the three
builders, and the lifecycle tools through Backend and MCP.

Local Lean, Foundation, and conformance receipts support this handoff.
Stage 1 acceptance still requires the linked Rust database checks,
SQL-to-Model parity, bound source evidence, and the disposable Project
trace. See [AN-T-4516 · Stage 1 MVP handoff](AN-T-4514@1-draft-EPIC--rebuild-engine-studio-for-v0-6/ASSETS/01_draft/AN-T-4516@1-draft-WORK_REPORT--hand-off-the-v0-6-stage-1-mvp.md).

### Stage 1 runtime limits

Read Project Manifest settings when the Project starts. Apply changes
to those settings on an explicit Project restart. File watching, Atom
projection, and formal-section build triggers remain active.

Keep startup health probes and explicit shutdown. If an owned service
exits unexpectedly, report the failure and leave restart to the operator.
Align the Stage 1 formal inventory and C201 Solution before implementation.
Exclude `reload_project_manifest` and the automatic child restart branch
from the Stage 1 route and Solution checks.

### Current work package: live Runtime, Loader, and DB

Local evidence paths in these work packages are relative to the Project's
`.anechoic_tmp/AN-T-4514@1-draft-EPIC--rebuild-engine-studio-for-v0-6.md/`.
The artifact index records the original paths in retained logs.

- [x] Record this work package and its acceptance boundary before changing the Spec.
- [x] Specify Runtime-owned DB startup, foreground staging, incremental loading, and shutdown.
- [x] Review the Spec against the existing C201, C203, C211, C209, and C202 contracts before implementation. Resolved the repeat-start finding: the private owner launches once, while public same-scope C201 Start retains its status reply.
- [x] Implement the reviewed slice without changing unrelated Stage 1 paths. C201 owns the private C202 child, explicit fresh/reopen DB admission, C211 staging, and watcher-before-child stop.
- [x] Run the full verification suite for this slice. Joined Runtime, strict native DB, and C211 native checks passed (`c201-runtime-full.IkL0aG/`). Post-implementation Stage 1 formal verification exited 0 (`stage1-current-archive.BF4UvZ/stage1-post-review-final.iYtnRE/`). These runs do not establish live Canon, C217, Backend, or MCP behavior.

Run C201, C203, C211, C209, and native C202 against one disposable Project.
Fixtures may supply Project admission, issued grants, and the C211 catalog.
Canon, C217, Backend, and MCP are excluded from the live scope; if a Runtime
contract check needs one of their replies, use a labeled fixture. This work
package does not replace the broader Stage 1 acceptance trace below.

Require separate fresh-create and existing-only reopen cases; neither may
fall back to the other. Observe staging, a watched edit and rename, retention,
and stop settlement through the real boundary. Add startup refusal and child
exit, mismatched scope, known database refusal, and lost settlement controls.
Health or staging alone is not Project readiness. The full suite includes the
focused joined Runtime process tests, strict copied-project DB and C211 native
canaries, and the Stage 1 formal verifier using verified C213 artifacts.

### Next work package: live Atom and Relation Projection (C217)

- [x] Record the work package and acceptance boundary before changing the Spec.
- [x] Review the existing C217 Contract, Solution, catalog, and Model interface. The current SQL fixture exercises transaction mechanics, not the live Model-to-SQL compiler.
- [x] Confirm first-slice Model/Relation scope with the Operator: a named subset of the installed bootstrap Model; unsupported applicable rules block readiness, not silently skip validation. Initial publication makes Manifest inputs available for a later applicable Project Model build.
- [x] Confirm bootstrap storage with the Operator: the Project DB is disposable and is not the durable source of the Canonical Model. Use the verified Canonical Model shipped with the image for bootstrap; exclude reopen readiness attestation and durable projection receipts from this slice.
- [x] Pin first-slice support to Decision, Model Declaration, and direct fixture-component containment. Reconcile the Lean shared-writer assumption with component-scoped C211/C217 handles; verify same-DB handoff, exact projection-writer correlation, and no false Ready on refusal or uncertainty.
- [x] Promote `AN-S-5364@3` (C217) and `AN-S-5308@4` (C201); archive their predecessors. Active revision selection, focused Lean checks, and the full formal Stage 1 suite passed (`stage1-current-archive.BF4UvZ/stage1-active-full.9RQcv6/stage1-source-loader-duckdb-full.hTCAOt/`).
- [x] Select validation implementation with the Operator: reuse C213's verified instance validator for the named subset; do not run the C213 builder or execute carrier declarations.
- [x] Promote `AN-S-5364@4` as the validator-backed Spec; archive `@3`. The active entry signature, focused Lean controls, and statement cap passed (`c217-promotion-check.D4lNDy/`).
- [x] Verify the scoped C213 validation adapter. Five Decision/Model Declaration carriers traversed native C211, C209 readback, and the verifier-paired C213 package; unsupported Relation input refused the whole batch (`c217-bootstrap-process.kgPVYh/report/`). A Model Declaration's inert formal text was preserved, never executed.
- [x] Verify live C217 publication through native C209/C202. Install the paired image Model via the fixture, validate the selected retained C211 foreground rows with C213, and write valid Atoms, direct Relations, issues, and the formal-hash view in one transaction. A newer staged generation does not replace the selected one; wrong basis and foreign staging receipt are refused before publication. Lost native commit reply produces unknown without retry. Strict native DB and C211 regressions passed with the rebuilt C202 (`c217-native-publication.cKoL02/`).
- [x] Resolve the C201/C217 readiness review: Active C201 separates the owner-scoped DDL receipts; C217 verifies the exact owner-held foreground receipt and emits a parse issue for an undeclared section in a supported carrier. A same-connection forged commit ID with matching supplied effects is refused.
- [x] Wire the live C201 foreground owner to retain the actual C211 result, reserve the C217 job, and report Ready only on the exact matching projection commit against the installed verified bootstrap Model.
- [x] Join native Runtime/C211/C217/DB: actual commit becomes Ready; known refusal, altered C217 receipt after commit, and dropped native commit reply do not. The dropped reply retains the reservation without retry or inferred Ready from readback. Runtime/Loader/native projection regression and joined evidence: `c201-c217-ready.MH65lU/` and `owned-setup-native.HtzjYN/`.
- [x] Rerun the full formal regression on the post-readiness candidate. Stage 1 formal verification exited 0 (`c201-c217-ready-formal.0qKaNh/`), including named refusals and the Lean statement cap. This is bootstrap publication and Ready for the scoped fixture, not live Canon or incremental C217 publication.

Run Runtime, C211 Loader, C217 Projection, C209 and native C202 live on one
isolated Project with a fresh disposable DB. Fixtures may install the
reviewed catalog and load the image's verified bootstrap Model into the
DB, and supply scoped grants. Keep Canon builders, Backend and MCP out of
this live slice. C217 owns Atom and Relation publication and its transaction;
C211 continues to stage without applying the Model. Record readiness only
for an exact matching, settled projection; preserve and report unknown
settlement without retry. Verify both valid and invalid carriers, retained
generation selection, published Atom/Relation rows and hash view, and
known refusal or lost reply without false readiness. Model → Structure →
Formal Spec builder integration follows this work package.

### Stage 1 follow-up: one table, one owner

- [x] Confirm the rule: one component owns both a table's DDL and its row writes. C201 coordinates startup but does not create another component's tables; C209/C202 execute, not own, the DDL.
- [x] Select one shared Schema Setup library. It consumes the governing Table DDL and View DDL Spec Atoms, applies one owner's declarations per call under that owner's authority, and returns the owner's setup receipt. The library does not own or write another component's tables under its own identity.
- [x] Use a Beta-only Libraries grouping for the adapters and shared Schema Setup. Preserve C209/C210 identities, the old import paths, and Current compatibility.
- [x] Revise Draft `AN-S-5354@3` and `AN-S-5308@5` and verify them with pinned Lean. The ownership predicate uses component IDs, not shared SQL schema names; the fixed `stg_atoms` payload is unchanged. Focused proofs and statement counts: `owned-setup-spec.z0tjcO/`.
- [x] Add Beta `LIBRARIES` facades for C209 and the existing bounded file-reader surface, plus shared Schema Setup. C201 checks the C211-owned setup receipt before staging. The native projection fixture installs fixed C211/C217/C213 tables under each owner's grant and writes the verified image bootstrap Model under C213, without running a Canon builder.
- [x] Verify mixed/duplicate/foreign ownership controls, foreign setup receipt refusal, joined native Runtime/C211/C217, and strict DB grant/settlement controls (`owned-setup-native.HtzjYN/`).
- [x] Promote Active `AN-S-5354@3` and `AN-S-5308@5` (archive the predecessors). Runtime's formal startup schedules distinct fixed rosters for C211, C217, and C213 and correlates each setup receipt to its issued writer. Full Stage 1 formal verification exited 0 (`owned-setup-promoted-formal.k8TvuL/`); the older whole-catalog bootstrap remains a separately labeled historical regression.

Keep the shared Canon records (`ops_canon_applied`, `ops_canon_attempts`,
`ops_canon_compile_issues`) out of the preceding live setup change. They must
each have one writer component before live Canon acceptance; a shared schema
does not satisfy that rule. No Backend or MCP work is included here.

### Next work package: Canon table ownership

- [x] Identify the collision: the three shared Canon record tables declare C204, but the C213, C214, and C215 builder flows each write them.
- [x] Confirm per-builder ownership with the Operator. C213, C214, and C215 each own creation, alteration, and row writes for their own output tables and applied-hash, attempt, and issue tables. Preserve one native transaction for each builder's output and applied hashes. Runtime reads the three applied-hash sets; the shared SQL namespace does not confer write authority.
- [x] Draft component ownership revisions `AN-S-5320@3`, `AN-S-5321@3`, and `AN-S-5322@3`; focused Lean checks passed (`canon-ownership-drafts.71oN3R/`). These drafts do not replace the shared record tables yet.
- [x] Allocate and draft nine Table DDL Atoms: C213 `AN-S-5905`–`5907`, C214 `AN-S-5908`–`5910`, C215 `AN-S-5911`–`5913`. Native DuckDB checks over the draft DDL and existing output schemas exercised separate attempts, same-owner issue references, and publication/hash rollback in both directions (`canon-owner-ddl.Vf6wP4/`).
- [x] Draft Runtime's read-only discovery as `AN-S-5334@3`. The candidate Lean roster proves 15 unique table names and checks declared create/alter/write targets against component ownership; focused checks matched all 15 DDL Atoms (`canon-owned-contract.AbyEEa/`). Native DuckDB ran the exact candidate query. The full Stage 1 verifier passed with a separately reported candidate-roster check (`canon-owned-formal.KjzMoG/`).
- [x] Manually promote all nine per-builder Table DDL Atoms to Active at revision 1. The verifier now extracts the 15 Active DDL identities and checks them against the Lean ownership roster. The historical startup fixture still excludes the nine new records. DuckDB candidate regression and the full post-promotion Stage 1 verifier passed (`canon-owner-ddl.Vf6wP4/`, `canon-ddl-promoted-formal.f0wzsO/`).
- [ ] Cut over the schema and builder writer paths together, then retire shared writes and promote the three builder manifests and the draft read-only discovery. Test native issued-grant admission and settlement before wiring live Canon. Candidate target checks do not constitute SQL admission or native grant enforcement.

### Canon execution modes

- [x] Draft bootstrap (local inputs and artifacts, no Project DB access) and regular (admitted Project DB inputs and owner-scoped publication) in `AN-S-5320@3`, `AN-S-5321@3`, and `AN-S-5322@3`.
- [x] Operator confirmed both modes run the full Model → Structure → Formal Spec pipeline: local reads and writes files, regular reads and writes the Project database. EP37 remains a separate existing image installation operation, not a local-to-DB transfer step of either build mode.
- [x] Review and fix the executable mode contract to reject mixed or reordered pipeline stages, foreign scopes, and wrong-mode settlement. Manually promote parent Component Manifest `AN-S-5311@3`, archive `@2`; full Stage 1 formal verification passed (`canon-modes-promoted.oIOOrC/`). The still-Draft builder manifests also carry the regular writer cutover and were not promoted piecemeal.
- [x] Add the local entry path `PROCESSORS_C204/canon_bootstrap.py`. Fresh Model/Template compile completed; the combined CLI run reached the tool time limit in Architecture verification. The Structure/Formal Spec and local artifact publication stages passed in a separate invocation with that same fresh Model output and package. The existing local regression passed (`canon-files-native.QHgxiZ/`).
- [x] Implement separate regular Canon setup rosters for C213/C214/C215; retain C213's smaller image bootstrap profile. Native C202/C209 installed 15 tables with three owner-specific receipts and refused foreign rosters, grants, and issued handles (`canon-regular-schema.T1CsOg/`). The full formal verifier including regular-roster checks passed (`canon-regular-schema-formal.ytBYCD/`). This tests schema setup, not arbitrary SQL confinement or builder publication.
- [ ] Extend validator-backed C217 beyond Decision and Model Declaration to publish the Manifest inputs required by regular Canon; define the retained-input contract first. Do not silently skip unsupported carriers or substitute fixture rows for native projection.
- [ ] Adapt that native snapshot to the C213 Project Model compiler and feed committed bases to C214/C215. Test owner-atomic output/hash settlement, refusal, and lost reply, then compare with the file pipeline on equivalent declarations. The full local CLI must also pass in one invocation.

### Model terminology before Beta declaration projection

- [x] Operator decision: use **Manifest** for the shared ontology's authored Model artifacts; use **Declaration** for real Project artifacts. **Declared Package** remains the project-side name and template, not “Package Manifest”.
- [x] Draft the Model's origin-based naming rule in `AN-S-5724@4`; focused Lean checks passed (`terminology-model.xGJfde/`). The rule applies by authorship, not by Template Scope: a real Project's Model extension is a Declaration, and a shared ontology Manifest can define its Template.
- [x] Inventory the cutover: 404 Active shared ontology carriers and 14 Active Beta carriers with legacy Project tokens (`terminology-model.xGJfde/inventory.json`). The Model draft now has checked origin-specific canonical token pairs, including the unchanged `declared_package` token. The inventory is read-only; a module-name collision check with existing summaries does not establish an import or evidence migration.
- [x] Scope the first migration to Programmatic Beta. Manually replace all 15 legacy Active Component Manifests with Component Declarations, preserve their Solutions byte-for-byte, and pin the current registrations. Rebase the three ownership drafts as `AN-S-5320@4`, `AN-S-5321@4`, and `AN-S-5322@4` (still Draft). Active Declared Packages retain their names and revisions. Full Stage 1 formal verification passed (`beta-declarations-formal.zZfpPJ/`).
- [x] Migrate Beta implementation names at the Project boundary: the Structure renderer emits `component_declaration`, C213 uses `ActiveProjectModelDeclaration`, and the Architecture Model index emits `declaration_templates`. Older Model exports and historical carrier layouts remain intake compatibility only. Seven schema tests, 35 boundary cases, and the real C213 overlay checks passed. This pass did not rewrite the Ontology Blueprint carriers, unrelated inventories, or archived revisions.
- [x] Trace the real ancestors: `C00` Anechoic Project (`AN-S-3037@25`) → `C14` Engine Studio (`AN-S-3039@10`) → `C200` Programmatic Beta (`AN-S-5307@3`). Test the canonical three-node topology with the paired Model and DuckDB in `PROJECT_STRUCTURE_C214/project_ancestry_checks.py`; legacy Project input agrees, missing parent, parented root, and duplicate roots fail closed. This is normalized row evidence, not native root carrier migration.
- [x] Manually promote the actual parent chain: `AN-S-3037@26` Active Project Declaration and `AN-S-3039@11` Active Component Declaration; archive the prior revisions. Lean checks the three authored IDs and preserves the exact prior bootstrap values, Studio layer and viewpoint placement, boundary imports, and guarantee (`ancestor-cutover.4QsK6A/`). A C214/DuckDB control admits those parent identities; C200 has fixture parameters in that control. The Operator explicitly did not require legacy runtime compatibility before the cutover.
- [x] Prototype the exact root Project Declaration intake in private C201/C211 (`AN-S-5352@4`, Draft). A native case stages the actual promoted carrier beside the control directory at `g1` and stages an observed edit at `g2`, preserving both revisions. Missing or nonregular selections and foreign sibling/descendant reads are refused. Existing native Runtime lifecycle cases passed (`exact-declaration-stage.uXNzfw/`). This is not the formal endpoint cutover.
- [x] Publish the exact staged root in the candidate C217 native slice (`c217-root-declaration.5qUU5F/`). Active Model constraint `AN-S-5713@12` admits tier −1 for Project Declaration only within the Component branch; legacy tier 1 remains valid and ordinary Components still reject −1. Fresh C213 Model/package verification, C217 wrong-root/parent/history and inert-code controls, and native `mrt_atoms` readback of the actual root passed. The header containment targets C00; its authored Project Identity is parentless.
- [x] Extend the candidate C217 slice (`AN-S-5364@5`, Draft) to publish the actual C00 → C14 → C200 → C201 declarations and EP15 into native `mrt_atoms`, preserving Formal Solutions. The retained-chain controls reject missing, duplicate, cyclic and mismatched identities and foreign package owners. A standalone Solution remains inert. Remove duplicate authored section payload by reading the exactly checked retained rows inside the publication transaction; keep the C202 request ceiling and no-replay semantics (`c217-retained-chain.WeKxSz/`).
- [x] Reconcile native `mrt_atoms` for regular C211 successors on the same verified bootstrap Model. `native-regular-settlement.log` joined the actual declaration chain at `g1`, an edited Formal Solution at `g2`, and removed EP15 at `g3`, along with regular lost-reply/no-replay and the earlier publication controls. The watcher uses filesystem polling for reproducibility. No new Model template was added.
- [x] Verify the owner-scoped extension-free native cycle: initial `g1` and regular `g2` into staging and MRT; real Lean C213 rebuild using verified canonical imports; confirmed C214 and C215 commits; exact `g2` refresh without a new stage; settled watcher `g3`. The rebuilt content digest is unchanged but the Model commit is new. `native-runtime-verified-imports.BVWNgz/retry.log` exited 0; see `c217-retained-chain.WeKxSz/full-cycle-checklist.md`. Changed-digest/Project Config extension support and remaining Epic work are not closed by this check.

### Stage 1 acceptance trace

1. Start one disposable local Project with explicit Beta selection and read
   its settings. Confirm DB Server health, open or create its database, and
   install the owner catalog. Use its committed Model or publish the shipped
   Canonical Model and Templates when absent. Start the shared watcher.
   Call C203 to start C211 with the Project folder, ANECHOIC folder, and
   Project prefix. Record Project readiness after C217 commits the initial
   Atom projection for that staging batch. Start C206 Backend and then C207
   MCP as separate processes in one container. Correlate each health reply
   to the live child just launched. MCP calls private Backend HTTP over
   loopback; agents use MCP Streamable HTTP. Verify `initialize`,
   `notifications/initialized`, and `ping`. stdio is outside this slice.
2. Use a Project with changed formal sections that trigger a Model build.
   Use the committed projection as input. Commit the Model and Templates
   with the applied hashes, refresh the Atom projection when the full
   applicable Model and resolved Templates hash changes, and commit
   Structure and Formal Spec. Verify all three builder triggers, including
   that an unchanged formal-section hash on a new Atom revision does not
   trigger a rebuild. Read back the outputs on the matching basis.
3. Make a valid incremental edit and verify the affected Atom and Relation
   rows. In the test harness, pause the Model build after its durable start
   receipt pins the input basis at staging generation G, before it settles.
   Make two distinct valid edits to a Model Manifest's formal section and
   wait for a separate C211 commit receipt after each edit (G1, then G2).
   Use distinct formal hashes and leave a Model change pending at G2.
   Verify that neither G1 nor G2 reaches normal projection while paused.
   Release the build and verify from receipts that the original chain
   reaches Formal Spec on G, including any required projection refresh.
   With no further edits, verify one normal projection of G2, none of G1,
   and exactly one follow-up chain consuming the published G2 inputs. Read
   back the final applied formal hash and publications. Synchronize on the
   harness pause and receipts, not elapsed time.
4. Through MCP and the Backend, create a Draft, edit it, and change its
   Status. Check the two-tool catalog, the saved replies, and the
   resulting files, staged rows, and published Atom and Relation rows.
   Review the exact code used by this trace for extra behavior. Implement
   these tools after the Backend and MCP service slice is verified. Exclude
   Console routes and Bookmark storage.
5. With the same Backend and MCP children and client session, run the real
   Model, Structure, and Formal Spec builders, verify the same-generation
   refresh, and ping again. Stop only C202; C201 must cease reporting that
   Project Ready without restarting C202 or replaying work. Service health
   and MCP ping are not Project readiness. Project-dependent routes must
   consult current Project readiness.
6. Keep a second Project admitted concurrently under its own root, database,
   grants, and instance ID. The first Project's DB exit must not affect the
   second Project's Ready status or its next staging and projection commit.
   This checks independent owners, not shared Backend/MCP routing. At stop,
   confirm the service children, watchers, and both DB children have settled.
7. Require generated property-based and model-based tests, broad source-to-Lean
   checks, and exact source bindings. Record unsupported claims as unverified.
   Check typed errors and native transaction settlement directly.

The native service lifecycle run (`native-service-lifecycle.H6YVuW/native-final.log`,
exit `0`) verifies the happy-path service session, same-generation rebuild and
refresh, DB exit, peer edit, and cleanup. It does not verify shared routing,
container startup, the three-trigger queue trace, or live C218 tools.

### Shared Project routing milestone

Run two admitted native Project owners behind one Backend and one MCP process.
Read current readiness over the private Backend HTTP route and the MCP
`anechoic://project/readiness` resource. Both use an explicit root and instance
pair and that Project's admission credential. Read A, B, then A through the
same service processes. Reject an A-root/B-instance pair and a credential for
the other Project. Stop A's C202; A reports not Ready and B stays Ready. Neither
service restarts, and the MCP client can still ping. No implicit default,
Project discovery, or lifecycle tool invocation is part of this milestone.

Native verification: `shared-routing.GPhAH7/native.log` and `native.exit` (0).
Two fresh databases and independent grants were used. This verifies the
readiness routes through two child processes, not a packaged Beta container
or tool routing. The owning Backend selection revision is still Draft.

### Settings-driven multi-Project startup milestone

- [x] Review the existing Global Runtime settings, Project Declaration, C201
  admission and C206 selection Atoms. Update and review the owning Drafts
  before implementation. Do not add a standalone Spec document.
- [x] Start C201 from one explicit global settings carrier. Select only its
  enabled Project roots, read each exact Project Declaration, and create a
  separate admitted runtime context for each root. Do not let Backend or MCP
  discover roots, choose a default, or issue DB grants. Startup-triggered
  work receives its scope from C201; request-triggered work receives the
  admitted binding through C206. Each component uses its own issued handles.
- [x] Open one shared C206/C207 pair after confirmed Project startup. Use real
  C202 databases and C211/C217 receipts. Include a valid unlisted Project
  on disk and verify it is neither started nor routable. Verify a listed
  root with no matching declaration is rejected before service launch.
- [x] Add these cases to the repeatable native end-to-end suite alongside
  initial settings and declaration intake, bootstrap and regular staging and
  publication, the real Canon rebuild and exact retained refresh with the
  services alive, MCP initialization and ping, A → B → A readiness routing,
  mismatched and foreign bindings, stopping only A's DB, a successful edit
  and publication for B after A stops, and orderly shutdown. Report each
  case and do not substitute an earlier scoped pass for the joined run.

The C201 candidate passed the Active endpoint suite with the candidate body
in an isolated overlay (`c201-discovery-spec-review.ud1uOW/verify.log`, exit
`0`). The revision was subsequently promoted with the process lifecycle
adoption. The native joined discovery case and all five cases
in `verify_stage1_e2e.py` passed (`settings-driven-e2e.XJgF8z/discovery.log`
and `suite.log`, both exit `0`). Discovery ran from TOML and real declarations;
only issued grants and the bootstrap image were provided by the trusted test
port. Production grant issuance, the packaged Beta container, and C218 tool
calls are separate.

### Top-level process lifecycle traits

The Active process lifecycle traits distinguish task, resident request, and
resident event-source processes. The Runtime, DB Server, Backend, and MCP
Component Declarations adopt the resident request role; their predecessors
are archived and their registration pins updated. In-process watchers,
loaders, builders and tool calls are not process-role adopters.

The Stage 1 verifier checks the registered adoption roster. The focused
mutation run (`process-roles-promoted.9FkhK2/mutations.log`, exit `0`)
rejected six deliberate violations of the declarations and modeled
transitions. It does not claim live process conformance.

### Live Atom lifecycle tools milestone

- [x] Review the two registered C218 Endpoint Atoms and their C206 and C207
  peer contracts against the installed implementation. Check request and
  reply shapes, lifecycle legality, carrier rendering, file authority, and
  stage/publication settlement. Resolve gaps in the owning Atoms, then
  review the updated Contracts and Solutions before exposing a live tool.
  Keep unresolved semantic decisions explicit; no standalone Spec.
- [x] Expose only create/update Atom and change Atom status in the Stage 1
  tool catalog. C207 forwards the selected Project binding, C206 admits it
  against current C201 readiness, and C218 alone executes the file effects.
  Do not add a tool process, a default Project, or a direct database writer.
- [x] In the shared-pair native suite, create one Decision Draft, edit the
  exact same Draft, then change it from Draft to Ready. Promotion to Active,
  other Templates, and copy or revise modes are outside the first live slice. Correlate the three tool replies
  to the correct Project and owner operations. Verify exact file effects,
  retained staging generations, and the Atom and Relation publication or
  exclusion required by each status. Verify that the other Project is
  unaffected and that its credential cannot dispatch against the target.
- [x] Keep transport and catalog checks separate from actual file and native
  publication evidence. An MCP handshake, typed Lean fixture, or file-only
  change is not acceptance for this slice. Add the joined tool case to
  `verify_stage1_e2e.py` and preserve the existing native cases.

Before the implementation, Beta dispatch stopped at readiness and the
Current file helpers used different wire replies and catalog bindings. The
Active C218 successors preserve the Beta reply shapes; their predecessor
revisions are archived and their registration pins are updated. The native
Decision preflight (`lifecycle-decision-preflight.OlSBsK/native.log`) confirmed
Draft and Ready publication and containment to the retained Component, after
correcting C217's use of fixture containment for exact-root Decisions. This
used direct fixture file changes, not a live tool invocation.

The joined native run in `stage1-decision-tools.D2lCz1/native-final.log`
(exit `0`) verifies two actual service processes, the exact catalog,
credential isolation, all three correlated file replies, and native retained
staging and publication at `g2`–`g4`. C218 used a separately issued read-only
handle and the verified Model validator; it did not write Canon or staging
rows. The six-case suite is reproduced by `stage1-decision-tools.D2lCz1/run.sh`
and passed (`suite.log`, exit `0`). The post-promotion Active formal suite
passed as well (`stage1-tools-active.1Q3PwK/verify.log`, exit `0`).
The approved native MVP scope excludes
production grant issuance, a packaged Beta container launch, promotion to
Active for tool-authored Decisions, changed-digest Model refresh, and the
broader trigger-queue and source-to-Lean acceptance work.

### Work through the Stage 1 scope

1. Check the Component structure and the purpose of each owner. Resolve missing owners, overlaps, and unnecessary Components.
2. Create or update the Endpoint Contracts. Review the whole stage together. Check caller and provider agreement, parent Access limits, inputs, outputs, errors, and side effects.
3. Create or update the Solutions. Use the Model Builder as the reference. Each Endpoint's annotated Solution function shows the flow and calls named helpers for its steps. Check the Solutions against the Contracts in Lean.
4. Map the checked Endpoints to the real code. Pin the exact source regions and distinguish implemented paths from fixture or partial paths.
5. Record what is missing, what can be removed, what needs a fix, and what needs a rewrite. Cite the Contract and source evidence. Use these dispositions to select the implementation work for the stage.

### Implementation roadmap

1. **Local database boundary.** Bind C202 health, create, open and execute to the Rust DB Server. Bind the five C209 operations to those calls in the shared Python Adapter. Reuse compatible DuckDB and socket code. Check exclusive create, RO and RW opens, parameterized reads, native transaction settlement, and reply correlation against the Contracts.

   Ordinary RO and RW calls each execute one bound statement. RO uses a native
   read-only transaction. RW trusts the authenticated local DuckDB administrator
   and does not impose per-object or cross-database SQL restrictions. It returns
   one result slot with a matching receipt after commit. Keep atomic batches
   only for authorized internal operations such as catalog installation and
   publication, returning their ordered results with the matching receipt.
   Exercise ordinary multi-statement refusal, authorized atomic batches, and
   local cross-database SQL in disposable functional checks.

   Keep error payload correlation at both hops. Require native abort
   evidence for the exact connection and transaction. If a reply cannot
   settle a possibly dispatched create or write, report its outcome as
   unknown.

   C202 keeps one live connection per path and logical access mode for each
   server instance. Both modes connect to the same native database and
   configuration. Qualify reuse, commit visibility, and the one-statement
   native read-only transaction on the exact Rust-linked DuckDB build.
   Qualify Stage 1 startup with base DuckDB and project Atom Relations
   with ordinary SQL.

   Keep each RW connection with its active transaction until confirmed
   settlement. If it is still owned, return `write_connection_busy` for the
   new invocation before dispatch. Preserve the prior write's settlement
   and keep the declared refusal rules.

   Check C209 provider caller declarations against the admitted inventory
   and check each caller's RO or RW Access separately.

   Check the nine Solution signatures against their Contracts. Check both RO and RW routes together without changing Endpoint names. Refuse blank transaction IDs before dispatch.
2. **Project startup.** Bind C201 startup to C210 input reads and the verified C202/C209 boundary. Open or create all enabled Project databases. Prepare their catalogs and read the committed Model and Structure bases together. If the Model is absent, initialize it and its Templates from the shipped Canonical bundle. Then use the same watcher, C211 staging, and C217 Atom Projection sequence on every startup. Verify the ready receipt against the staged batch and committed Atom projection in the same database.

   C201 binds an enabled root and its Manifest to one serving Runtime. Verify that an accepted Start remains Starting until foreground projection commits. Give each Loader its admitted roots on the existing watcher. Stop releases the binding after the owner confirms settlement for that exact Runtime and watcher.

   Keep service health and Project readiness separate. C201 uses the initial C211 commit to admit the C217 projection. Record readiness on matching C217 completion and retain any later staging already accepted by Runtime.

   Reuse [C30's RO read surface](../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/ADAPTERS_C30__pub.py#L114) for C210 intake where it fits. [Current C21 startup](../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/gateway/direct_gateway.py#L44) selects a Project gateway. C201 needs its own enabled-Project roster, ordered startup and readiness binding. Verify the catalog and the Model basis on the opened database.

   Reuse [C59's path staging pattern](../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_runtime/atom_staging.py#L187) where it fits C211. Bind C211's model-agnostic staging and C217's Model-based projection to the same C209 database. Check the DuckDB lowering of C217 validation against the [C213 Model validator](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine/entity_validation.lean). Check the actual DB commits and C206 readiness readback in the disposable Project.

   The typed C211 and C217 Specs use the owner table lists from the Beta data flow. The Lean fixture passes C211's committed staging receipt to C217 and then passes C217's matching commit to C201. Bind the C211 commit to the retained STG snapshot in the C217 writing transaction. Bind the owner SQL compiler and C209 commit path on the selected database.

   Admit the watcher on the verified database, catalog, and committed Model
   basis. Use the startup Solution's committed basis on reopen. Use the
   same Current and Last handled comparison after projection, including on
   first startup. Project Config Manifests already in files enter that
   comparison after staging and projection. Each triggered builder owns
   its Last handled hashes and attempt records.

   C204's `prepare_schema` accepts the installed catalog's exact basis and returns a matching C209 commit receipt. It installs the owner DDL without row-publication Access. Bind C210's startup paths to the configured settings, enabled Project Manifests and database locations. Use issued, scoped handles for the Project reads and lifecycle writes after admission.
3. **Canon builders.** Run Model, Structure and Formal Spec in dependency
   order when Runtime detects changed formal sections. Verify the committed
   outputs and applied hashes. Keep warning and error cases in the
   formal and focused Contract checks.

   C201 compares Current and Last handled formal section hashes in one
   Project snapshot. A change to prose, a revision number, or a staging
   generation alone leaves those hashes unchanged. A newer staging generation can refresh the
   input of an already queued build. Update its queued and admitted basis
   together, leaving the running build on its original inputs.

   Track Formal Endpoints separately from Formal Solution. Adding, editing,
   or removing an admitted Formal Endpoints section queues C214. Its
   confirmed Structure commit queues C215. Dispatch requires the selected
   builder's durable start receipt for the same attempt.

   When a Model build commits, C201 queues Structure and Formal Spec in order,
   even if their formal-section hashes match. Every confirmed Structure
   commit also queues Formal Spec. Merge duplicate triggers for the same
   Project.
   Verify both Model-only and Structure-only changes through the Formal
   Spec dispatch.

   C211 stages independently while C217 and C213 read committed snapshots. C213 reads Project Model manifests from `atom_processor.mrt_atoms` after C217 validates them. C213 computes SHA-256 over the full applicable Model and resolved Templates. If that hash differs from the committed Atom projection, retain the staged generation and queue C217 against the new hash. Structure and Formal Spec consume the matching projection.

   Every Model rebuild starts from the full Canonical Model and applies the
   admitted Project Config Manifests. Use that same build after initial load
   and after later edits.

   Queue Atom projection from C211's committed change list. C217 updates
   affected rows in place, including removals, old and new rename paths,
   and affected Relation counterparts. Compare the physical table
   definition after a Model change. Replace `mrt_atoms` and its hash
   view only if the definition changed. When it agrees, revalidate and
   apply row differences in place.

   C201 finishes the running Model, Structure, and Formal Spec chain on
   its admitted inputs, including any projection refresh it needs. Changes
   that arrive during the chain merge into one pending build per Project.
   After the chain finishes, run that pending build once on the latest
   complete inputs. A later edit or revert updates the pending inputs
   through the same rule.
   C211 continues committing staging while the chain runs. Pause normal
   STG-to-MRT projection. If the chain needs a Model refresh before Structure,
   C217 reads its retained staging generation. After the chain settles, project
   the newest unpublished staging generation once. Use snapshot reconciliation
   when intervening commits were coalesced, then discover any follow-up build
   from the published Atom rows. Verify this ordering with two staging commits
   during one chain. Bind each C217 write to its exact C211 attempt and generation.
   Preserve a single published Atom table. Keep the focused checks for staging
   release and uncertain settlement.

   C217 maps supported authored headings through the resolved Template in a
   DuckDB view of the retained staging generation. It exposes normalized content,
   formal sections, and per-path section errors to the projection program.
   Canon reads the canonical columns. C217 declares the two schema effects separately from row writes and
   uses the same transaction for its table, rows, and view.

   Use the Lean-generated DuckDB table definition. Keep row movement
   from STG through INT to MRT inside DuckDB. Publish from INT with
   INSERT BY NAME and correlate rejected candidates by source path.
   Compute formal section hashes in the existing SQL view. Run one
   DuckDB query to compare Current with Last handled and return the
   distinct affected builder kinds. Keep dispatch and pending builds in
   Engine Runtime. Use the published Atom table as the materialized
   result of the C217 transaction. Preserve that transaction's choice
   between an incremental write and a schema replacement.
   Verify complete SQL-to-Lean Model parity, including custom predicates,
   Template admission, typed references, derived Properties, direct
   counterparts, and transitive Relations. Refuse preparation of a SQL
   plan with missing rule coverage. Verify the relevant cases on both
   canonical and extended Templates.

   Close the builder side of that receipt in C213, C214, and C215. Bind
   the attempt's start record and terminal update to one identity in
   `canon.ops_canon_attempts`. The public build command supplies a
   trigger. The builder reads its own published inputs.
4. **MVP lifecycle through MCP.** Bind the two C218 tools through C206 and
   C207. Forward the selected Tool's own result or typed error. Check the
   Project folder, session and exchange correlation with CodexHook. Keep
   Project readiness separate from transport health.

   Check the C218 Change Status Contract and both forwarding Contracts on
   `{ref_id}` for success. C218 returns the Ref ID of the requested revision
   after the change, using its confirmed Atom ID and version. Derive it from
   the saved Atom so promotion returns its resulting reference. Create or edit
   returns `{source}`. Keep file receipts in C218 and forward both success
   results unchanged through C206 and C207.

   Reuse the public tool HTTP route and MCP Backend client. Limit the
   installed Stage 1 registry to the two lifecycle tools. Verify the
   declared refusal and unchanged files in the focused Contract checks.

### Finalize the Model Engine formal Spec pilot

Use [C213's Component Manifest](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/_SWE/AN-S-5320-SWE-COMPONENT_MANIFEST--declare-project-model.md) and [the `build_model` Endpoint](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/PROJECT_MODEL_C213/_SWE/AN-S-5359-SWE-DECLARED_PACKAGE--build-model.md) as the review basis.

Complete the C213 Access, Endpoint Contract, typed Solution, and applicable Behavior Trait proofs. Check the bootstrap handoff, read, compile, publish, record, and reply paths in Lean. Keep runtime wiring and disposable database qualification as implementation work after this Spec check.

Load C200's Active formal Policies into Spec validation through the generated `Policies` import. Check each Lean module and its dependencies. Use each Policy's declared scope.

Use the typed Endpoint reply as the pilot target. The older Canon comparison still exposes commit details. Verify the wire shape against the pilot Contract when the Runtime transport is bound.

Engine Runtime owns change detection and triggers the builders. Apply [Build on Runtime triggers](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SWE/AN-S-5863-SWE-BEHAVIOR_TRAIT--build-on-runtime-triggers.md) to their Solutions. C213 commits the Model, Templates, and Last handled hashes together after a successful build.

C213 reads `atom_processor.mrt_atoms`, which C217 initially publishes from staged Atoms using the bootstrap Model. Verify that input handoff before binding C213. The Current DB Adapter has no C213 read or write handle. Bind the required model input read and publication through C209.

Pin the required published Atom columns and the mapping from one DB snapshot to C213's `ActiveModelManifest` inputs. Include exact revision and source, the module name, Template, Active status, Header validity, Viewpoint, body, and any declared parent dependency.

Bind the [C213 compiler](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine/verify.py) to export the complete applicable Model, including normalized validation rules, derived formulas, and resolved Templates. Use that output to compute the published SHA-256 and carry the matching commit into C201. The [foundation fixture](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/verify_foundation.py) still uses synthetic Manifest rows. The [Canon queries](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/CanonAtomInputs.lean) have separate disposable DB evidence against C217's generated schema.

Exercise valid and rejected Project Manifests, empty input, all-skipped input, and failed publication in a disposable Project database. Check the Model, Templates, Last handled hashes, attempt record, diagnostics, and caller reply against the same build. Use that verified publication as the input to the Structure processor.

Include a valid formal change that produces the same Model and Templates. Check that the triggered build follows the same publication path and that Runtime treats the input as handled after success.

### Complete and review the Stage 1 formal Spec

- Check C202 and C209's nine database Endpoints, connection ownership, typed errors and native settlement.
- Check C201 startup, readiness, watcher and builder triggers with C204 catalog installation and the typed C211 and C217 foreground handoff. C204 installs and verifies the fifteen fixed Stage 1 tables. C217 publishes the generated Atom table and its hash view in one transaction. Check fresh and compatible reopened databases. Tie native definition evidence to the DB Server's DuckDB build.
- Use the generated [Atom schema](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/PublishedAtomSchema.lean) and verify that the
  [DuckDB projection agrees with the Model](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/AtomProjectionCommands.lean).
- Generate the flattened `mrt_atoms` schema from the effective Model and resolved Templates. Keep the revision key at `Header.Identity.ID` and `Header.Revision.version`. Generate authored and derived Relation columns from the admitted catalog.
- Verify add, edit, rename, delete, invalidated carriers, and Relation
  counterparts against fresh projection results. Check table identity
  through a staging delta and a same-layout Model change. Check a
  changed Model column, coalesced staging coverage, and a rejected
  transaction without losing the previous publication.
- Bind C217's generated schema, rows, and Current formal hash view to the same committed Model basis. Verify fresh startup, a Model extension, a failed refresh, and the named publication inputs for C213, C214, and C215.
- Complete C210's RO file reads for startup and capture, and its RW operations for the Atom Revision Lifecycle Tools. Preserve the verified readback and the exact prefix of completed edits on failure.
- Check the C213 bootstrap and Canon builder sequence through C214 and C215 against the published table interfaces and the declared Runtime triggers.
- Verify C214 and C215 against their authored Solutions, including Endpoint Flow, Model and Structure basis, admitted rows, skipped dependencies, warnings, and exact commit effects. Changes to direct Endpoint membership go through C214 before C215. C201 advances from each owner's committed output pin. Bind the verified read, compile, and commit ports to the Stage 1 implementation.
  Run Component reachability and unique Active source and package Identity matching in DuckDB.
  The local builder checks exercise these queries with normalized snapshots.
  Bind them to the selected Project database and committed bases for Stage 1.
- Check both C218 Solution signatures against their own Contracts.
  Verify create or edit and change status through C206 and C207. Stage 1
  covers the lifecycle tool catalog, invocation and service health. Keep
  Console work and the other tool families outside Stage 1.
- Review the complete set against the Model, Structure, Component Access, Endpoint replies and existing source. Record implementation gaps in this roadmap. Keep live qualification as separate evidence.

### Map Beta Studio from declarations to code

Use the [Beta formal inventory](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/README.md) as the starting point. Pin the exact Model, Structure, Spec revisions, and source commit. Derive the Component and API Endpoint inventory from the declarations. Record Draft and Active status.

Stage 1 verification selects Active Specs by default. C201 declares startup in its Component Declaration's Formal Solution. C203 owns start_loaders and stop_loaders. Its first C211 load confirms enumeration of all admitted roots before it reconciles the staging table. Startup binds the issued database handles to schema, Model, staging, and initial Atom publication.

The starting map is C200 Programmatic Beta with these owners. Verify the map against the formal inventory before changing it.

- C201 Engine Runtime owns bootstrap, service startup and health, and scheduling.
- C202 DB Server owns database create, open, SQL execution, and health. C209 DB Adapter and C210 File Adapter expose the shared RO and RW modes. Map catalog installation and maintenance to their declared owner.
- C203 Source Loaders starts and stops the C211 ANECHOIC Loader on the shared watcher.
- C204 Processors contains C213 Project Model, C214 Project Structure, C215 Architecture, C216 Implementation Analysis, and C217 Atom and Relation Projection. Map the work to each processor's published inputs and outputs.
- C205 Tools contains the C218 Atom Revision Lifecycle Tools for the MVP. C207 MCP exposes those tools through C206 API Backend.

Bind each Component ID to the folder or package roots it owns. Check folder
ownership against Project Structure, including nested Components. Bind each
implemented Endpoint ID to its exact module, exported handler, and qualified
Code Units (functions or methods). Record the source commit, relative paths,
and source locations. Use the IDs as the binding keys so that paths and names
can change. Detect missing, stale, ambiguous, and overlapping bindings.

Record the owning Component and Endpoint for each verified source region.
Trace delegated work to the callee Endpoint's binding. Keep unmarked helpers
with their owner. Bind the Contract, Solution, callers, Access, effects, and
verification evidence to the same source revision.

Reuse the Realization Graph and Spec Bind checks from [AN-T-4321](AN-T-4321@1-draft-EPIC--lean-spec-and-realization-validation.md).
Apply them to the Stage 1 slice without waiting for Studio-wide Realization
coverage or automatic conformance publication.

Use a Component for a distinct responsibility. In the Declaration format,
Formal Access and Formal Contract have separate sections. A Component
Contract may declare several Endpoints, which its Solution may implement.
A Component also contains Packages. Each Declared Package declares one
Endpoint or one Schema. Each Schema has its own Package.

An Endpoint declares the input and output of a callable protocol binding.
Map each Endpoint to its actual implementation. A Schema declares data
shape in SQL DDL or JSON Schema. Map it to its definition and owner.

Apply authored size standards to those regions. Keep private helpers with their owner. Apply inherited Method Standards, governing Policies, and the Behavior Traits adopted by each Contract or Solution.

Check the Contract first for inputs, outcomes, and effects. Check the Solution for branches, calls, and error delivery. Reference the compiled Model for Model rules. Record gaps, overlaps, undeclared effects, unresolved calls, and Current code the v0.6 slice can retire.

### Complete local Architecture and Realization verification

1. **C215 Architecture.** Run the local Lean compiler on each published
   Endpoint's authored Contract and Solution. Check the Endpoint
   tag, request, reply, declared calls, and effects. Check every branch
   of a supported Solution graph. Resolve child calls against the admitted
   provider's Contract. Skip rejected Specs with source diagnostics and
   propagate the skip to dependent Specs. Use the locally published Model
   and Structure as inputs and read back the checked Architecture.
   For a successful publication, require the commit receipt for the same
   invocation and candidate.
2. **C216 Spec–Realization Conformance.** Read the selected implementation
   files and exact Spec Bind records locally. Resolve the Component folder,
   Endpoint ID, and Code Unit. Extract import and call sites without
   executing Python. Apply the checked Contracts and export grants at the
   resolved coordinates. Report violations and retain unresolved sites
   independently. Bind the report to the exact source and formal basis.
   Report a missing required binding even when there are zero resolved
   violations.
3. **Stage 1 evidence.** Run the existing Model and Structure builders
   through both checks in a disposable Project. Verify a valid call, an
   invalid Solution, an undeclared implementation call, and a dynamic
   call with no verified target. Reuse the local checker outputs when
   wiring the Stage 1 Runtime. Unsupported behavior remains unverified.

   Test one Component Manifest with two directly declared Endpoints.
   Read both identities from the committed Structure. Check and read back
   both Specs against the same Component Contract and Solution. Make
   one Solution invalid and verify that its dependent Spec is skipped.

   Use [verify_local.py](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/verify_local.py)
   with the compiled Model JSON, local declaration and binding snapshot,
   staged source directory, receipt path, and Lean executable. The
   command writes the receipt before returning a distinct result for a
   violation or an unverified finding. Supply `required_endpoints` in
   the snapshot to check a named local slice. By default the verifier
   requires a unique source binding for each Endpoint in the published
   Structure. The first local source resolver
   covers direct Python imports and calls in bound functions and methods.
   A supported non-basic Solution has a Lean conformance proof for its
   exact graph and Contract. The existing builder proofs continue
   to cover the authored C213, C214, and C215 Solutions.

### Verify declarations and realization

C213 checks Model Manifests and their import graph. C214 checks published
Identity and parentage against that Model. C215 checks Formal Spec
admission and Solution evidence on the published Structure. C216 owns
Spec–Realization Conformance through `check_spec_bind`. Apply its
binding and comparison rules locally in Stage 1. Defer automatic
conformance publication. Require generated property-based and model-based
tests and broad source-to-Lean checks for Stage 1. Record unsupported
source behavior as unverified.

1. **Formal Manifests.** Check the compiled Canonical and Project Model,
   including schema, inheritance, constraints, and reference resolution.
   Validate Project Structure Identities and parentage against that Model.
   Validate Architecture against the same Model and published Structure.
   Pin the input and output basis at each step. Reuse
   [AN-T-4322](AN-T-4321@1-draft-EPIC--lean-spec-and-realization-validation/01_draft/AN-T-4322@1-draft-TASK--verify-and-bind-the-formal-spec-chain.md).
2. **Contracts and Solutions.** Resolve every referenced Endpoint and
   Behavior Trait to one applicable declaration. Check Trait applicability
   and obligations at each use. Check each Solution against its Endpoint
   Contract. At each call in a higher-level Solution, check the child
   Contract and Solution against the expected step, including error
   propagation and how outcomes and effects compose.
   Check imports and calls in both Specs and code. An import requires
   consumer Access and a provider export admitted for that consumer. A call
   requires consumer Access, admission by the provider, compatible request
   and reply types, and declared delegated effects. Check child Access against its
   parent. Reuse [AN-T-4323](AN-T-4321@1-draft-EPIC--lean-spec-and-realization-validation/01_draft/AN-T-4323@1-draft-TASK--check-lean-boundaries-against-the-realization-graph.md).
3. **Property-based testing.** Generate valid and invalid requests and data
   from the Model, Contracts, and adopted Traits. Run them through the bound
   Endpoint entry point. Compare replies, errors, warnings, and effects
   with the formal expectations. Retain the seed and minimized failing case.
   Reuse [AN-T-4324](AN-T-4321@1-draft-EPIC--lean-spec-and-realization-validation/01_draft/AN-T-4324@1-draft-TASK--generate-implementation-tests-from-lean-contracts.md).
4. **Model-based testing.** Generate action sequences from the formal
   transitions and Solution branches. Compare each outcome and state
   change with the model. Record the explored bounds and a reproducible
   failing trace. Reuse [AN-T-4328](AN-T-4321@1-draft-EPIC--lean-spec-and-realization-validation/01_draft/AN-T-4328@1-draft-TASK--generate-stateful-tests-from-lean-transitions.md).
5. **Source-to-Spec checks.** Extract imports, calls, control flow, and
   effects from the actual bound modules and Code Units. Use resolved AST
   and Realization facts where sufficient. Translate supported slices to
   Lean when that enables a stronger check. Record the translation
   assumptions and compare in both directions to detect missing required
   behavior and undeclared behavior. Reuse
   [AN-T-4325](AN-T-4321@1-draft-EPIC--lean-spec-and-realization-validation/01_draft/AN-T-4325@1-draft-TASK--compare-ast-behavior-with-lean-solutions.md) and [AN-T-4326](AN-T-4321@1-draft-EPIC--lean-spec-and-realization-validation/01_draft/AN-T-4326@1-draft-TASK--pilot-direct-lean-verification-of-a-pure-function.md).

### C202 Rust-to-Lean pilot

- Use Autoform's Rust route: Charon extracts Rust MIR and Aeneas translates it
  to Lean. Pin the Autoform revision, Rust extraction toolchain, Aeneas,
  Charon, Lean, and the compiled input source. Do not switch the C202
  production toolchain to the translator's nightly.
- Start with the pure write statement-count decision called by the bound
  `execute_query` entry point. Feed the actual production source into a
  disposable Cargo library; do not prove a hand-written substitute for it.
  Compare the generated Lean definition with the ordinary-singleton and
  authorized-internal-batch rule in `DbAdapter.lean`. Cover zero, one, and
  multiple statements in both invocation classes. Keep an out-of-bounds or
  wrong-authority control that the check must reject.
- Record translation success, Lean comparison, and runtime evidence as
  separate results. Keep named holes and out-of-scope behavior visible;
  this pilot does not prove socket I/O, authentication, DuckDB FFI, or
  transaction settlement. Keep the real-process and copied-Project checks.

Pilot evidence: C202's one arity helper translated without holes, and Lean
proved agreement with `writeStatementCountAllowed` for every `u32` and both
internal-grant values. The ordinary two-statement acceptance control was
rejected. See the [proof and reproduction instructions](../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/verification/README.md).

### Generate functional cases for unproved DB behavior

Use the formal settlement and dispatch rules to generate C202/C209 reply
cases. Run them through the real C209 adapter and a real C202 rollback on
a disposable database. A test-only relay varies or drops the reply after
settlement. Check the caller's classification, exactly one write submission,
and unchanged database state. The copied-Project DB acceptance canary must
compile and run the generator from the candidate spec in the copy and execute
the resulting cases. A standalone SQL smoke run or a pre-generated fixture
cannot satisfy this gate. Do not generate function-level tests for the
already-proved Rust arity helper. Retain the native canary checks for effects
the Lean model does not execute.

### Check for extra MVP behavior

For each named Stage 1 slice, trace the actual startup and request entry
points through the bound Endpoint and its helpers. Compare the exposed
operations, conditions, replies, calls, and effects with the applicable
Model, Contracts, and Solutions. Include reused code reachable from the
MVP path. Internal algorithms may vary within the declared behavior.

Derive the Endpoint inventory from the compiled Structure and compare it
with the installed catalog and the startup and request routes used by the
slice. Require a source binding for each required Endpoint. Check every
exposed route against its exact Contract, including inherited routes.

Run the [Declared Behavior checker](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/policy-library/declared_behavior.py)
with `--require-declared` against the pinned candidate and reviewed
Endpoint authority. Lean checks each recognized effect's operation and
operands. Use Code Access, supported code-to-Lean checks, and disposable
happy-path readbacks to check the other observable behavior. Include a
control that adds an undeclared effect to an otherwise successful path,
such as copying the Project database to a second file.

Run an independent agent review from the implementation back to the
Spec. Follow reachable helpers, configuration branches, and library
defaults. Look for extra Endpoints, writes, databases, services,
restrictions, or fallback on the MVP path. Record the Endpoint, exact
source site, governing clause, and a reproducible witness or the missing
evidence. Turn repeatable findings into a mechanical check. Resolve each
confirmed extra behavior against the Spec before accepting the slice.

For each in-scope formal claim, record its exact declaration, bound
implementation, check, and result. Use an automated check for every
mechanically checkable claim. Exercise each new checker with a valid control
and a deliberate violation. Preserve the exact source site, unresolved
behavior, and reason when a claim remains unverified. A skipped Manifest,
unresolved binding, or unsupported source construct supplies no passing
evidence. Retain every confirmed violation. Keep the Stage 1 functional
happy path and test the declared refusals without adding product safeguards.

### Select the ANECHOIC Loader implementation for the MVP

Use C211's [load_anechoic Contract](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/SOURCE_LOADERS_C203/ANECHOIC_LOADER_C211/_SWE/AN-S-5352-SWE-DECLARED_PACKAGE--load-anechoic.md) and the [proposed Beta catalog](../AN-T-3463-EPIC--move-dbt-style-data-pipelines-into-duckdb/ASSETS/01_draft/AN-T-4513@1-draft-SPEC_PROPOSAL--define-the-programmatic-beta-project-database-schema.md) as the comparison basis. Resolve differences between the Contract, Solution, and Table DDL before implementation.

Use C211's Table DDL for staged Atoms, load attempts, and [ingestion issues](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/SOURCE_LOADERS_C203/ANECHOIC_LOADER_C211/_SWE/AN-S-5865-SWE-TABLE_DDL--define-anechoic-ingestion-issues.md) in the staging test.

After bootstrap, consume events from the shared watcher and run initial and incremental capture. Parse the carrier format and stage filename, filepath, header JSON, and content JSON through the RW DB Adapter. Write ingestion issues and attempt outcomes to C211's own tables.

C217 validates Atoms against the Model and publishes the Atom projection. C202 executes the SQL.

Use a narrow C211 Loader that receives events from the shared watcher,
parses the carrier format, and writes to the Project database through the
DB Adapter. Reuse compatible pieces from C30's
[Rust carrier parser and event source](../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/atom_ingest/src/atom_ingest__shared.rs).
Reuse the path-delta pattern from
[C59 staging](../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_runtime/atom_staging.py)
where it fits. C59's full staging path takes a Model hash and writes
containment and admission fields. C30's standalone path opens a separate
capture database.

Run the shared fixtures and the disposable Project acceptance trace on
the selected implementation using the real Beta staging catalog. Test an
initial load, create, edit, move, delete, malformed format, parseable
content that violates the Model, and database failure.

Read back staging rows, issues, and attempt outcomes. Check the same committed state after a full scan and the equivalent incremental sequence. On failure, deliver the declared error and record only confirmed effects.

Selected implementation: the [Beta C211 port](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/SOURCE_LOADERS_C203/ANECHOIC_LOADER_C211/README.md) copies the bounded C30 carrier parser and uses C209 for its three declared tables. Its generated cases check the real endpoint against Lean, and its isolated native process check reads back retained staging, issues, attempts and uncertain settlement. The canary also drives create, edit, and move through the real C30 watcher and bounded reader. Keep the gate open for Beta C201/C203 startup ownership, the C210 endpoint binding, and the joined C217 publication trace.

Check the C211 → C209/C202 composition separately in `C211DatabaseAlignmentChecks.lean`: use the staging transaction produced by the Loader, require the named batch authority for the same Project, Runtime, and database, and validate the full transaction result before projecting its receipt. Incomplete post-dispatch settlement must stay unknown rather than causing a failed-attempt write. This is spec-to-spec evidence, not evidence of a live Loader or SQL execution.

### DB and C211 review issues and regression gates

Record the review findings under [AN-T-4515](../../ISSUES/01_draft/AN-T-4515@1-draft-PROBLEM--stage-1-formal-spec-checks-miss-required-evidence.md). For each closed finding, keep the spec obligation, the live or formal validator, and a deliberately invalid control that the validator must reject. A rejected setup or an unavailable tool is not evidence of rejection.

| Finding | Specification and verification requirement |
| --- | --- |
| Original DB caller lost at the transport | Bind the Runtime-issued original component to the open grant, connection, execution grant, and request. C209 remains the authenticated peer; the request cannot grant itself a different origin. Check allowed and refused owners from Lean, wrong-owner requests on the private socket, and owner/operation pairs for internal batches. |
| EP23 returned exceptions instead of its typed reply | Return one pipeline observation, keeping primary and additional errors, trace, uncertainty, and confirmed receipts. Reject a raw domain exception or a missing reply wrapper. Do not convert unexpected code faults into successful endpoint replies. |
| C203 wiring omitted a declared edge | Require C201 → C203 `start_loaders` and `stop_loaders`, and C203 → C211 `load_anechoic` to be both inventoried and admitted. Deleting the C203 → C211 edge must fail the verifier. This is not Runtime wiring. |
| C211 used a separate batch method | Select the independently granted batch path of bound C209 `write_sql`, not an alternate endpoint. The C211 source check rejects a bypass. |
| Model and source-format decisions could be conflated | Generate C213 accepted and refused Decision cases, stage each well-formed carrier through C211/C209/C202, and check readback and absence of a format issue. Reject Model filtering in C211. |
| Claims could exceed their evidence | Retain source binding, Lean composition, translation, generated tests, and native observations as separate evidence. Native SQL parsing checks one statement per entry; the Lean `String` abstraction does not. Keep native effects, original-caller issuance by product Runtime, full authored-edge inventory completeness, and unsupported translation obligations open until proved or directly checked. |

#### Engine and policy follow-up

- **Model engine:** reuse the compiled Component identity and existing permission rules for caller grants. Do not put transport-grant fields into the Atom carrier Model. Check that Model-valid and Model-refused typed Decisions remain equally stageable when their carriers parse.
- **Structure engine:** compare the selected required-call inventory with authoritative declared calls, not just a hand-written subset. Add omitted-edge and undeclared-edge controls, distinguish the original caller from an intermediary, and do not add implementation-only helpers as endpoint declarations. The C201/C203/C211 guard is a focused check, not general inventory completeness.
- **Formal Spec and conformance engines:** record evidence kind, exact source/Spec pin, obligation and unsupported status separately. Reject stale bindings, omitted checked edges and claims of behavioral proof based only on AST identity or a partial translation. Require each mutation to fail its named obligation rather than its setup.
- **Policies and traits:** reuse authority containment (`AN-S-5844`), failure delivery (`AN-S-5846`), no retry/fallback (`AN-S-5850`), and the existing typed-error and reply-correlation traits. Apply and test those obligations at the DB/Loader boundary. Generalize original-caller propagation into a cross-adapter policy only after checking it at a second delegated boundary; do not create a duplicate policy just for C211.

The [generated core verifier](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/CORE_TESTS.md) exercises Model declarations and instances, Model → Structure, Structure → Formal Spec, Formal Spec → static realization, and the Python, JavaScript, and Rust code-to-Lean paths. It records the supplied or rebuilt Model basis, keeps unsupported behavior separate from checked claims, and does not mark an omitted translator as passed. Retain it alongside—not instead of—the joined and native acceptance gates.

Re-review of the boundary candidate: the full Stage 1 verifier passed and rejected all 13 intentional controls. The isolated C202/C209 canary matched 9 Lean-generated caller grants and 15 settlement cases. The native C211 canary staged all 3 generated C213 Model vectors. The repaired boundary has no known failing in-scope check. Runtime grant issuance and publication, general Structure inventory completeness, and unproved translator coverage remain open. Do not mark the joined Beta Runtime-to-MCP trace complete on the strength of boundary canaries.

## Definition of Done

- [ ] **Native database boundary.** Record the candidate commit, exact
  shipped Rust-linked DuckDB build, and focused C202/C209 results for
  create/open, RO and RW modes, connection reuse and commit visibility,
  native transaction settlement, and correlated replies. Include catalog
  checks on fresh and compatible reopened databases.
- [ ] **SQL-to-Model parity.** Publish comparison results and diagnostics
  for canonical and extended Templates. Cover validation, custom predicates,
  Template admission, typed references, derived Properties, direct
  counterparts, and transitive Relations. Include incremental projection,
  coalesced staging, and same-layout and changed-layout Model updates.
- [ ] **Declared behavior and source conformance.** Pin the agreeing Model,
  Structure, Formal Specs, and candidate source. Map delivered Components
  and Endpoints to exact source and Code Units. Link each in-scope claim to
  its check and result, including generated property-based and model-based
  tests, source-to-Spec checks, and the independent extra-behavior review of
  the paths used by the acceptance trace. Record test seeds, explored
  bounds, and unsupported source behavior.
- [ ] **C211 Loader.** Record the selected implementation and reuse decision.
  Link the shared fixture results and committed readbacks showing that the
  Loader writes only its declared staging and operational records.
- [ ] **Joined Runtime-to-MCP trace.** Attach one successful disposable
  Project trace with startup and readiness receipts, builder publications,
  the deterministic two-edit follow-up, and both MCP lifecycle routes.
  Include the two-tool catalog, saved replies, and matching file and
  database readbacks.

Keep the affected gate open when evidence is missing or an in-scope claim
is violated or unverified. Track extended failure scenarios in AN-T-4515;
keep Stage 1's focused Contract checks and declared refusals in scope.

Continue with [AN-T-4517 · Stage 2](AN-T-4517@1-draft-EPIC--deliver-the-v0-6-stage-2-realization-graph.md) and
[AN-T-4518 · Stage 3](AN-T-4518@1-draft-EPIC--deliver-the-v0-6-stage-3-studio-tools-and-console.md) in their own Epics.
