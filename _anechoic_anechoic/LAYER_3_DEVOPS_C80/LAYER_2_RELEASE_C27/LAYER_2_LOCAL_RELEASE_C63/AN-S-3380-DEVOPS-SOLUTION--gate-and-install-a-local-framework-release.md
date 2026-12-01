---
atom_family: SPEC
atom_id: AN-S-3380
container:
  component: C63
tier: 0
context:
  template: solution
  lens: DevOps
relations:
  ANSWERS:
  - AN-S-3290@30
  IS_REPLACEMENT_FOR:
  - AN-S-3380@16
  - AN-S-3380@17
  - AN-S-3380@18
  - AN-S-3380@19
state:
  status: active
  version: 20
  updated_at: '2026-12-01T19:40:36.078092+00:00'
---

## Summary

Gate and install a local framework release.

## Claim

### Prose Claim

Prepare the default candidate with the scoped checkout builder after the
source Git checkpoint. Pass its exact revision and the original target to
the snapshot release runner. After Static, build the image while Dev E2E
runs. Record each verified result in the journal for Continue and consume
both before smoke. The delivery claim binds the image verified by smoke.

In Dev E2E, always check the API catalog and run a query. Compare the
candidate with the accepted source of the verified predecessor image for the
same target. Skip Console or MCP only when the comparison shows its inputs
are unchanged. Shared changes or an unavailable comparison select both.
Record the baseline and selection reasons in the case report and use them
when deciding which results Continue can reuse.

Report completed phase durations in status and the receipt. Include delivery
verification, image preparation and its wait after Dev E2E, container launch,
and readiness timings when measured.

On host Start, verify the running folder-only runtime in the selected Docker
context. Require its declared root and same-path bind to agree. If several
distinct verified roots admit the Project, refuse to choose one. Use the
Project root for a standalone release. Record the resolved root in the
release journal. Continue reuses the recorded root.

Under the installation lock on Start and Continue, expire eligible scratch
under `.anechoic_tmp/release/staging/` and `.anechoic_tmp/simple_local_release/`
before pending gates. Use the temporary-state TTL from the recorded settings root.
Protect open-run journal paths. Apply AN-S-4733 to completed-delivery cleanup.

Before gates, separately retire proven obsolete production resources as in
AN-S-4733. Do not apply the scratch expiry model to this action.

### Formal Claim

```python
component_workflow(
    component='C63',
    action='run_local_release',
    machine={
        'id': 'c63_run_local_release',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'local_release_requested': {'target': 'preflight', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'local_release', 'detail': {'transport': 'cli', 'runner': 'uv', 'path': 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py', 'command': 'local'}}}},
            }},
            'preflight': {'on': {
                'preflight_passed': {'target': 'preparing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'preflight tests', 'outcome': 'passed'}}},
                'preflight_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'preparing': {'on': {
                'inputs_validated_and_version_bumped': {'target': 'testing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C63'}}},
                'preparation_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'testing': {'on': {
                'static_passed': {'target': 'dev_canary', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'static tests', 'outcome': 'passed'}}},
                'tests_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'dev_canary': {'on': {
                'dev_canary_passed': {'target': 'recording_image', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'dev e2e canary', 'outcome': 'passed'}}},
                'tests_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'recording_image': {'on': {
                'candidate_image_prepared': {'target': 'checking_mcp_canary', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'prepare candidate image', 'outcome': 'completed'}}},
                'build_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'checking_mcp_canary': {'on': {
                'mcp_canary_passed': {'target': 'installing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'verify candidate canary', 'outcome': 'passed'}}},
                'mcp_canary_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'installing': {'on': {
                'package_installed': {'target': 'starting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'copy product to installed framework', 'outcome': 'completed'}}},
                'installation_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'starting': {'on': {
                'runtime_installed_and_started': {'target': 'reporting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C63'}}},
                'installation_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'reporting': {'on': {
                'finalization_failed': {'target': 'failed', 'guard': {
                    'type': 'matchesTrace', 'params': {'kind': 'output', 'outcome': 'failed'}}},
                'release_completed': {'target': 'completed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'completed'}}},
                'release_cleanup_pending': {'target': 'cleanup_pending', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'completed_with_cleanup_pending'}}},
            }},
            'completed': {'type': 'final'},
            'failed': {'type': 'final'},
            'cleanup_pending': {'type': 'final'},
        },
    },
)
```

