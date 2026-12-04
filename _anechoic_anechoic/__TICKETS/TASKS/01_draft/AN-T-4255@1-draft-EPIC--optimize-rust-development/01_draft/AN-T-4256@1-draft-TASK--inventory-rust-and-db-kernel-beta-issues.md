---
atom_family: TKT
atom_id: AN-T-4256
container:
  atom: AN-T-4255
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T16:25:06.058867+00:00'
---

## Summary

Inventory Rust and DB Kernel Beta issues

## Scope

Inventory issues actually observed from 2026-11-27 01:54:09 through
2026-12-04 01:54:09 in Asia/Tbilisi. Cover C115 and related Rust compiler,
static, test, build, CI, linkage, cache, packaging, parity, and runtime
issues. Include Current-only issues where they blocked a real paired proof.

## Acceptance

- Give each issue a date, symptom, cause or stated uncertainty, scope,
  disposition, and a source link. Preserve exact pins where the source
  gives them.
- Group repeated symptoms and retain attempts that changed the diagnosis.
- Separate product defects, tooling and harness failures, and host limits.
- State evidence coverage and gaps. Deliver the inventory to AN1 for review.
  Defer best-practice research and the C115 pilot to later Epic work.

## Evidence basis

Dates are in Asia/Tbilisi. A date is the observed failure or the dated
review that recorded it. Commit IDs identify the source of a receipt.
A fix on a fixture, an instrumented binary, or an isolated candidate
applies to that scope. The review window closes at 01:54:09 on December 4.

The worktree starts at accepted `34ff806b0b7b3192f61b24f72f7474e5d22b3c19`.
The read-only preferred candidate is
`195ae69430dc7b794d6bc817eb70578c0a469553`, tree
`a453345fa0df985a34241d673b51e66ad1ffbf15`. Its C115 manifest pins
Rust 1.100.1 and `libduckdb-sys` 1.20000.2 with `capi-v1`. The standalone
workflow uses DuckDB 2.0.0 and a matching DuckPGQ extension.

