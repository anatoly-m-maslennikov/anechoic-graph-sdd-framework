inductive Caller where
  | c45 | c111 | other
  deriving DecidableEq

inductive Credential where
  | basis | publication | workbench | save | startup | atom | catalog
  deriving DecidableEq

inductive Action where
  | readBasis | stage | seal | commit | discard
  deriving DecidableEq

inductive Scope where
  | all | atoms | graph | observation | result | results
  deriving DecidableEq

structure Basis where
  runtime : Nat
  endpoint : Nat
  project : Nat
  manifest : Nat
  model : Nat
  structurePin : Nat
  catalog : Nat
  atomEpoch : Nat
  graphEpoch : Nat
  target : Nat
  scope : Scope
  deriving DecidableEq

def permits (caller : Caller) (credential : Credential) (action : Action) : Prop :=
  caller = .c45 ∧
    ((action = .readBasis ∧ credential = .basis) ∨
      (action ≠ .readBasis ∧ credential = .publication))

def inputs (scope : Scope) (graphEnabled : Bool) : Bool × Bool :=
  match scope with
  | .all => (true, graphEnabled)
  | .atoms => (true, false)
  | .graph => (false, graphEnabled)
  | .observation | .result | .results => (false, false)

def ready (sealed current : Basis) (graphEnabled atoms graph : Bool) : Prop :=
  sealed = current ∧
    (current.scope = .graph → graphEnabled = true) ∧
    inputs current.scope graphEnabled = (atoms, graph)

theorem only_c45 c k a (h : permits c k a) : c = .c45 := h.1

theorem basis_cannot_publish a (ha : a ≠ .readBasis) :
    ¬ permits .c45 .basis a := by
  simp [permits, ha]

theorem publication_cannot_read_basis : ¬ permits .c45 .publication .readBasis := by
  simp [permits]

theorem result_rejects_source s c g a r (hs : c.scope = .result ∨ c.scope = .results)
    (h : ready s c g a r) : a = false ∧ r = false := by
  obtain ⟨_, _, hi⟩ := h
  rcases hs with hs | hs <;> simpa [inputs, hs, eq_comm] using hi

theorem disabled_all_inputs : inputs .all false = (true, false) := rfl

theorem disabled_graph_rejected s c a r (hs : c.scope = .graph) :
    ¬ ready s c false a r := by
  simp [ready, hs]

theorem stale_cannot_commit s c g a r (hs : s ≠ c) :
    ¬ ready s c g a r := fun h => hs h.1

structure Visible where
  projection : Nat
  results : Nat
  workspace : Nat

def finish (prior candidate : Visible) (committed : Bool) : Visible :=
  if committed then candidate else prior

theorem rollback_preserves_visible (prior candidate : Visible) :
    finish prior candidate false = prior := rfl

theorem commit_publishes_all (prior candidate : Visible) :
    finish prior candidate true = candidate := rfl

structure Sealed where
  generation : Nat
  basis : Basis

def mayCommit (sealed : Sealed) (requestedGeneration : Nat) (committed : List Nat)
    (current : Basis) (graphEnabled atoms graph : Bool) : Prop :=
  sealed.generation = requestedGeneration ∧ requestedGeneration ∉ committed ∧
    ready sealed.basis current graphEnabled atoms graph

theorem foreign_generation_rejected s g committed c e a r (h : s.generation ≠ g) :
    ¬ mayCommit s g committed c e a r := fun permit => h permit.1

theorem committed_generation_cannot_replay s g committed c e a r (h : g ∈ committed) :
    ¬ mayCommit s g committed c e a r := fun permit => permit.2.1 h

inductive AuditGrant where
  | basis | publish | other
  deriving DecidableEq

def auditPermit (caller : Caller) (grant : AuditGrant) (write : Bool) : Prop :=
  caller = .c45 ∧ grant = (if write then .publish else .basis)

theorem audit_reads_cannot_publish : ¬ auditPermit .c45 .basis true := by
  simp [auditPermit]

theorem only_backend_audits c g w (h : auditPermit c g w) : c = .c45 := h.1

inductive Observation where
  | watcher | liveRuns | runtimeDiagnostics
  deriving DecidableEq

inductive RebuildObservationScope where
  | all | watcher | liveRuns | runtimeDiagnostics | graph | result
  deriving DecidableEq

def observes (scope : RebuildObservationScope) (observation : Observation) : Prop :=
  scope = .all ∨
    (scope = .watcher ∧ observation = .watcher) ∨
    (scope = .liveRuns ∧ observation = .liveRuns) ∨
    (scope = .runtimeDiagnostics ∧ observation = .runtimeDiagnostics)

theorem graph_rejects_observations o : ¬ observes .graph o := by
  simp [observes]

theorem result_rejects_observations o : ¬ observes .result o := by
  simp [observes]

structure AuditJob where
  epoch : Nat
  fence : Nat
  full : Bool

def auditCurrent (job : AuditJob) (sourceEpoch publishedEpoch fence : Nat) : Prop :=
  fence < job.fence ∧
    (job.epoch = sourceEpoch ∨ (job.full = true ∧ publishedEpoch ≤ job.epoch ∧ job.epoch < sourceEpoch))

theorem stale_audit_delta_refused j s p f (delta : j.full = false) (stale : j.epoch ≠ s) :
    ¬ auditCurrent j s p f := by
  simp [auditCurrent, delta, stale]

theorem completed_fence_cannot_publish j s p f (h : j.fence ≤ f) :
    ¬ auditCurrent j s p f := fun allowed => Nat.not_lt_of_ge h allowed.1

def auditPending (job : AuditJob) (sourceEpoch : Nat) : Bool :=
  job.epoch != sourceEpoch

theorem old_seed_preserves_pending j s (h : j.epoch < s) : auditPending j s = true := by
  simpa [auditPending] using Nat.ne_of_lt h

inductive PublicationProfile where
  | native | reducedFixture | declaredContentFixture
  deriving DecidableEq

def auditEndpoint (profile : PublicationProfile) (caller : Caller)
    (grant : AuditGrant) (write : Bool) : Prop :=
  profile = .declaredContentFixture ∧ auditPermit caller grant write

theorem native_has_no_async_audit_endpoint c g w :
    ¬ auditEndpoint .native c g w := by
  simp [auditEndpoint]

def sourceContract (profile : PublicationProfile) : Prop :=
  profile ≠ .reducedFixture

theorem native_requires_source_contract : sourceContract .native := by
  simp [sourceContract]