```python
component_workflow(
    component='C63', action='authorize_local_delivery',
    machine={'id': 'c63_authorize_local_delivery',
 'initial': 'requested',
 'states': {'requested': {'on': {'verify_smoke_plan': {'to': 'check_smoke_plan',
                                                       'expect': {'kind': 'trigger',
                                                                  'detail': {'resume': False,
                                                                             'smoke_enabled': True},
                                                                  'target': 'authorize_local_delivery'}},
                                 'verify_other_plan': {'to': 'check_other_plan',
                                                       'expect': {'kind': 'trigger',
                                                                  'detail': {'resume': False,
                                                                             'smoke_enabled': False},
                                                                  'target': 'authorize_local_delivery'}},
                                 'resume_requested': {'to': 'resume_existing',
                                                      'expect': {'kind': 'trigger',
                                                                 'detail': {'resume': True},
                                                                 'bind': {'accepted_source_sha': 'accepted_source_sha',
                                                                          'package_identity': 'package_identity',
                                                                          'image_id': 'image_id',
                                                                          'project_instance': 'project_instance',
                                                                          'port': 'port'},
                                                                 'target': 'authorize_local_delivery'}},
                                 'refuse': {'to': 'done',
                                            'expect': {'kind': 'output',
                                                       'outcome': 'refused'}}}},
            'check_smoke_plan': {'on': {'gates_verified': {'to': 'check_smoke',
                                                           'expect': {'kind': 'effect',
                                                                      'target': 'C63.gate_evidence',
                                                                      'outcome': 'verified'}}}},
            'check_smoke': {'on': {'smoke_verified': {'to': 'claim_smoke',
                                                      'expect': {'kind': 'effect',
                                                                 'bind': {'image_id': 'image_id',
                                                                          'project_instance': 'project_instance'},
                                                                 'target': 'C63.packaged_smoke',
                                                                 'outcome': 'verified'}}}},
            'claim_smoke': {'on': {'claim_verified_image': {'to': 'new_claim',
                                                            'expect': {'kind': 'effect',
                                                                       'same_as': {'image_id': 'image_id',
                                                                                   'project_instance': 'project_instance'},
                                                                       'target': 'C63.delivery_claim',
                                                                       'outcome': 'recorded'}}}},
            'check_other_plan': {'on': {'other_gates_verified': {'to': 'claim_other',
                                                                 'expect': {'kind': 'effect',
                                                                            'target': 'C63.gate_evidence',
                                                                            'outcome': 'verified'}}}},
            'claim_other': {'on': {'claim_enabled_plan': {'to': 'new_claim_without_smoke',
                                                          'expect': {'kind': 'effect',
                                                                     'target': 'C63.delivery_claim',
                                                                     'outcome': 'recorded'}}}},
            'resume_existing': {'on': {'recorded_identity': {'to': 'retain_claim',
                'expect': {'kind': 'effect', 'target': 'C63.recorded_delivery',
                           'outcome': 'verified',
                           'same_as': {'accepted_source_sha': 'accepted_source_sha',
                                       'package_identity': 'package_identity',
                                       'image_id': 'image_id',
                                       'project_instance': 'project_instance',
                                       'port': 'port'}}}}},
            'retain_claim': {'on': {'delivery_retained': {'to': 'existing_claim',
                                                             'expect': {'kind': 'effect',
                                                                        'same_as': {'accepted_source_sha': 'accepted_source_sha',
                                                                                    'package_identity': 'package_identity',
                                                                                    'image_id': 'image_id',
                                                                                    'project_instance': 'project_instance',
                                                                                    'port': 'port'},
                                                                        'target': 'C63.delivery',
                                                                        'outcome': 'retained'}}}},
            'new_claim': {'on': {'return_claimed': {'to': 'done',
                                                    'expect': {'kind': 'output',
                                                               'outcome': 'claimed'}}}},
            'new_claim_without_smoke': {'on': {'return_claimed_without_smoke': {'to': 'done',
                                                                                'expect': {'kind': 'output',
                                                                                           'outcome': 'claimed_without_smoke'}}}},
            'existing_claim': {'on': {'return_resumed': {'to': 'done',
                                                         'expect': {'kind': 'output',
                                                                    'outcome': 'resumed'}}}},
            'done': {'type': 'final'}}},
)
```