The ordinary private Linux arm64 build on that candidate produced image
`sha256:e8d3d996e3877000a643d36a3615d2cf293bb5c5ce4655d2019e9e98f0386574`.
The Selected Example passed through C117, including explicit query errors.
The paired Current and full-size claims were still open.
[Exact build and Selected receipt](@thread:thr_5c2ngegjef#msg=56326)

## Confirmed product and candidate defects

### DB Kernel Beta and its integration

- **P01 · Dec 2 · SQL admission API.** The original Rust probe found that
  the cached DuckDB Rust wrapper's prepare API can execute intermediate
  statements. The C115 prototype used native extraction to classify requests
  before execution. The write and multiple-statement refusal controls
  passed against the `74924161af` base.
  [Admission probe and boundary receipt](@thread:thr_5ipjw93wii#msg=527)
- **P02 · Dec 2 · Missing rebuild and affected Result refresh.** Standalone
  `7ff1da11d7` matched 12 of 14 frozen HTTP responses. With no rebuild
  publication route, the rebuild and subsequent row read failed. The
  typed successor `e59937c8a5` matched 14 of 14 in its standalone replay.
  Selected `d7de968fc0` still returned an explicit public rebuild refusal.
  `a7ac274aa7` added scoped rebuild grants and atomic Result refresh.
  Full routed `all` remained open.
  [Baseline](@thread:thr_5ipjw93wii#msg=4615) · [Standalone successor](@thread:thr_26fsnsvfu2#msg=804) · [Public route](@thread:thr_5c2ngegjef#msg=1414) · [Typed rebuild](@thread:thr_unwrpm8kut#msg=1125)
- **P03 · Dec 2 · Full startup and typed projection.** The Runtime-domain
  full capture initially refused the archived-Manifest case. The server
  repair admitted 5,777 foreground and 56,322 full Atoms on `a7ac274aa7`.
  Its fixed Header projection still failed a typed identity case. The
  successor `682ebf7cce` matched Current Header types and ordered value
  digests at both sizes. Its audit and observation controls used local
  inputs. Real C66 Graph, public routing, and the production audit
  producer were separate gaps.
  [Full capture](@thread:thr_unwrpm8kut#msg=842) · [Typed identity event 1490](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/diagnostics.md) · [Mode-2 seal](@thread:thr_unwrpm8kut#msg=2044) · [Audit producer gap](@thread:thr_h64je3ayzu#msg=601)
- **P04 · Dec 2 · Query-log remap, declared Content and authority coupling.**
  Current conservatively remapped a Result when the native Atom view join
  prevented dependency discovery. The reduced C115 path differed. Audit
  credentials also controlled observation, Relation and Result behavior,
  and the audit projection had only Summary. The isolated successor
  separated grant checks and passed targeted remap, Relation and declared
  Content controls. Its evidence did not cover the complete live audit
  producer.
  [Cause](@thread:thr_unwrpm8kut#msg=2262) · [Current control](@thread:thr_unwrpm8kut#msg=2606) · [Successor](@thread:thr_unwrpm8kut#msg=2924)
- **P05 · Dec 2 · Archive exceeded the internal result read cap.**
  `97843d1808` accepted basis and seal, then `Native::refresh_staged`
  exceeded the 8 MiB limit in one read. Foreground and 94 pending paths
  survived the failed commit. `25db0a6519` paged inside the same
  transaction. Its optimized binary, SHA-256
  `336649426495fb78dfec4a839c6df48065b41d2e76de1e69de6a36fec9e1ed61`,
  committed all 94 scopes and admitted 3,498 Archived Atoms. Focused
  `all` and subsequent routed Archive passed. Full-size `all` hit P08.
  [Reproduction and fix](@thread:thr_g5kf2jqvdc#msg=965) · [Routed Archive](@thread:thr_5c2ngegjef#msg=5847)
- **P06 · Dec 2 · Retained column metadata.** Current marked an empty
  `VARCHAR[]` column `has_values: false`; C115 marked it `true`.
  C115 did not apply Current's type-specific empty-value rules. The
  batched fix `36f59023e1` kept zero-row headers and checked later
  Pages. The strict integrated Example subsequently matched all 12
  responses.
  [Raw comparison and native test pin](@thread:thr_hptui53etj#msg=681) · [Integrated replay](@thread:thr_5c2ngegjef#msg=4287)
- **P07 · Dec 2 · Untyped empty MAP delivery.** C115 returned HTTP 400
  where Current returned an empty map. The serializer checked NULL key
  type before the zero-entry case. `6cde282a30cc53fd543a2dace5e1a60561472389`
  corrected that case. Its focused test and public Run/Page matched.
  An earlier combined list/map test failed before the metadata assertion.
  Isolating the inputs showed the untyped list already matched.
  [First narrowed control](@thread:thr_hptui53etj#msg=702) · [Cause and exact patch](@thread:thr_kjfn5wzmtr#msg=845)
- **P08 · Dec 2 · Full-size `all` has two independent transport limits.**
  On `6cde282a`, the routed producer exceeded 512 MiB total, and a
  94,560,696-byte Graph line exceeded the separate 32 MiB frame bound.
  The unframed meter saw 540,738,290 bytes across 8,252 parts.
  The framed meter then saw 572,262,614 bytes and 8,733 parts. The isolated framing source `448bd165b4` used a disposable
  allowance, with ordinary admission disabled. Focused native framing
  and rollback passed. Full-size commit cost, peak storage and memory,
  rollback, and paired parity remained open at the cutoff.
  [Two limits](@thread:thr_5c2ngegjef#msg=6921) · [Framed meter](@thread:thr_unwrpm8kut#msg=4102) · [Allowance seal](@thread:thr_5c2ngegjef#msg=8147) · [Focused rollback](@thread:thr_unwrpm8kut#msg=4084)
- **P09 · Dec 2–3 · Routed overlap and observation continuity.** A private
  paused-writer test passed even when the public scheduler kept Runs from
  reaching the dispatcher. `0d305af6d9` qualified two public readers on
  an isolated Selected and Current pair and retained 140 query-log
  attempts. An earlier fence also admitted reads during ordinary typed
  writes; the final patch narrowed it to witnessed watcher uploads.
  Current's missing durable history was a separate confirmed comparison
  defect. The C45/C59 crossing and rebound source `43758ea19a` and
  bounded paired successor `bb9b990e6a` passed on their own pins. This
  did not close the final full-size proof.
  [Public overlap and retained IDs](@thread:thr_v7imt7edmm#msg=1195) · [Current history diagnosis](@thread:thr_zui7rns37m#msg=3608) · [Bounded paired successor](@thread:thr_5c2ngegjef#msg=13786)
- **P10 · Dec 2 · Adapter declarations and source disagreed.** The
  `f9ea7d6a` audit found a missing C45 RO grant declaration, incomplete
  native route inventory, and a C112/RW helper import outside the Draft's
  import rule. Six revised Drafts at `887c6d2bd9` passed offline checks.
  Formal compilation and source convergence remained open in that receipt.
  [Audit](@thread:thr_pds4hwjtjm) · [Draft seal](@thread:thr_bnmqncwica#msg=569)
- **P11 · Dec 3 · Retained Run resource cost and schema parity.** The owner
  found full-result retention needed a bounded materialization path. An
  intermediate changed untyped NULL to INTEGER and refused an empty
  VARIANT array. `b3f8ed6e` passed 57 native Full/Preview checks on 19
  baseline-accepted queries after type handling was corrected. The
  less-compressible matched Darwin run sampled about 546 MiB baseline
  and 584 MiB candidate. It provides no evidence of a reduction. A
  private Linux large-query control passed at its own scale.
  [NULL mismatch](@thread:thr_5c2ngegjef#msg=44915) · [VARIANT mismatch](@thread:thr_5c2ngegjef#msg=45624) · [Native matrix](@thread:thr_5c2ngegjef#msg=49854) · [RSS](@thread:thr_5c2ngegjef#msg=49698) · [Linux](@thread:thr_5c2ngegjef#msg=52002)
- **P12 · Dec 3 · Retained Refresh candidate altered catalog visibility.**
  A retained query saw a stage table and sequence in the first
  implementation. A single-CTAS alternative still exposed a stage table.
  Refresh stayed on the prior path at `b3f8ed6e`; both rejected attempts
  were retained. Reading uncommitted projection and preceding dependent
  Results is part of the Refresh boundary.
  [Candidate boundary](@thread:thr_5c2ngegjef#msg=43443) · [First mismatch](@thread:thr_5c2ngegjef#msg=47819) · [Second mismatch](@thread:thr_5c2ngegjef#msg=48246)
- **P13 · Dec 4 · Selected public dispatch returned `tool_registry_stale`.**
  The Project page passed but the first Summary failed before dispatch.
  A private observation bound the cause: raw recheck omitted host
  Workbench and journal storage defaults. Manifest and catalog digests
  still matched. The fix `6200c8b5` normalized selection while keeping
  drift refusal. The fixture-corrected `195ae694` passed ordinary
  private-image Selected C117.
  [Failed route](@thread:thr_5c2ngegjef#msg=54634) · [Verified cause](@thread:thr_5c2ngegjef#msg=55205) · [Selected result](@thread:thr_5c2ngegjef#msg=56326)
- **P14 · Dec 3–4 · Automatic repetition after failed publication.**
  Selected startup could attempt the same failed successor twice;
  `ab3be349` fenced it. The later Current control stopped before public
  dispatch on an unattributed relay failure. Source review found repeat
  delivery of the same watcher ID after transport failure and a timer
  that could repeat pending typed work. Focused repair controls stopped
  direct repeats, but coverage loss and recovery were unproved. The
  experiment remained uncommitted and unpackaged.
  [Startup fix](@thread:thr_5c2ngegjef#msg=35949) · [Relay evidence and open recovery boundary](@thread:thr_5c2ngegjef#msg=58350)

### Rust producers and related release controls

- **P15 · Nov 28 · Rust YAML and carrier parity.** Malformed keys and tags
  reached staging, a valid YAML scalar produced the wrong Atom Version,
  and raw CRLF framing differed from C75's byte contract. Later CLI
  controls found lost Atom IDs after Unicode line separators, timestamp
  and date mismatches, invalid Header characters, repeated anchors, and
  document-marker differences. The Nov 28 successor reviews passed the
  focused cases. Old stages needed reseeding after parser semantics changed.
  [Initial controls](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:6) · [Version](@thread:thr_ubfg8ww4bq#msg=11178) · [Later parser cases](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:40) · [Successor](@thread:thr_ubfg8ww4bq#msg=18376)
- **P16 · Nov 28 · Rust Manifest and control-root selection.** Contradictory
  control roots, a README classified as a Manifest, reserved names,
  and case-only spelling got through early implementations. Valid
  wrapped declarations, CR-only Markdown and settings variants were
  refused. At `0f3a7a4514` the native macOS fixture differed from the
  repository validator. The follow-up matched 19 of 20, with one
  retained scan-depth limit. Compiled Model parity was outside that pass.
  [Manifest cases](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:46) · [Follow-up](@thread:thr_ubfg8ww4bq#msg=17114)
- **P17 · Nov 28 · Filewatcher convergence on Darwin and Linux.** Native
  tests found stale children after directory moves, stale Project-root
  handles after replacement, symlink scan/event asymmetry, and Linux
  inotify coverage loss after a same-inode control-directory round trip
  or ancestor replacement. Queue overflow could duplicate registrations.
  Later native controls validated the corresponding recovery fixes.
  Coverage inside the watched tree is distinct from out-of-tree writes.
  [First causes](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:6) · [Same inode](@thread:thr_ubfg8ww4bq#msg=12163) · [Ancestor](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:26) · [Native follow-up](@thread:thr_ubfg8ww4bq#msg=14787)
- **P18 · Nov 28 · Alias, disappearance and resume races.** Linux temporary
  alias writes and skipped-Archive hard links left foreground digests
  stale. One attempted fix still failed when the write and rename arrived
  in separate batches. `388281343c` corrected those cases but could
  delete all eight checkpoint rows after invalid control-root
  replacement, or retain stale rows after actual absence.
  `92b63df4f7` passed the corresponding native controls. Later
  `e5265a4fd6` addressed case-only Darwin renames, excluded-folder
  aliases, and a watch write journal that retained 20,480 paths against
  its 1,024 threshold. Sustained RSS was unmeasured.
  [Split-batch evidence](@thread:thr_ubfg8ww4bq#msg=14384) · [Resume race](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:34) · [Later watcher defects](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:75) · [Final pin](@thread:thr_ubfg8ww4bq#msg=18376)
- **P19 · Nov 28 · Rust staging budget and capture atomicity.** Estimated
  file-version length rejected a near-limit valid carrier and a small
  batch could roll back before recording its long-path diagnostic.
  `f69fa09ad7` corrected accounting and separated metadata-only
  diagnostics. Its Linux controls also exposed a non-UTF-8 ancestor
  aborting unrelated capture and a move committing a stale path.
  Eligibility and parent-identity rechecks corrected those cases.
  [Budget reproduction](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:54) · [Linux capture defects](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/review-excerpts.md:64) · [Retest](@thread:thr_ubfg8ww4bq#msg=17854)
- **P20 · Dec 1 · C61 source digest and staging authority.** Post-parse
  hashing could observe different bytes from the parser. Reused and
  Rust records originally had no same-byte witness. The C61 typed
  capture at `c0b127e987` emitted Rust-side digests and passed its
  exact-byte control. Separately, Rust Graph staging needed private
  Runtime scratch (`83c6896b6a`).
  [Producer thread and logs](@thread:thr_tuc2ecnne9) · [Lead verification](@thread:thr_ubfg8ww4bq#msg=128182)
- **P21 · Dec 1 · Large typed capture in Current C59.** The full ordered
  upload read exhausted DuckDB's configured 256 MB. An initial bounded
  correction reached the startup timeout. The exact-reader successor
  paged the input and passed the gated release recorded at `74924161af`.
  This is related Rust capture infrastructure. It is independent of the
  later C115 `all` transport limits.
  [Read and paging diagnosis](@thread:thr_8g9sqem7wy#msg=2456) · [First bounded attempt](@thread:thr_ubfg8ww4bq#msg=129794)
- **P22 · Dec 1–2 · Current Rust watcher regressions.** Unnecessary full
  scans blocked Workspace and promotion cases. The addressed-event
  successor `9fb404` passed all eight initially failing browser cases.
  A separate C63 cold startup failed after packaged canary success.
  Parallel polling was a load contributor; the failure cause stayed
  unknown because the final raw health response was absent. The
  startup fence cut 15-second poll CPU from 5.593 to 0.529 seconds.
  One surrogate still timed out on SQL. Later delivery verified
  exact `2d4be6434c`, 56,328 Atoms and a packaged watcher marker.
  [Browser replay](@thread:thr_zkwn7cnxae#msg=7279) · [Cold diagnosis](@thread:thr_zkwn7cnxae#msg=8218) · [Host fence](@thread:thr_zkwn7cnxae#msg=9207) · [Release receipt](@thread:thr_5je2jn33zw#msg=717122)
- **P23 · Nov 28 · Rust Markdown dependency advisories.** The first
  RustSec scan reported two advisories for `pulldown-cmark`.
  `b9417657f7` updated it to 0.13.6. The rerun reported zero known
  vulnerabilities and seven unmaintained transitive dependencies.
  This is the audit state of that lockfile at that time.
  [Dated audit receipt](@thread:thr_ubfg8ww4bq#msg=7240)
- **P24 · Nov 28 · Parser speed did not carry through to capture.**
  The first Rust YAML bridge lowered YAML-check CPU, but the pinned
  paired full capture took longer and used more memory. The team kept
  the Python parser on that path. A later Rust staging comparison
  measured a different endpoint. The Dec 1 Workbench-to-Workbench
  Rust and Python full cold samples were 115.50 s and 112.67 s.
  [Initial trial](@thread:thr_ubfg8ww4bq#msg=1688) · [Matched endpoint](@thread:thr_ubfg8ww4bq#msg=104769)

- **P25 · Dec 2 · Current shared Rust watcher failed retained reuse.**
  The first AN-T-4201 packaged attempt initially reused the database.
  Coverage-loss recovery then treated full Graph capture as a Structure
  change and unnecessarily replaced the projection. Exact `8841c9d8e1`
  preserved reuse on unchanged Structure while still rebuilding when
  Structure changed. Its host and C63 receipts passed. This is related
  Rust watcher infrastructure, without a C115 path in that release.
  [Owner diagnosis and host checks](@thread:thr_v47df8cu78#msg=7202)

- **P26 · Dec 4 · Query-log retention and Run completion mismatch.**
  `fed69214` appends without expiry and prunes during the associated
  rebuild. Named log reads filter to 48 hours, but the storage view
  lacks that filter. Run submits to a bounded synchronous channel, so a
  full queue can delay completion. The same source behavior is present
  at `195ae694`.

  This is an open static finding against AN-S-1356@1 and AN-S-2242@8.
  P04 concerns Result remapping. P09 proves log delivery in a bounded
  control, with no finding on the 48-hour lifetime, admitted visibility,
  or non-delaying completion. Runtime impact remains unverified.
  [AN-T-4243](/Users/am/Documents/My_Repos/anechoic-graph-sdd-framework/_anechoic_anechoic/__TICKETS/TASKS/in_queue/AN-T-4215-EPIC--engine-studio-formal-spec-refinement/in_queue/AN-T-4243-CODE_SPEC_MISMATCH--c115-query-log-retention-and-run-completion-differ-from-the-workbench-specs.md)

- **P27 · Dec 4 · Unmarked scoped compatibility profile.**
  On `fed69214` and `195ae694`, the ordinary executable retains a
  scoped compatibility profile without the publication binding
  specified by Draft AN-S-5260@1. The C45 Selected launcher supplies
  the binding and waits for startup. The recorded issue is the
  executable's profile boundary.

  The disposition is open. The review did not establish an admitted
  non-fixture consumer or exposure through Selected C45. P10 covers
  separate adapter and route declaration gaps.
  [AN-T-4244](/Users/am/Documents/My_Repos/anechoic-graph-sdd-framework/_anechoic_anechoic/__TICKETS/TASKS/in_queue/AN-T-4215-EPIC--engine-studio-formal-spec-refinement/in_queue/AN-T-4244-CODE_SPEC_MISMATCH--resolve-the-unmarked-scoped-c115-compatibility-launch.md)

## Compiler, tooling and harness failures

- **T01 · Dec 2 · Early C115 Clippy and compiler stops.** The provisional
  crate had Clippy question-mark and collapsible-if denials. The typed
  rebuild pass hit type complexity, a missing UUID import and a UUID
  deserialization mismatch. Follow-up edits exposed unused imports,
  incorrect map iteration and missing audit-job fields. The first
  standalone seal `cefdd32cab` and the later `a7ac274aa7` and
  `682ebf7cce` seals passed strict Clippy and their focused suites.
  [Exact command diagnostics](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/diagnostics.md) · [First seal](@thread:thr_5ipjw93wii#msg=3301) · [Mode-2 seal](@thread:thr_unwrpm8kut#msg=2044)
- **T02 · Dec 2 · Crate and isolation fixtures broke during iteration.**
  A Cargo invocation at the non-workspace checkout root found no
  `Cargo.toml`. The C115 isolation test matched obsolete Draft text,
  then rejected new fixture imports outside its allowlist. The early
  and typed seals passed after the fixtures were updated. The provisional
  C113/C114 IDs also collided with existing Drafts. The server moved
  to C115 and preserved those Drafts.
  [Cargo and fixture diagnostics](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/diagnostics.md) · [C115 identity and seal](@thread:thr_5ipjw93wii#msg=3301)
- **T03 · Dec 2 · Intermittent socket and startup failures.** One native
  test hit BrokenPipe and three separate-process tests exited before
  readiness on the early frozen control. The retained output does not
  establish a common cause. Later suites passed. A separate MAP
  regression attempt missed the extension directory and passed when
  supplied the pinned path. Keep that setup failure distinct.
  [Native diagnostics](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/diagnostics.md) · [Owner disposition](@thread:thr_5ipjw93wii#msg=4014) · [MAP extension rerun](@thread:thr_kjfn5wzmtr#msg=559)
- **T04 · Dec 2 · Rollback and audit control assumptions.** An early
  cold rollback assertion counted the DuckPGQ internal schema as an
  application schema. The expanded `all` fault test also failed
  during fixture iteration before the final expected rollback outcome.
  The later focused socket and framing suites passed. These traces
  establish failed assertions and their supersession, with no claim
  that every intermediate had a product rollback defect.
  [Cold and expanded diagnostics](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/diagnostics.md) · [Typed rebuild seal](@thread:thr_unwrpm8kut#msg=1125) · [Framing retest](@thread:thr_unwrpm8kut#msg=4084)
- **T05 · Dec 2 · Frozen fixture provenance blocked paired claims.**
  Example's `T.backlog` domain did not match the real Runtime. C115
  correctly refused the checksummed original streams. Runtime-domain
  recapture resolved that input error. Another saved packet lacked the
  captured filesystem and original generated Model/Structure. One
  paired packet used native producers without verified source pins;
  a distinct synthetic packet used source-pinned Python providers.
  A later prepared full-size copy independently checked 62,940 paths.
  That did not backfill earlier missing provenance.
  [Status-domain refusal](@thread:thr_unwrpm8kut#msg=1125) · [Filesystem gap](@thread:thr_a9brd7m68w#msg=244) · [Pinned Python packet](@thread:thr_i5gwfmz259#msg=778) · [Later fixture](@thread:thr_5c2ngegjef#msg=40978)
- **T06 · Dec 2 · Private and routed measurements were conflated.**
  Early C115 controls used synthetic and frozen private sockets. They
  did not measure the public dispatch chain, readiness or complete
  publication overlap. The five fresh-copy runs matched 25 responses
  but used different process setup from Current. The bounded routed
  successor later tested public overlap and separate ordinary timing.
  Consolidated full-path profiling remained open.
  [Private timing limit](@thread:thr_5ipjw93wii#msg=4821) · [Routed receipt join](@thread:thr_qevynazsqp#msg=2853)
- **T07 · Dec 2–3 · Observer attached to the wrong process.** The first
  Example driver made its socket directory too permissive. Mode 0700
  allowed the next comparison. The stream meter later armed in the
  broker but the Project backend reset `PYTHONPATH`; the capture
  missed its observer. The coordinated successor measured the real
  producer streams. The Archive observer likewise needed C45 ancestry
  through C117 and its broker. A later Current run missed a passive
  observer again, so its result could not prove that witness.
  [Socket failure](@thread:thr_qevynazsqp#msg=699) · [Meter miss](@thread:thr_5c2ngegjef#msg=6016) · [Corrected meter](@thread:thr_5c2ngegjef#msg=6921) · [Archive observer](@thread:thr_qevynazsqp#msg=2997) · [Later miss](@thread:thr_5c2ngegjef#msg=13436)
- **T08 · Dec 2–4 · Qualification gates exposed source and fixture defects.**
  Matched Static passed on `34ff806b` and failed on `f4588134`.
  The owner separated source-size, Ruff and actual suite findings
  from inherited Code Access rows. A later Static attempt failed on
  three comments. The `6200c8b5` probe failed on two test-only
  source-language violations; replacing its shims with the owner
  fixture gave `195ae694` 72 passes and no skips. Its prospective
  authority check was still red with 56 inherited denials and no new
  denial occurrences. This is cross-component qualification evidence.
  [Matched baseline](@thread:thr_5c2ngegjef#msg=26271) · [Comment findings](@thread:thr_5c2ngegjef#msg=33147) · [Fixture violations](@thread:thr_5c2ngegjef#msg=55656) · [Exact gate result](@thread:thr_5c2ngegjef#msg=55980)
- **T09 · Dec 1 · C61 environment and linker feedback.** The isolated
  graph suite lacked frontend TypeScript. Initial host tests skipped
  six Rust cases without a configured binary. With the supplied C61
  executable and matching DuckDB library all six passed. The rebuilt
  `c0b127e987` executable passed the digest and parity suite. The
  build warned that it could not strip debug information, but the
  executable ran. The receipts do not establish a release-link failure.
  [C61 thread and exact build log](@thread:thr_tuc2ecnne9)
- **T10 · Dec 1–2 · Shared Cargo cache race and hidden build diagnostics.**
  AN-T-4152's C63 build passed 123 browser cases but parallel Rust
  stages unpacked `thiserror` into the same cache; a marker creation
  failed with EEXIST. C81's surfaced failure omitted captured output,
  so daemon history identified the cause. C81 later serialized shared
  registry access in `504bc36d7e`. This differs from later
  resource-stopped C115 builds.
  [Delivery observation](@thread:thr_5je2jn33zw#msg=700463) · [Daemon diagnosis](@thread:thr_ubfg8ww4bq#msg=114984)
- **T11 · Dec 1 · Rust loader canary gave a false signal.** The initial
  host build used Rust but the runtime did not report its loader
  marker. Release stopped before delivery. A later Dev E2E confirmed
  the marker; a mocked browser fixture still omitted a `view_focus`
  response and hit the live backend. After fixture repair, the
  packaged canary observed Rust capture and database reuse.
  [Marker failure](@thread:thr_5je2jn33zw#msg=684637) · [Mock fixture miss](@thread:thr_5je2jn33zw#msg=684939) · [Packaged result](@thread:thr_5je2jn33zw#msg=685434)
- **T12 · Dec 2 · C115 packaging inventory and local fixture failed.**
  Both C81 and Studio pruned Beta sources before hashing and copying.
  `2f79660a14` included the same 33 C115 inputs in both pathways and
  used the existing DuckDB library. A mis-scoped test reached Docker
  cleanup with no available daemon. Guarded source-only verification
  passed 165 tests plus three identity controls. A later private Linux
  image and Selected route on `195ae694` passed the bounded Example.
  [Packaging pin](@thread:thr_v5vwd9cvv4#msg=519) · [Selected image](@thread:thr_5c2ngegjef#msg=56326)
- **T13 · Dec 2–4 · Git alternates and isolated Project binding.**
  Deep alternate chains warned and complicated source custody. An
  independent checkout or export could use the available pinned
  objects. Host MCP refused isolated C115 review Projects and this
  Draft worktree; the local route returned a generic failure.
  AN1 authorized the two manual Draft carriers. Separate inherited
  Finder metadata stopped a guarded cleanup after a passing baseline
  and was verified before the candidate phase resumed.
  [Frozen object custody](@thread:thr_a9brd7m68w#msg=244) · [Project binding failure](@thread:thr_h64je3ayzu#msg=601) · [Cleanup](@thread:thr_5c2ngegjef#msg=52968)
- **T14 · Dec 3–4 · Buildx ownership, cache identity and release recovery.**
  Installed Docker CLIs lacked usable Buildx. Delivery used a private
  verified plugin and exact builder. Cold and one-job attempts stopped
  while compiling C61. Matching C61 bytes alone did not prove reuse
  because source modes and context identity differed. A warm build of
  `b3f8ed6e` observed an actual C61 cache hit and C115 compiled in
  21.5 s. Recovery could select a fresh builder and prune without the
  original identity. The private-builder candidate persisted that
  identity and skipped pruning in its private path. Mocked recovery and
  ordinary private image receipts do not establish C63 completion.
  [Plugin](@thread:thr_5c2ngegjef#msg=34609) · [One job](@thread:thr_5c2ngegjef#msg=50750) · [Warm build](@thread:thr_5c2ngegjef#msg=51363) · [Private recovery](@thread:thr_5c2ngegjef#msg=52711)
- **T15 · Dec 2–3 · Guard reports and cleanup overstated attribution.**
  Run 01 stopped when a required telemetry probe exceeded 0.4 s;
  the guard could not name it. Later Darwin runs stopped on measured
  swap while owned RSS stayed below its limit. Linux's generic
  disk-stop result likewise meant measured swap growth. Two stop
  paths raced on one run, then owner settlement was observed.
  Named DB/WAL measurements missed possible anonymous spool/spill
  files. An offline descriptor probe existed at cutoff.
  [Probe stop](@thread:thr_5c2ngegjef#msg=8726) · [Linux mislabeled result](@thread:thr_5c2ngegjef#msg=51611) · [Stop race](@thread:thr_5c2ngegjef#msg=41260) · [Telemetry preflight](@thread:thr_ubfg8ww4bq#msg=219828)
- **T16 · Dec 3–4 · Current paired startup observers changed diagnosis.**
  One health connection returned an empty reply before a request.
  An observed C59 run proved publication only for its own process
  and basis. The first `195ae694` Current run had stale-basis
  refusals without a matching later receipt. Another reached
  `Manifest Compiler failed`; the child exited -9 without stderr.
  Checked cgroup OOM counters did not rise, so the signal source
  stays unknown. Later controls found a JSON-string parser bug and
  two correlated discovery teardown shapes. Unbound relay failures
  still stopped before dispatch. No Current defect is inferred from
  the harness errors alone.
  [Empty reply](@thread:thr_5c2ngegjef#msg=38688) · [Other launch](@thread:thr_5c2ngegjef#msg=42610) · [Stale refusal](@thread:thr_5c2ngegjef#msg=54563) · [Compiler observation](@thread:thr_5c2ngegjef#msg=57144) · [Parser](@thread:thr_5c2ngegjef#msg=57745) · [Teardown](@thread:thr_5c2ngegjef#msg=57863) · [Last Current control](@thread:thr_5c2ngegjef#msg=58350)
- **T17 · Dec 3 · Darwin rollback instrumentation could not preserve
  the tested path.** Loader initialization failed before the pinned
  Python hook ran. The alternate native CTAS observation would add an
  allocation after execution and could change the outcome. The owner
  held it and developed an isolated injection before COMMIT. That
  proves a different fault point and cannot establish native CTAS
  failure or full routed cleanup.
  [Loader blocker](@thread:thr_5c2ngegjef#msg=33584) · [Alternative scope](@thread:thr_5c2ngegjef#msg=33812)

- **T18 · Dec 3 · C61 call audit stopped after the targeted checks.**
  On `f4588134`, named admission and three refusal controls ran, but
  the full C61 audit raised `KeyError: 'C00'` after emitting 77 C14
  import denials. The original terminal authority result stayed open.
  Later candidates produced comparable prospective reports and retained
  denials. The original receipt does not identify the bad mapping's
  source.
  [Matched C61 audit](@thread:thr_5c2ngegjef#msg=26271) · [Later report](@thread:thr_5c2ngegjef#msg=55980)

- **T19 · Dec 2 · Packaged Rust proof could not pause before install.**
  AN-T-4201 needed a same-image observer. C63 had no supported hold
  between canary and installation. Abort or Continue could change the
  artifacts. The lead moved that observation to a separate same-image
  control. The owner also verified there was no supported switch to
  serialize Dev E2E and image preparation during the low-disk retry.
  [Hold-point analysis](@thread:thr_v47df8cu78#msg=5169) · [Delivery disposition](@thread:thr_5je2jn33zw#msg=717496) · [Parallel-build constraint](@thread:thr_5je2jn33zw#msg=717882)

## Host and environment constraints

- **H01 · Nov 28; Dec 1–4 · Disk capacity.** The first optional Rust
  comparison stopped below 1 GiB. The release owner later verified
  macOS free space limited both Rust builds. AN-T-4201 parallel image
  and Dev E2E work fell to 1.1 GiB and required an owned abort.
  C115 native arms reclaimed only verified idle intermediates. Linux
  image preparation at one point had about 2.02 GiB above the floor
  against a previously measured 6.54 GiB build. Logical artifact
  size did not reliably predict reclaimed space. Delivery later
  reported 139 GiB free after scoped recovery.
  [Early trial](@thread:thr_ubfg8ww4bq#msg=4588) · [Host release](@thread:thr_ubfg8ww4bq#msg=124503) · [Abort](@thread:thr_5je2jn33zw#msg=717769) · [Linux margin](@thread:thr_5c2ngegjef#msg=46389) · [Delivery cleanup](@thread:thr_5je2jn33zw)
- **H02 · Dec 2–4 · Serial memory and swap windows.** Two Darwin full
  fixture attempts crossed the 1 GiB growth limit during Archive, at
  1.14 and 1.01 GiB. The first Linux full-size startup crossed it
  before dispatch. A private Linux solve stopped with no terminal
  build evidence. The later warm build finished, and a separately
  initiated candidate large-query run passed against the retained
  baseline. The full-size fixture was ready for guarded admission,
  with no result at cutoff. Host swap does not identify the process
  that caused the increase.
  [Darwin run 02](@thread:thr_5c2ngegjef#msg=9207) · [Run 03](@thread:thr_5c2ngegjef#msg=10694) · [Linux startup](@thread:thr_5c2ngegjef#msg=41260) · [Unsettled solve](@thread:thr_5c2ngegjef#msg=48908) · [Later private control](@thread:thr_5c2ngegjef#msg=52002)
- **H03 · Dec 1–3 · Sandbox and platform limits.** Chromium could not
  launch in the sandbox for the Rust-watcher browser control; the
  same selected cases ran on the authorized host. Native watcher
  registration also needed host context. A Darwin qualification
  stub hit EPERM for group absence and the sandbox denied an independent
  process census. Recorded PIDs being gone did not prove the group
  settled. The attempted proof did not identify a Rust product defect.
  [Browser rerun](@thread:thr_zkwn7cnxae#msg=6798) · [Event source thread](@thread:thr_9es4g68iaq) · [Darwin settlement limit](@thread:thr_5c2ngegjef#msg=21288)
- **H04 · Dec 2–4 · Build inputs exist on specific hosts and pins.**
  The early C115 owner supplied a private Rust 1.100.1 toolchain and
  the matching native DuckDB and DuckPGQ inputs. A pinned crate
  manifest alone cannot establish that a compiler is installed.
  This worktree's PATH did not resolve Cargo, Rustc or Rustfmt; the
  earlier shared toolchain path exposed no compiler binaries here.
  No new build was needed for this inventory.
  [Early archive handoff](@thread:thr_5ipjw93wii#msg=4939) · [Packaged native pin](@thread:thr_5c2ngegjef#msg=56326)

## Canonical ticket cross-check

All five canonical carriers were updated before the retained cutoff.
The C115 source references in the findings resolve to
`fed69214f582ea23e7a3142bdc30eca8c7d66bc6`, tree
`47453ef11371ae815cda13b02a8cfaea8bb4b875`.

- **AN-T-4240 is a budget declaration Task.** P11, T15 and H02 record
  measured usage, attribution gaps and host stops. The aggregate
  Runtime budget decision remains open. It adds no incident row or
  qualification prerequisite.
  [AN-T-4240](/Users/am/Documents/My_Repos/anechoic-graph-sdd-framework/_anechoic_anechoic/__TICKETS/TASKS/in_queue/AN-T-4215-EPIC--engine-studio-formal-spec-refinement/in_queue/AN-T-4240-TASK--declare-aggregate-runtime-resource-budgets-for-db-kernel-beta.md)
- **AN-T-4241 qualifies P09 and P14.** It records an allowed
  pre-commit restage inside one invocation. Initial staging must
  succeed and sealed watcher Result membership must change after
  the admission fence closes. Rollback precedes the one restage.
  A failed invocation still ends with one error. The recorded Lean
  controls passed. This policy decision adds no failure row.
  [AN-T-4241](/Users/am/Documents/My_Repos/anechoic-graph-sdd-framework/_anechoic_anechoic/__TICKETS/TASKS/in_queue/AN-T-4215-EPIC--engine-studio-formal-spec-refinement/in_queue/AN-T-4241-QUESTION--decide-whether-c115-may-restage-a-watcher-publication-before-commit.md)
- **AN-T-4242 confirms P08.** The ordinary source caps are 512 MiB
  and 8,192 parts. The measured framed capture exceeds both. The meter
  did not execute a commit. The disposable allowance provides
  separate focused evidence.
  [AN-T-4242](/Users/am/Documents/My_Repos/anechoic-graph-sdd-framework/_anechoic_anechoic/__TICKETS/TASKS/in_queue/AN-T-4215-EPIC--engine-studio-formal-spec-refinement/in_queue/AN-T-4242-CODE_SPEC_MISMATCH--c115-ordinary-all-rebuild-cannot-admit-the-frozen-full-size-capture.md)
- **AN-T-4243 and AN-T-4244 add P26 and P27.** These are source-confirmed
  mismatches. Their recorded runtime impact remains open.

## Recurrence prevention for all 50 issues

Each row defines the check or operating control that would catch the
original failure or stop work when its prerequisites fail. The owner
column names the proposed accountable role. It does not assign work.
Use the issue ID to find the original disposition, source pin, and links.

**Focused** means a relevant fix or check has a passing receipt within
the recorded scope. **Partial** means a receipt covers some of the
criterion. **Open** means the criterion has no passing receipt in the
inventory or pilot. These labels describe evidence on the cited pins.

Treat each criterion as pending on a new candidate until the responsible
owner accepts evidence for that candidate. Use the smallest check that
reaches the failure boundary. Keep the cheap checks separate from
native, routed, full-size, and delivery checks.

AN-T-4257 groups all 50 issue IDs by failure mode. AN-T-4258 verified
the exact-name, zero-skip source-isolation runner, pinned standalone
formatting, and C112 checks with stub transport. Its native C115 test
and timing phases are pending. The register preserves those limits.

### Product and candidate defects

| Issue | Preventive control | Proposed owner | Pass criterion | Evidence |
| --- | --- | --- | --- | --- |
| P01 | SQL admission refusal test | C115 admission owner | Admit a single allowed read. Refuse a write or multi-statement request before execution. Confirm that refused requests leave the fixture unchanged. | Focused. Native admission probe passed. |
| P02 | Rebuild and affected Result replay | C115 rebuild owner | On the same frozen fixture, matched Current and Selected runs complete public rebuild and return the expected refreshed rows and Result IDs. An injected failure preserves the prior state. Include full-size `all` under P08. | Partial. Standalone 14/14 and typed rebuild evidence. |
| P03 | Startup and projection parity replay | C115 startup and projection owner | Match Current at foreground and full sizes for admission counts, typed identities, Header types, and ordered digests. Verify the real Graph and audit producer through the public route. | Partial. Both sizes passed with local audit inputs. |
| P04 | Audit authority and remapping matrix | C115 audit and Result owner | Existing grants admit the intended audit calls. Denied callers leave state unchanged. Declared Content, Relation behavior, and remapping for unknown dependencies match Current with the live audit producer. | Partial. Targeted isolated controls passed. |
| P05 | Archive read-cap and rollback replay | C115 Archive owner | A fixture exceeds the old 8 MiB internal read bound. Bounded reads commit all intended scopes once. Force a failure and verify the original foreground and pending scopes survive. | Focused. Fixed Archive path and routed replay passed. |
| P06 | Empty and nonempty retained column test | C115 Result owner | Match Current on empty typed collections, zero-row headers, and retained Pages including a later nonempty page. Compare every `has_values` flag. | Focused. Corrected Example matched 12/12. |
| P07 | MAP and LIST wire parity test | C115 Result serializer owner | Match Current's typed and untyped empty MAP and list on Run and Page, including metadata and ordered rows. Refuse an unsupported non-string key explicitly. | Focused. Native and public comparisons passed. |
| P08 | Ordinary full-size rebuild and limit check | C115 rebuild owner with AN-T-4190 qualification owner | Measure bytes, parts, largest frame, staging, and commit headroom independently. The frozen workload commits through ordinary routed `all` with paired parity, and an over-limit or injected failure preserves prior Results. | Partial. Meter and focused rollback passed. Ordinary full size stayed open at cutoff. |
| P09 | Routed reader and observation continuity replay | C45 publication owner with C59 and C115 owners | Two granted public readers overlap the paused witnessed watcher write. Ordinary writes retain their intended fence. Verify retained IDs, durable history across restart, and the exact Selected and Current route. | Partial. Bounded public pair passed. Full size stayed open at cutoff. |
| P10 | Adapter contract and formal authority check | C45/C112 adapter owner with C115 spec owner | Match actual RO/RW calls, routes, owners, and imports to admitted declarations. Exercise both permitted and denied operations. Formal compilation accepts the same source. | Partial. Revised Drafts passed offline checks. |
| P11 | Matched retained Result type and resource test | C115 Result owner | Current comparison preserves Full and Preview schemas, ordered rows, metadata, and NULL and VARIANT behavior. On the same workload and endpoint, independently sampled memory meets an approved bound. | Partial. Native type matrix passed. RSS reduction was unproved. |
| P12 | Retained Refresh catalog visibility test | C115 Refresh owner | Supported catalog reads see the same objects as the prior path throughout Refresh. Dependent Results and snapshot behavior match, and a forced failure preserves prior state. | Open. Two alternatives failed and the prior path remained in use. |
| P13 | Public selection and drift test | C45 Selected routing owner | On ordinary Selected C117, Project load and first Summary succeed with host storage defaults. A deliberate Manifest or catalog drift is still refused before dispatch. | Focused. Corrected Selected pin passed the ordinary Example. |
| P14 | Publication fault and recovery matrix | C45 watcher and Selected startup owner | A failed delivery produces one explicit outcome and zero automatic retries or fallback. Replaying the same watcher ID cannot duplicate committed effects. Coverage loss and recovery are observable. The permitted single pre-commit restage remains inside the original invocation. | Partial. Startup and focused repeat controls passed. Recovery remained open. |
| P15 | Rust/Python carrier parser corpus | C30 Rust Atom loader owner | For the shared malformed and valid corpus, Rust agrees with Python and the byte contract on accept/refuse, typed Header, identity, and preserved framing. Rebuild old stages after a parser-semantics change. | Focused. Focused corrected cases passed. |
| P16 | Manifest selection equivalence tests | C30 capture owner with Model validator owner | Rust and the approved validator agree on the selected control root or refusal for the corpus, including name spelling and reserved roots. Record the approved scan-depth exception and verify the compiled Model. | Partial. 19/20 matched; one depth limit and compiled Model scope remain. |
| P17 | Darwin and Linux watcher convergence suite | C30 Rust watcher owner | Directory moves, root replacement, symlinks, same-inode round trips, and queue overflow converge to a fresh scan. Each live registration is unique, with any out-of-tree scope explicit. | Focused. Corresponding native recovery cases passed. |
| P18 | Watcher alias and restart stress test | C30 Rust watcher owner | Alias and split-batch events converge on both platforms. Invalid root replacement preserves the checkpoint, real deletion clears stale rows, and the journal stays within its bound during sustained churn. | Partial. Reproductions passed on corrected pins. Sustained RSS stayed unmeasured. |
| P19 | Staging budget and atomic capture test | C30 Rust staging owner | Admit a valid near-limit entry and keep metadata-only diagnostics for over-limit input. Invalid ancestors and mid-capture moves cannot corrupt unrelated rows or commit stale paths. | Focused. Budget, eligibility, and identity fixes passed retests. |
| P20 | Parse-byte digest and private scratch test | C61 capture owner | The returned digest identifies the exact parsed bytes, including under a concurrent source change. Temporary Graph staging stays inside private Runtime scratch. The check proves both behaviors independently. | Focused. Exact-byte control and private-scratch repair recorded. |
| P21 | Bounded typed capture at the gated startup endpoint | C59 Current capture owner | Replay the large capture at the approved memory budget and complete startup inside its timeout. Confirm ordered parity and the updated image's normal delivery evidence. | Focused. Paged reader passed the gated release. |
| P22 | Watcher-driven browser and cold startup check | C59 Current watcher owner with Delivery | All original Workspace and promotion cases pass without unnecessary full scans. Cold startup on the intended image reaches the SQL-ready marker. Raw health responses and startup traces survive failure. | Partial. Browser cases and loader marker verified. Initial cold failure cause remained unknown. |
| P23 | Pinned dependency advisory scan | Rust dependency owner for C30 | Audit the candidate lockfile against a dated advisory snapshot. No unresolved applicable advisory remains without a recorded owner decision. Retain advisory and maintenance output. | Focused. Patched lockfile passed the dated vulnerability scan. |
| P24 | Matched end-to-end benchmark before substitution | C30 parser owner | Compare baseline and candidate on identical fixtures, caches, and cold Workbench readiness endpoints. Verify output parity and agreed wall-time and memory thresholds before changing the parser. | Focused. The paired result informed the decision to retain Python on that path. |
| P25 | Retained projection reuse after coverage loss | Current Rust watcher integration owner | Confirm unchanged Structure reuses the projection after coverage loss. A changed Structure still rebuilds and passes the same packaged canary. | Focused. Host and C63 receipts passed. |
| P26 | Query-log retention and completion contract tests | C115 query-log owner with Workbench spec owner | Under the accepted 48-hour rule, verify physical expiry and the admitted visibility of named and SQL reads. With a saturated log queue, prove Run completion meets the contract and record the log-delivery outcome separately. | Open. AN-T-4243 is source-confirmed. No passing runtime control for this criterion. |
| P27 | Scoped compatibility admission matrix | C115 startup/admission owner with C45 launcher owner | Ordinary launch without the required publication binding is refused unless an admitted compatibility contract explicitly defines that profile. Verify declared fixture behavior and a valid Selected launch independently. | Open. AN-T-4244 is source-confirmed. Selected exposure was unproved. |

### Compiler, tooling and harness failures

| Issue | Preventive control | Proposed owner | Pass criterion | Evidence |
| --- | --- | --- | --- | --- |
| T01 | Pinned crate-local check and lint sequence | C115 Rust crate owner | Verify formatter, compiler and all-target Clippy on the candidate lockfile. The relevant build and linked test suites pass. A known compile and lint defect produces the expected nonzero result. | Partial. Historical seals passed. Pilot verified the standalone formatter only. |
| T02 | Crate-root and exact isolation preflight | C115 fixture owner with Project Ticket owner | Resolve the exact crate manifest and Draft identities before execution. Run all named isolation tests without skips, validate fixture imports, and verify proposed IDs are unused before allocation. | Partial. Pilot caught a deliberate identity mismatch and unexpected skip. |
| T03 | Native readiness and extension preflight | C115 native test owner | Match the binary and extension identities, observe socket readiness from the expected process, and retain stderr and exit status. Repeated clean attempts execute the original cases and establish a disposition for any repeat failure. | Partial. Extension rerun and later suites passed. Intermittent cause remained open. |
| T04 | Rollback harness self-check and native fault control | C115 rebuild test owner | Prove the fixture distinguishes internal schemas from application schemas, reaches the intended injection, and observes expected effects before, during, and after rollback. | Focused. Later scoped socket and framing suites passed. |
| T05 | Frozen comparison input manifest | AN-T-4190 fixture owner | Verify filesystem, Model/Structure, Runtime domain, capture hashes, producer pins, and intended Project for both arms before any replay. Mismatched inputs stop the run with the exact field named. | Partial. Runtime-domain recapture and later 62,940-path check passed. |
| T06 | Paired endpoint and readiness contract | C115 performance qualification owner | Label transport, route, start and ready events, fixtures, cache state, and timing scope. Use identical inputs and equivalent endpoints for parity and performance. A private trace cannot satisfy the routed assertion. | Partial. Bounded routed comparison exists. Full-path profiling remained open. |
| T07 | Observer ancestry and readiness assertion | C45/C117 harness owner | Observe the intended process identity and ancestry after environment setup. Record requested events with request and process identities. Missing events or wrong ancestry fail the receipt before it supports a claim. | Partial. Corrected producer meter passed. A later routed observer was missed. |
| T08 | Matched Static and zero-skip qualification | C96 Check owner with C115 fixture owner | Compare baseline and candidate at the same check settings and test count. Zero required skips. List inherited and new denials with their authority status. New source or fixture failures are visible and attributed. | Partial. Exact Static receipt and pilot skip calibration exist. Authority retained inherited denials. |
| T09 | C61 dependency and linker preflight | C61 Rust build owner | Resolve the correct frontend dependencies, executable, DuckDB library and architecture before collection. The expected six Rust cases run without skips. Report debug-strip warnings separately from link failure. | Focused. Provisioned parity and rebuilt digest suite passed. |
| T10 | Isolated or serialized Cargo registry test | C81 build owner | Two build stages install against their intended cache policy without concurrent unpack errors. An injected build failure exposes child stdout/stderr and the exact failed stage in the surfaced receipt. | Partial. Cache access was serialized. Exposed diagnostics need their own check. |
| T11 | Positive and negative packaged loader canary | C30 loader owner with Delivery | A real Rust execution emits its loader marker and proves database reuse. A missing marker fails the canary. All mocked browser requests are answered by the mock. | Focused. Fixed fixture and packaged loader marker verified. |
| T12 | Packaging inputs comparison and Docker-free source test | C81 and Studio packaging owners | Both image paths select all required C115 inputs and the intended DuckDB library. Source-only tests never reach Docker cleanup. The intended image passes the Selected smoke check. | Focused. Guarded source checks and bounded Selected image passed. |
| T13 | Self-contained source and Project binding preflight | Worktree tooling owner with Project admission owner | Verify pinned objects and Project binding in the destination before analysis. Refuse unresolved alternates or an inadmissible root with an attributable cause. Host metadata does not block scoped cleanup. | Partial. Self-contained export worked. MCP binding required manual handling. |
| T14 | Builder ownership, cache diagnostics, and recovery verification | C81 builder owner with C63 Delivery | Run against a verified builder and exact cache context. Save terminal daemon status and cache-hit evidence. Recovery uses the original identity and leaves shared caches untouched. Verify the real recovery path separately from mocks. | Partial. Warm cache hit and mocked recovery verified on their own pins. |
| T15 | Guard attribution and resource telemetry control | AN-T-4190 resource/guard owner | Force each guard stop and record the actual threshold or failed probe. Verify one settlement path and sample private DB, WAL, staging and anonymous spill usage, tied to the owned process. | Partial. Swap and settlement had receipts. Full descriptor-based attribution was unverified. |
| T16 | Current startup observer and failure classification | C59 Current startup and harness owners | One fully observed Current attempt reaches its intended dispatch point with matching basis, raw health evidence, child exit information and relay provenance. Parser and teardown controls refuse to mask any unattributed failure. | Partial. Parser and teardown defects were isolated. The -9 signal source stayed unknown. |
| T17 | Faithful Darwin rollback observation | C115 native fixture owner | The intended native fault point is reached through the normal execution path. Capturing it does not change the query outcome. Verify rollback and cleanup at that point. | Open. A different pre-COMMIT injection cannot establish the native CTAS claim. |
| T18 | Terminal C61 authority audit test | C61 call-audit owner | The full audit completes on a Project corpus with the original C00 scope case. Each import or call is admitted, denied, or reported as unresolved with evidence. No uncaught mapping exception truncates the report. | Partial. Later reports completed. The original mapping cause stayed unknown. |
| T19 | Immutable same-image observer before installation claims | C63 Delivery owner | Record the exact image identity for the separate observer run and subsequent decision. If the image changes, invalidate that receipt. Admit parallel build work only when host capacity covers both arms. | Partial. Separate same-image control was adopted. C63 has no supported pause for this step. |

### Host and environment constraints

| Issue | Preventive control | Proposed owner | Pass criterion | Evidence |
| --- | --- | --- | --- | --- |
| H01 | Free-space admission and owned abort | Delivery host operator | Measure free space on the actual build and work volumes. The approved floor plus the measured peak for the proposed workload fits before admission. Check free space during execution and verify terminal settlement after a stop. | Partial. Scoped abort and recovery are evidenced. Workload-specific headroom still matters. |
| H02 | Serialized memory and swap admission | AN-T-4190 qualification owner with host operator | Verify an exclusive window, fresh headroom, functioning guard probes, and owned process identity before the full-size run. A guard stop records the actual metric and a settled terminal state. | Partial. Guard stops and a later bounded private control are evidenced. No full-size pass at cutoff. |
| H03 | Authorized host and sandbox capability preflight | Host operator with the affected harness owner | Prove required browser launch, watcher registration, and owner-bound process and group inspection in the intended environment before running the expensive check. Report a prerequisite failure explicitly. | Partial. Some authorized native tests ran. Darwin group settlement remained unproved. |
| H04 | Pinned toolchain and native library preflight | C115 Rust build owner | Resolve Rust 1.100.1, required Cargo components, DuckDB 2.0.0, and the matching DuckPGQ binary for the actual host and target. Confirm from that same environment before admitting linked tests. | Partial. Artifact identities were recorded, but the pilot could not establish the linked environment. |

### Acceptance for prevention evidence

- Record the issue ID, responsible owner, exact candidate, check or
  operating control, and observed outcome. A check that was skipped
  or failed before the target boundary cannot satisfy the criterion.
- When practical, retain a failure on the original pin or a deliberate
  negative control, then a pass on the corrected pin. A resource guard
  passes its stop test by refusing or settling the owned workload as
  specified. Record actual runtime qualification separately.
- A grouped run can satisfy several rows when its receipt names each
  exact assertion and outcome. Review any unmet part of a row before
  marking it covered.

## Focused qualification on 2026-12-04

Integrated candidate `2d47b9b5fb902a77a55f69f1709fe44fe9a5de06`, tree
`5c1fc24b62fcedcf96bb33fdb0a5a96dde5ff168`. The isolated inventory
and the clean integrated source used for qualification are separate.

- 58 routing and analysis tests, 64 publication and continuity tests,
  and five packaging source checks passed. The routing group also
  passed 17 subtests. Three exact C115 source-isolation tests passed.
  Zero required tests skipped.
- The optional runner verifies the clean pin, compares exact test
  discovery with the saved manifest, and rejects skipped or missing
  tests. Negative controls confirmed that it refuses an exit-zero
  skip and stops before execution when a required test is absent.
- Fresh focused evidence is mapped to 18 issue IDs. The ledger records
  the remaining criterion for all 50. Fixture, stub and source results
  provide evidence for their own boundaries.
- The integrated owner has an ordinary Example receipt and a failing
  Selected dependent-Result control. Full-size Current and Selected
  parity, native rollback, and prospective Code Access remain open.
  Rebind affected Result and logging controls after the reviewed
  streaming and Rust query-log implementation has an exact source pin.

[Runner](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/run-controls.py) ·
[Exact test manifest](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/controls.json) ·
[Candidate receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/verified/receipt.json) ·
[Negative controls](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/calibration/receipt.json) ·
[Coverage ledger](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/coverage-ledger.json) ·
[48-hour issue review](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/latest-48h/review.md)

### Native and Code Access follow-up

- The retained Darwin binary passed the one-process, two-database
  control against the integrated crate's matching Rust source
  fingerprint. Both databases answered their authorized queries.
  The control verified foreign-credential and write refusals,
  exclusive create, and unchanged existing database bytes. The
  process group settled. Wall time was 3.462 seconds.
  The receipt identifies the retained artifact and copied inputs.
  [Native receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/native-2d47/receipt.json)
- Verified 30 files in the Code Access owner's evidence ledger.
  Prospective Code Access passed on isolated `c2bdbe3173`, with
  12 named calls allowed and zero denied. The configured result
  retained 177 active-declaration import warnings. The owner
  integrated the repairs at `18aff9ff28`. The streaming and query-log
  successor still requires a sealed pin and combined gate evidence.
  [Authority handoff](/Users/am/.bb/thread-storage/thr_fj4cs5a2w3/4190-code-access/handoff.md)
- The bounded native receipt updates P01, P10, P27, T03 and H04.
  The authority receipt updates P10, T08 and T18. Full-size parity,
  Darwin rollback at the actual fault point, and the streaming and
  query-log acceptance controls remain open. The earlier dated
  cutoff and issue classifications are preserved.

## Review notes

- **Recurring themes.** Equivalent fixtures and readiness endpoints
  mattered as much as kernel behavior. Most important discrepancies
  crossed a boundary: Rust and Python decode, producer and consumer
  budgets, public and private routing, or orchestrator and process
  ownership.
- **Independent limits.** Separate upload, frame, transaction,
  retained Result, disk and memory limits. A passing bounded case
  cannot close a larger comparison. A packaged build can finish with
  the full-size outcome still unknown.
- **Coverage.** Searched BB project threads by titles and Rust, C115,
  Cargo and BuildKit terms. Retrieved 45 complete selected histories
  and sampled raw command-completion events. The detailed work
  follows the 4190 owner, Rust/C115 owners, C61/C30 producers, paired
  Current controls, packaging and profiling partners, AN1 and AN2.
  Checked Git history and exact receipts on the accepted and private
  candidate paths. Inspected release evidence for AN-T-4151,
  AN-T-4152, AN-T-4182, AN-T-4200, AN-T-4201 and the private AN-T-4190 image.
- **Gaps.** AN2's single whole-log export exceeded BB's string length.
  Bounded pages and exact messages recovered the cited delivery
  checks. Eight nested review messages lack standalone BB links.
  The linked excerpts preserve the corresponding raw event numbers. No issue is inferred from unretained CI attempts, disposed
  build output or inaccessible capture-time files. Project search
  and recorded histories bound the inventory. They cannot establish
  failures that no thread, Git change or retained receipt recorded.
- **Review state.** AN1 review is the next gate. No change to a product
  file, default gate, architecture, or runtime was needed for this
  inventory. No Cargo, Clippy, Rustfmt, tests or benchmarks ran under
  this thread. The first turn's primary-source lookup and read-only
  candidate export preceded the revised scope. They are outside
  the incident evidence and confer no pilot result.
