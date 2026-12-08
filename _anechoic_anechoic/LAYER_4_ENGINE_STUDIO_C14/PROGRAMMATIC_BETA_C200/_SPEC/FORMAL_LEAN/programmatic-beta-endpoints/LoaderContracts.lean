import EngineRuntime
import DataRoles
import Runtime

namespace Anechoic.Programmatic.Endpoint

def loaderTag : Loader → String
  | .anechoic => "anechoic"
  | .implementation => "implementation"

def phaseTag : StagingPhase → String
  | .foreground => "foreground"
  | .archiveComplete => "archive_complete"
  | .continuous => "continuous"

def loaderBatchFields (loader : Loader) : List (String × Shape) :=
  let (phases, basis, cursor) := match loader with
    | .anechoic => (Shape.enum ["foreground", "archive_complete", "continuous"], Shape.nullValue, nullable .text)
    | .implementation => (Shape.literal "continuous", activatedBasis, Shape.text)
  [runtimeScopeField, ("loader", .literal (loaderTag loader)), ("watcher_id", .text),
   ("generation", digest), ("previous_generation", nullable digest), ("phase", phases),
   ("covered_paths", strings), ("basis", basis), ("covered_since", cursor), ("covered_through", cursor)]

def stagingEffects : Shape := .array (.alternatives [
  .record [("operation", .enum ["create", "edit", "remove"]), ("path", .text)] [],
  .record [("operation", .literal "move"), ("previous_path", .text), ("path", .text)] []])

/-- The request carries only the effects projected into the Loader's subscription. -/
def loaderRequestFields (loader : Loader) : List (String × Shape) :=
  loaderBatchFields loader ++ [("observed_changes", stagingEffects)]

def stagingReceiptShape (loader : Loader) : Shape :=
  .record (loaderBatchFields loader ++ [("changed", stagingEffects), ("parse_issue_table", .text),
    ("parse_issues", strings), ("settlement", .literal "committed")]) []

structure LoaderBatch where
  scope : RuntimeScope
  watcher : String
  generation : String
  previousGeneration : Option String
  phase : StagingPhase
  coveredPaths : List String
  basis : Option FormalBasis
  coveredSince : Option String
  coveredThrough : Option String
  /-- Runtime retains the shared watcher's ordered effects for this batch. -/
  observedEffects : List ChangeEffect
  deriving DecidableEq, Repr

def loaderIssueRole : Loader → DataRole
  | .anechoic => .anechoicParseIssues
  | .implementation => .implementationParseIssues

/-- Processor schema setup and the admitted DB object catalog supply this assignment. -/
structure LoaderIssueTable where
  scope : RuntimeScope
  table : OwnedDbObject
  deriving DecidableEq, Repr

/-- This result represents a settled STG transaction and its parse issue references. -/
structure LoaderCommit where
  receipt : StagingReceipt
  parseIssueTable : String
  deriving DecidableEq, Repr

def matchesLoaderBatch (batch : LoaderBatch) (receipt : StagingReceipt) : Bool :=
  batch.scope == receipt.scope && batch.watcher == receipt.watcher &&
    batch.generation == receipt.generation && batch.previousGeneration == receipt.previousGeneration &&
    batch.phase == receipt.phase && batch.coveredPaths == receipt.coveredPaths &&
    batch.basis == receipt.schemaBasis && batch.coveredSince == receipt.coveredSince &&
    batch.coveredThrough == receipt.coveredThrough

/-- Runtime projects watcher effects before dispatch and checks the same projection at settlement. -/
def loaderEffects (roots : List String) (effects : List ChangeEffect) : List ChangeEffect :=
  effects.filterMap fun effect =>
    match effect with
    | .renamed previous path =>
      match withinRoots roots previous, withinRoots roots path with
      | true, true => some effect
      | true, false => some (.removed previous)
      | false, true => some (.created path)
      | false, false => none
    | other => if other.paths.all (withinRoots roots) then some other else none