### Lean model

This model covers the retention and cleanup conditions in AN-S-4733. Its inputs describe validated settings and the output available at export. A durable archive must cover both available streams and retain the container metadata. A failed removal retains the container and its saved archive. Later attempts preserve earlier archives for that run and container. Any open release that references a path protects it. Archive expiry requires completed delivery.

```lean
namespace ReleaseRetention

abbrev RunId := Nat
abbrev DockerId := Fin (2 ^ 256)
abbrev Positive := { n : Nat // 0 < n }

def settingsRoot (project : String) (mounted recorded : Option String) : String :=
  recorded.getD (mounted.getD project)

theorem continue_keeps_recorded_root (project root : String) (mounted : Option String) :
    settingsRoot project mounted (some root) = root := rfl

-- The input is the list of distinct verified roots that admit the Project.
def startSettingsRoot (project : String) : List String → Option String
  | [] => some project
  | [mount] => some mount
  | _ :: _ :: _ => none

theorem unique_mount_controls_start (project mount : String) :
    startSettingsRoot project [mount] = some mount := rfl

theorem standalone_start_uses_project (project : String) :
    startSettingsRoot project [] = some project := rfl

theorem ambiguous_start_refuses (project first second : String) (rest : List String) :
    startSettingsRoot project (first :: second :: rest) = none := rfl

structure Key where
  run : RunId
  container : DockerId
  deriving DecidableEq

structure Metadata where
  key : Key
  image : DockerId
  exitCode : Int
  deriving DecidableEq

structure Container where
  source : Metadata
  owned : Bool
  stopped : Bool

-- Timestamped output available from Docker stdout and stderr at this export, in the order captured.
abbrev Transcript := List (Nat × String)

structure Archive where
  source : Metadata
  transcript : Transcript
  deriving DecidableEq

abbrev Store := Key → List Archive

-- A persisted record acknowledges the durable contents. Each attempt uses a fresh export observation.
inductive Attempt where
  | failed
  | persisted (archive : Archive)
  | persistedRemovalFailed (archive : Archive)

inductive Event where
  | archiveFailed | refused | archiveSaved | removalFailed | removed | nextCanaryStarted
  deriving DecidableEq

structure Result where
  remaining : Option Container
  records : Store
  events : List Event

def recordArchive (records : Store) (a : Archive) : Store :=
  fun key => if key = a.source.key then a :: records key else records key

theorem recording_keeps_earlier_archives (records : Store) (newer older : Archive)
    (key : Key) (present : older ∈ records key) :
    older ∈ recordArchive records newer key := by
  by_cases same : key = newer.source.key
  · subst key
    simpa [recordArchive] using List.mem_cons_of_mem newer present
  · simpa [recordArchive, same] using present

def cleanup (c : Container) (records : Store) (available : Transcript) (attempt : Attempt) : Result :=
  match attempt with
  | .failed => ⟨some c, records, [.archiveFailed]⟩
  | .persisted a =>
    if c.owned = true ∧ c.stopped = true ∧ a = ⟨c.source, available⟩ then
      ⟨none, recordArchive records a, [.archiveSaved, .removed]⟩
    else ⟨some c, records, [.refused]⟩
  | .persistedRemovalFailed a =>
    if c.owned = true ∧ c.stopped = true ∧ a = ⟨c.source, available⟩ then
      ⟨some c, recordArchive records a, [.archiveSaved, .removalFailed]⟩
    else ⟨some c, records, [.refused]⟩

def continueRetained (c : Container) (records : Store) (available : Transcript) (retry : Attempt) : Result :=
  let result := cleanup c records available retry
  match result.remaining with
  | some _ => result
  | none => { result with events := result.events ++ [.nextCanaryStarted] }

theorem removal_requires_durable_record (c : Container) (records : Store) (available : Transcript)
    (attempt : Attempt) (removed : (cleanup c records available attempt).remaining = none) :
    ∃ a, attempt = .persisted a ∧ c.owned = true ∧ c.stopped = true ∧ a = ⟨c.source, available⟩ ∧
      (cleanup c records available attempt).records c.source.key = a :: records c.source.key ∧
      (cleanup c records available attempt).events = [.archiveSaved, .removed] := by
  cases attempt with
  | failed => simp [cleanup] at removed
  | persisted a =>
    by_cases ok : c.owned = true ∧ c.stopped = true ∧ a = ⟨c.source, available⟩
    · exact ⟨a, rfl, ok.1, ok.2.1, ok.2.2, by simp [cleanup, ok, recordArchive], by simp [cleanup, ok]⟩
    · simp [cleanup, ok] at removed
  | persistedRemovalFailed a =>
    by_cases ok : c.owned = true ∧ c.stopped = true ∧ a = ⟨c.source, available⟩ <;>
      simp [cleanup, ok] at removed

theorem other_run_or_container_cannot_authorize_removal (c : Container) (records : Store)
    (available : Transcript) (a : Archive) (other : a.source.key ≠ c.source.key) :
    (cleanup c records available (.persisted a)).remaining = some c := by
  have unequal : a ≠ ⟨c.source, available⟩ := fun h => other (congrArg (fun r : Archive => r.source.key) h)
  simp [cleanup, unequal]

theorem mismatched_transcript_blocks_replacement (c : Container) (records : Store) (available : Transcript)
    (a : Archive) (mismatch : a.transcript ≠ available) :
    (continueRetained c records available (.persisted a)).remaining = some c ∧
    (continueRetained c records available (.persisted a)).records = records ∧
    (continueRetained c records available (.persisted a)).events = [.refused] := by
  have unequal : a ≠ ⟨c.source, available⟩ := fun h => mismatch (congrArg Archive.transcript h)
  simp [continueRetained, cleanup, unequal]

theorem failure_preserves_source_and_logs (c : Container) (records : Store) (available : Transcript) :
    (continueRetained c records available .failed).remaining = some c ∧
    (continueRetained c records available .failed).records = records ∧
    (continueRetained c records available .failed).events = [.archiveFailed] := ⟨rfl, rfl, rfl⟩

theorem replacement_requires_ordered_retry (c : Container) (records : Store) (available : Transcript)
    (retry : Attempt) (started : .nextCanaryStarted ∈ (continueRetained c records available retry).events) :
    ∃ a, retry = .persisted a ∧ a = ⟨c.source, available⟩ ∧
      (continueRetained c records available retry).records c.source.key = a :: records c.source.key ∧
      (continueRetained c records available retry).events = [.archiveSaved, .removed, .nextCanaryStarted] := by
  cases retry with
  | failed => simp [continueRetained, cleanup] at started
  | persisted a =>
    by_cases ok : c.owned = true ∧ c.stopped = true ∧ a = ⟨c.source, available⟩
    · exact ⟨a, rfl, ok.2.2, by simp [continueRetained, cleanup, ok, recordArchive],
        by simp [continueRetained, cleanup, ok]⟩
    · simp [continueRetained, cleanup, ok] at started
  | persistedRemovalFailed a =>
    by_cases ok : c.owned = true ∧ c.stopped = true ∧ a = ⟨c.source, available⟩ <;>
      simp [continueRetained, cleanup, ok] at started

theorem durable_retry_completes (c : Container) (records : Store) (available : Transcript) (a : Archive)
    (owned : c.owned = true) (stopped : c.stopped = true) (matchesExport : a = ⟨c.source, available⟩) :
    (continueRetained c records available (.persisted a)).remaining = none ∧
    (continueRetained c records available (.persisted a)).records c.source.key = a :: records c.source.key ∧
    (continueRetained c records available (.persisted a)).events = [.archiveSaved, .removed, .nextCanaryStarted] := by
  simp [continueRetained, cleanup, recordArchive, owned, stopped, matchesExport]

theorem removal_failure_keeps_archive_and_blocks_replacement
    (c : Container) (records : Store) (available : Transcript) (a : Archive)
    (owned : c.owned = true) (stopped : c.stopped = true) (matchesExport : a = ⟨c.source, available⟩) :
    (continueRetained c records available (.persistedRemovalFailed a)).remaining = some c ∧
    (continueRetained c records available (.persistedRemovalFailed a)).records c.source.key = a :: records c.source.key ∧
    (continueRetained c records available (.persistedRemovalFailed a)).events = [.archiveSaved, .removalFailed] := by
  simp [continueRetained, cleanup, recordArchive, owned, stopped, matchesExport]

inductive BuildOrigin where
  | localRelease | verifyImage

inductive BuildOutcome where
  | succeeded (image : DockerId) | failed (image : Option DockerId)

structure BuildLog where
  origin : BuildOrigin
  outcome : BuildOutcome
  availableOutput : List String

abbrev BuildStore := RunId → List BuildLog

def finishBuild (previous : BuildStore) (run : RunId) (origin : BuildOrigin)
    (outcome : BuildOutcome) (output : List String) : BuildStore :=
  fun key => if key = run then ⟨origin, outcome, output⟩ :: previous key else previous key

theorem finished_build_retains_output (previous : BuildStore) (run : RunId) (origin : BuildOrigin)
    (outcome : BuildOutcome) (output : List String) :
    finishBuild previous run origin outcome output run = ⟨origin, outcome, output⟩ :: previous run := by
  simp [finishBuild]

example (previous : BuildStore) (run : RunId) (output : List String) :
    finishBuild previous run .verifyImage (.failed none) output run =
      ⟨.verifyImage, .failed none, output⟩ :: previous run := finished_build_retains_output ..

inductive KeptPath where
  | sharedLock | managedCache | resumableAtomReview | outsideCleanup

inductive ScratchKind where
  | disposable | eligibleJsonReport | protectedPath (kind : KeptPath)

structure ScratchPath where
  kind : ScratchKind
  owners : List RunId

def expireScratch (path : ScratchPath) (isOpen : RunId → Bool) (age : Nat) (hours : Positive) : Bool :=
  if path.owners.any isOpen then false else
    match path.kind with
    | .disposable => decide (hours.val * 3600 < age)
    | .eligibleJsonReport => decide (hours.val * 3600 + 5 * 86400 < age)
    | .protectedPath _ => false

theorem open_run_protects_any_path (path : ScratchPath) (run age : Nat) (hours : Positive)
    (isOpen : RunId → Bool) (owner : run ∈ path.owners) (active : isOpen run = true) :
    expireScratch path isOpen age hours = false := by
  have someOpen : path.owners.any isOpen = true := List.any_eq_true.mpr ⟨run, owner, active⟩
  simp [expireScratch, someOpen]

theorem protected_paths_never_expire (kind : KeptPath) (owners : List RunId) (isOpen : RunId → Bool)
    (age : Nat) (hours : Positive) :
    expireScratch ⟨.protectedPath kind, owners⟩ isOpen age hours = false := by simp [expireScratch]

example :
    expireScratch ⟨.disposable, [0, 1]⟩ (fun run => run == 1) 3601 ⟨1, by decide⟩ = false := by decide

theorem ordinary_scratch_uses_only_temporary_hours (age : Nat) (hours : Positive) (isOpen : RunId → Bool) :
    expireScratch ⟨.disposable, []⟩ isOpen age hours = decide (hours.val * 3600 < age) := rfl

theorem report_uses_five_extra_days (age : Nat) (hours : Positive) (isOpen : RunId → Bool) :
    expireScratch ⟨.eligibleJsonReport, []⟩ isOpen age hours =
      decide (hours.val * 3600 + 5 * 86400 < age) := rfl

-- Include both transcript and metadata ages. Expiry removes the run as a unit.
def expireArchive (deliveryComplete : Bool) (run : RunId) (isOpen : RunId → Bool)
    (firstAge : Nat) (others : List Nat) (days : Positive) : Bool :=
  deliveryComplete && !isOpen run &&
    (firstAge :: others).all (fun age => decide (days.val * 86400 < age))

theorem archive_expiry_waits_for_delivery (run age : Nat) (rest : List Nat)
    (days : Positive) (isOpen : RunId → Bool) :
    expireArchive false run isOpen age rest days = false := rfl

theorem open_archive_never_expires (deliveryComplete : Bool) (run age : Nat)
    (rest : List Nat) (days : Positive) (isOpen : RunId → Bool) (active : isOpen run = true) :
    expireArchive deliveryComplete run isOpen age rest days = false := by
  simp [expireArchive, active]

theorem archive_expires_iff_every_file_is_old (deliveryComplete : Bool) (run firstAge : Nat)
    (others : List Nat) (days : Positive) (isOpen : RunId → Bool) :
    expireArchive deliveryComplete run isOpen firstAge others days = true ↔
      (deliveryComplete = true ∧ isOpen run = false) ∧
      ∀ age ∈ firstAge :: others, days.val * 86400 < age := by
  simp [expireArchive, List.all_eq_true]

-- The pre-gate step has no archive operation. Its input describes scratch.
def preGateExpire (hasInstallationLock inReleaseScratch : Bool)
    (path : ScratchPath) (isOpen : RunId → Bool) (age : Nat) (hours : Positive) : Bool :=
  hasInstallationLock && inReleaseScratch && expireScratch path isOpen age hours

theorem pre_gate_expiry_requires_lock_and_release_scratch (locked inside : Bool)
    (path : ScratchPath) (isOpen : RunId → Bool) (age : Nat) (hours : Positive)
    (h : preGateExpire locked inside path isOpen age hours = true) :
    locked = true ∧ inside = true := by
  cases locked <;> cases inside <;> simp_all [preGateExpire]

theorem pre_gate_expiry_protects_open_run (path : ScratchPath) (run age : Nat)
    (hours : Positive) (isOpen : RunId → Bool)
    (owner : run ∈ path.owners) (active : isOpen run = true) :
    preGateExpire true true path isOpen age hours = false := by
  simp [preGateExpire, open_run_protects_any_path path run age hours isOpen owner active]

theorem pre_gate_expiry_uses_temporary_hours (isOpen : RunId → Bool)
    (age : Nat) (hours : Positive) :
    preGateExpire true true ⟨.disposable, []⟩ isOpen age hours =
      decide (hours.val * 3600 < age) := rfl

inductive ScratchRoot where
  | staging | legacy | elsewhere
  deriving DecidableEq

def releaseScratch (root : ScratchRoot) : Bool :=
  decide (root = .staging ∨ root = .legacy)

def preGateExpireAt (root : ScratchRoot) (locked : Bool) (path : ScratchPath)
    (isOpen : RunId → Bool) (age : Nat) (hours : Positive) : Bool :=
  preGateExpire locked (releaseScratch root) path isOpen age hours

theorem early_cleanup_covers_current_and_legacy (locked : Bool) (path : ScratchPath)
    (isOpen : RunId → Bool) (age : Nat) (hours : Positive) :
    preGateExpireAt .staging locked path isOpen age hours =
      preGateExpire locked true path isOpen age hours ∧
    preGateExpireAt .legacy locked path isOpen age hours =
      preGateExpire locked true path isOpen age hours ∧
    preGateExpireAt .elsewhere locked path isOpen age hours = false := by
  cases locked <;> simp [preGateExpireAt, releaseScratch, preGateExpire]

theorem current_staging_preserves_open_paths (path : ScratchPath) (run age : Nat)
    (hours : Positive) (isOpen : RunId → Bool)
    (owner : run ∈ path.owners) (active : isOpen run = true) :
    preGateExpireAt .staging true path isOpen age hours = false := by
  exact pre_gate_expiry_protects_open_run path run age hours isOpen owner active

end ReleaseRetention
```

