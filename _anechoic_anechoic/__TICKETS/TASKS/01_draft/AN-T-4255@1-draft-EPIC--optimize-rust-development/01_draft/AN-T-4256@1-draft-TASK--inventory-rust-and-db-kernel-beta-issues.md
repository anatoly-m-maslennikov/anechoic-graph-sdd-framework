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
  updated_at: '2026-12-03T22:08:59.191468+00:00'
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