def settleLoaderCommit (loader : Loader) (state : RuntimeState) (batch : LoaderBatch)
    (assigned : LoaderIssueTable) (commit : LoaderCommit) : Option RuntimeState := do
  let receipt := commit.receipt
  if receipt.loader != loader then none
  else
    let watcher ← state.watcher
    if matchesLoaderBatch batch receipt &&
        assigned.scope == receipt.scope && assigned.table.role == loaderIssueRole loader &&
        !assigned.table.id.isEmpty && commit.parseIssueTable == assigned.table.id &&
        receipt.effects == loaderEffects (watcher.roots loader) batch.observedEffects &&
        (receipt.effects.flatMap ChangeEffect.paths).all (withinRoots receipt.coveredPaths) &&
        receipt.parseIssues.all (fun reference => !reference.isEmpty) &&
        receipt.parseIssues.eraseDups.length == receipt.parseIssues.length &&
        (receipt.coveredSince.toList ++ receipt.coveredThrough.toList).all (fun cursor => !cursor.isEmpty) &&
        (loader == .anechoic || receipt.schemaBasis.isSome) then
      commitStaging state receipt
    else none

theorem stagingSettlementRequiresMatchingLoader (loader : Loader) (state : RuntimeState)
    (batch : LoaderBatch) (assigned : LoaderIssueTable) (commit : LoaderCommit)
    (settled : settleLoaderCommit loader state batch assigned commit ≠ none) :
    commit.receipt.loader = loader := by
  by_cases role : commit.receipt.loader = loader
  · exact role
  · simp [settleLoaderCommit, role] at settled

def loaderScopeValue (scope : RuntimeScope) : Value :=
  .object [("project", .text scope.project), ("runtime", .text scope.runtime),
    ("instance_id", .text scope.instanceId)]

def loaderBasisValue (basis : FormalBasis) : Value :=
  let hashes := basis.input.hashes
  .object [("scope", loaderScopeValue basis.input.scope), ("formal_invocation_id", .text basis.input.invocationId),
    ("anechoic_generation", .text basis.input.anechoicGeneration), ("manifest_sha256", .text basis.input.manifest),
    ("declared_hashes", .object [("model_manifests", .text hashes.modelManifests),
      ("templates", .text hashes.templates), ("component_identities", .text hashes.componentIdentities),
      ("architecture_declarations", .text hashes.architectureDeclarations)]),
    ("model_sha256", .text basis.model), ("structure_sha256", .text basis.structurePin),
    ("architecture_sha256", .text basis.architecturePin)]

def loaderEffectValue : ChangeEffect → Value
  | .created path => .object [("operation", .text "create"), ("path", .text path)]
  | .changed path => .object [("operation", .text "edit"), ("path", .text path)]
  | .removed path => .object [("operation", .text "remove"), ("path", .text path)]
  | .renamed previous path =>
    .object [("operation", .text "move"), ("previous_path", .text previous), ("path", .text path)]

def loaderCommitValue (commit : LoaderCommit) : Value :=
  let receipt := commit.receipt
  .object [("scope", loaderScopeValue receipt.scope), ("loader", .text (loaderTag receipt.loader)),
    ("watcher_id", .text receipt.watcher), ("generation", .text receipt.generation),
    ("previous_generation", (receipt.previousGeneration.map Value.text).getD .nullValue),
    ("phase", .text (phaseTag receipt.phase)), ("covered_paths", .array (receipt.coveredPaths.map Value.text)),
    ("basis", (receipt.schemaBasis.map loaderBasisValue).getD .nullValue),
    ("covered_since", (receipt.coveredSince.map Value.text).getD .nullValue),
    ("covered_through", (receipt.coveredThrough.map Value.text).getD .nullValue),
    ("changed", .array (receipt.effects.map loaderEffectValue)), ("parse_issue_table", .text commit.parseIssueTable),
    ("parse_issues", .array (receipt.parseIssues.map Value.text)), ("settlement", .text "committed")]

end Anechoic.Programmatic.Endpoint