### Lean authorization trace proof

This proof uses the terminating paths of the declared
`authorize_local_delivery` workflow and the obligations in AN-S-3290@30.
Each binding has an arbitrary value. A `same_as` guard reuses that value.
The proof checks all 25 obligations for the four terminal outcomes.

```lean
-- Generated from the exact C63 workflow and contract.
-- Workflow SHA-256 9aaee07085ed9e8fe8f227bf802be6a1fe6abd20f44dc0a1328564b5757f7661
-- Contract SHA-256 bd8bb2356a03cc47c35401fcf975170d0b02f606780dfeb1a4e4d7795d96f7ae
namespace LocalDeliveryAuthorization

structure Event where
  transition : String
  kind : String
  target : String
  outcome : String
  detail : List (String × Bool)
  values : List (String × String)

abbrev Trace := List Event
abbrev Bindings := String → String

def isEffect (e : Event) (target : String) : Bool :=
  e.kind == "effect" && e.target == target

def matchesEffect (e : Event) (effect : String × String) : Bool :=
  isEffect e effect.1 && e.outcome == effect.2

def hasEffect (trace : Trace) (effect : String × String) : Bool :=
  trace.any (fun e => matchesEffect e effect)

def hasTarget (trace : Trace) (target : String) : Bool :=
  trace.any (fun e => isEffect e target)

def precedes (trace : Trace) (first second : String × String) : Bool :=
  hasEffect ((trace.dropWhile (fun e => !(matchesEffect e first))).drop 1) second

def terminal (trace : Trace) : Option String :=
  match trace.getLast? with
  | some e => if e.kind == "output" then some e.outcome else none
  | none => none

def observed (trace : Trace) (ref : String × String) : Option String := do
  let event ← trace.find? (fun e => e.transition == ref.1)
  let entry ← event.values.find? (fun value => value.1 == ref.2)
  return entry.2

def sameValue (trace : Trace) (left right : String × String) : Prop :=
  ∃ value, observed trace left = some value ∧ observed trace right = some value


def claimed (values : Bindings) : Trace :=
  [
    ⟨"verify_smoke_plan", "trigger", "authorize_local_delivery", "", [("resume", false), ("smoke_enabled", true)], []⟩,
    ⟨"gates_verified", "effect", "C63.gate_evidence", "verified", [], []⟩,
    ⟨"smoke_verified", "effect", "C63.packaged_smoke", "verified", [], [("image_id", values "smoke_verified.image_id"), ("project_instance", values "smoke_verified.project_instance")]⟩,
    ⟨"claim_verified_image", "effect", "C63.delivery_claim", "recorded", [], [("image_id", values "smoke_verified.image_id"), ("project_instance", values "smoke_verified.project_instance")]⟩,
    ⟨"return_claimed", "output", "", "claimed", [], []⟩
  ]

def claimed_without_smoke (_values : Bindings) : Trace :=
  [
    ⟨"verify_other_plan", "trigger", "authorize_local_delivery", "", [("resume", false), ("smoke_enabled", false)], []⟩,
    ⟨"other_gates_verified", "effect", "C63.gate_evidence", "verified", [], []⟩,
    ⟨"claim_enabled_plan", "effect", "C63.delivery_claim", "recorded", [], []⟩,
    ⟨"return_claimed_without_smoke", "output", "", "claimed_without_smoke", [], []⟩
  ]

def resumed (values : Bindings) : Trace :=
  [
    ⟨"resume_requested", "trigger", "authorize_local_delivery", "", [("resume", true)], [("accepted_source_sha", values "resume_requested.accepted_source_sha"), ("package_identity", values "resume_requested.package_identity"), ("image_id", values "resume_requested.image_id"), ("project_instance", values "resume_requested.project_instance"), ("port", values "resume_requested.port")]⟩,
    ⟨"recorded_identity", "effect", "C63.recorded_delivery", "verified", [], [("accepted_source_sha", values "resume_requested.accepted_source_sha"), ("package_identity", values "resume_requested.package_identity"), ("image_id", values "resume_requested.image_id"), ("project_instance", values "resume_requested.project_instance"), ("port", values "resume_requested.port")]⟩,
    ⟨"delivery_retained", "effect", "C63.delivery", "retained", [], [("accepted_source_sha", values "resume_requested.accepted_source_sha"), ("package_identity", values "resume_requested.package_identity"), ("image_id", values "resume_requested.image_id"), ("project_instance", values "resume_requested.project_instance"), ("port", values "resume_requested.port")]⟩,
    ⟨"return_resumed", "output", "", "resumed", [], []⟩
  ]

def refused (_values : Bindings) : Trace :=
  [
    ⟨"refuse", "output", "", "refused", [], []⟩
  ]

theorem claimed_terminal_output_1 (values : Bindings) :
    terminal (claimed values) = some "claimed" := rfl

theorem claimed_must_effect_2 (values : Bindings) :
    hasEffect (claimed values) ("C63.gate_evidence", "verified") = true := rfl

theorem claimed_must_effect_3 (values : Bindings) :
    hasEffect (claimed values) ("C63.packaged_smoke", "verified") = true := rfl

theorem claimed_must_effect_4 (values : Bindings) :
    hasEffect (claimed values) ("C63.delivery_claim", "recorded") = true := rfl

theorem claimed_must_precede_5 (values : Bindings) :
    precedes (claimed values) ("C63.gate_evidence", "verified") ("C63.delivery_claim", "recorded") = true := rfl

theorem claimed_must_precede_6 (values : Bindings) :
    precedes (claimed values) ("C63.packaged_smoke", "verified") ("C63.delivery_claim", "recorded") = true := rfl

theorem claimed_same_values_7 (values : Bindings) :
    sameValue (claimed values) ("smoke_verified", "image_id") ("claim_verified_image", "image_id") := ⟨_, rfl, rfl⟩

theorem claimed_same_values_8 (values : Bindings) :
    sameValue (claimed values) ("smoke_verified", "project_instance") ("claim_verified_image", "project_instance") := ⟨_, rfl, rfl⟩

theorem claimed_without_smoke_terminal_output_1 (values : Bindings) :
    terminal (claimed_without_smoke values) = some "claimed_without_smoke" := rfl

theorem claimed_without_smoke_must_effect_2 (values : Bindings) :
    hasEffect (claimed_without_smoke values) ("C63.gate_evidence", "verified") = true := rfl

theorem claimed_without_smoke_must_effect_3 (values : Bindings) :
    hasEffect (claimed_without_smoke values) ("C63.delivery_claim", "recorded") = true := rfl

theorem claimed_without_smoke_must_precede_4 (values : Bindings) :
    precedes (claimed_without_smoke values) ("C63.gate_evidence", "verified") ("C63.delivery_claim", "recorded") = true := rfl

theorem resumed_terminal_output_1 (values : Bindings) :
    terminal (resumed values) = some "resumed" := rfl

theorem resumed_must_effect_2 (values : Bindings) :
    hasEffect (resumed values) ("C63.recorded_delivery", "verified") = true := rfl

theorem resumed_must_effect_3 (values : Bindings) :
    hasEffect (resumed values) ("C63.delivery", "retained") = true := rfl

theorem resumed_same_values_4 (values : Bindings) :
    sameValue (resumed values) ("recorded_identity", "accepted_source_sha") ("delivery_retained", "accepted_source_sha") := ⟨_, rfl, rfl⟩

theorem resumed_same_values_5 (values : Bindings) :
    sameValue (resumed values) ("recorded_identity", "package_identity") ("delivery_retained", "package_identity") := ⟨_, rfl, rfl⟩

theorem resumed_same_values_6 (values : Bindings) :
    sameValue (resumed values) ("recorded_identity", "image_id") ("delivery_retained", "image_id") := ⟨_, rfl, rfl⟩

theorem resumed_same_values_7 (values : Bindings) :
    sameValue (resumed values) ("recorded_identity", "project_instance") ("delivery_retained", "project_instance") := ⟨_, rfl, rfl⟩

theorem resumed_same_values_8 (values : Bindings) :
    sameValue (resumed values) ("recorded_identity", "port") ("delivery_retained", "port") := ⟨_, rfl, rfl⟩

theorem refused_terminal_output_1 (values : Bindings) :
    terminal (refused values) = some "refused" := rfl

theorem refused_forbid_effect_2 (values : Bindings) :
    hasTarget (refused values) "C63.delivery_claim" = false := rfl

theorem refused_forbid_effect_3 (values : Bindings) :
    hasTarget (refused values) "C63.delivery" = false := rfl

theorem refused_forbid_effect_4 (values : Bindings) :
    hasTarget (refused values) "C63.install" = false := rfl

theorem refused_forbid_effect_5 (values : Bindings) :
    hasTarget (refused values) "C63.start_mcp" = false := rfl

end LocalDeliveryAuthorization
```
