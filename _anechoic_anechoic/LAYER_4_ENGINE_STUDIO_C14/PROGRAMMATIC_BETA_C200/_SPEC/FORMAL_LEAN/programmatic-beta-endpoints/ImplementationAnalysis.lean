import EngineRuntime

namespace Anechoic.Programmatic.Endpoint

structure AnalysisBasis where
  implementationGeneration : String
  formal : FormalBasis
  deriving DecidableEq, Repr

def admitsAnalysisBasis (state : RuntimeState) (staged : StagingReceipt) (basis : AnalysisBasis) : Bool :=
  state.implementationRunning && state.activeBasis == some basis.formal &&
    state.implementationPin == some basis.implementationGeneration &&
    state.implementationSchemaBasis == some basis.formal &&
    state.implementationCursor.isSome && staged.coveredThrough == state.implementationCursor &&
    staged.scope == basis.formal.input.scope && staged.loader == .implementation &&
    staged.phase == .continuous && staged.generation == basis.implementationGeneration &&
    staged.schemaBasis == some basis.formal &&
    state.watcher.any (fun watcher => validStaging watcher staged)

def implementationChanges (staged : StagingReceipt) : List GraphInput :=
  if staged.loader == .implementation then
    (staged.effects.flatMap ChangeEffect.paths).map GraphInput.implementation |>.eraseDups
  else []

structure AsIsRequest where
  jobId : String
  basis : AnalysisBasis
  previousPublication : Option String
  deriving DecidableEq, Repr

structure AsIsCommit where
  request : AsIsRequest
  publisher : Component
  graphGeneration : String
  deriving DecidableEq, Repr

def acceptsAsIsCommit (request : AsIsRequest) (receipt : AsIsCommit) : Bool :=
  receipt.request == request && receipt.publisher == .implementationAnalysis &&
    !request.jobId.isEmpty && !receipt.graphGeneration.isEmpty

/-- The comparison reads the selected as-is generation and the admitted Spec Bind set. -/
structure ComparisonRequest where
  jobId : String
  basis : AnalysisBasis
  asIsGeneration : String
  specBindPin : String
  previousPublication : Option String
  deriving DecidableEq, Repr

def admitsComparison (asIs : AsIsCommit) (bindingScope : RuntimeScope) (bindingPin : String)
    (request : ComparisonRequest) : Bool :=
  acceptsAsIsCommit asIs.request asIs && request.basis == asIs.request.basis &&
    request.asIsGeneration == asIs.graphGeneration && bindingScope == request.basis.formal.input.scope &&
    request.specBindPin == bindingPin && !bindingPin.isEmpty && !request.jobId.isEmpty

inductive AsIsSite where
  | importSite (path occurrence : String)
  | callSite (path occurrence : String)
  deriving DecidableEq, Repr

inductive AccessFinding where
  | evaluated (site : AsIsSite) (admitted : Bool)
  | unverified (site : AsIsSite) (endpointId : String)
  | unresolved (site : AsIsSite)
  deriving DecidableEq, Repr

structure SkippedSpecDiagnostic where
  basis : FormalBasis
  endpointId : String
  message : String
  deriving DecidableEq, Repr

inductive AccessEvidence where
  | governed (admitted : Bool)
  | skippedFormalSpec (boundEndpoint : String) (diagnostic : SkippedSpecDiagnostic)
  | unresolved

/-- The selected policy uses the to-be graph, the Spec Bind set, and a site in the as-is publication. -/
def evaluateAccess (resolve : String → String → String → AsIsSite → AccessEvidence)
    (request : ComparisonRequest) (site : AsIsSite) : AccessFinding :=
  match resolve request.basis.formal.architecturePin request.specBindPin request.asIsGeneration site with
  | .governed admitted => .evaluated site admitted
  | .skippedFormalSpec boundEndpoint diagnostic =>
    if diagnostic.basis == request.basis.formal && diagnostic.endpointId == boundEndpoint &&
        !boundEndpoint.isEmpty && !diagnostic.message.isEmpty then
      .unverified site boundEndpoint
    else .unresolved site
  | .unresolved => .unresolved site

structure ComparisonCommit where
  request : ComparisonRequest
  publisher : Component
  generation : String
  deriving DecidableEq, Repr

def acceptsComparisonCommit (request : ComparisonRequest) (receipt : ComparisonCommit) : Bool :=
  receipt.request == request && receipt.publisher == .implementationAnalysis &&
    !request.jobId.isEmpty && !receipt.generation.isEmpty

inductive AnalysisOutput where
  | asIs | comparison
  deriving DecidableEq, Repr

def AnalysisOutput.owns (output : AnalysisOutput) (key : GraphKey) : Bool :=
  match output with
  | .asIs => key.work == .asIs
  | .comparison => [GraphWork.specBind, .comparison].contains key.work

structure GraphRow where
  key : GraphKey
  valuePin : String
  deriving DecidableEq, Repr

/-- The DB snapshots supply complete dependency indexes on the pinned old and new bases. -/
def prepareGraphRows (output : AnalysisOutput) (change : GraphChange) (previous : List GraphRow)
    (built : Except String (List GraphRow)) : Except String (List GraphRow) := do
  let updates ← built
  let oldKeys := (change.previous.map GraphCoverage.key).filter output.owns
  let newKeys := (change.current.map GraphCoverage.key).filter output.owns
  let affected := (affectedGraphKeys change).filter output.owns
  let expected := newKeys.filter affected.contains
  let removalsConfirmed := change.previous.all fun prior =>
    !output.owns prior.key || newKeys.contains prior.key || prior.inputs.any change.inputs.contains
  let agrees (rows : List GraphRow) (keys : List GraphKey) :=
    let rowKeys := rows.map GraphRow.key
    rowKeys.length == keys.length && rowKeys.eraseDups.length == rowKeys.length &&
      keys.all rowKeys.contains && rows.all (fun row => !row.valuePin.isEmpty)
  if oldKeys.eraseDups.length != oldKeys.length || newKeys.eraseDups.length != newKeys.length ||
      !removalsConfirmed || !agrees previous oldKeys || !agrees updates expected then
    .error "Graph output disagrees with affected coverage"
  else
    .ok (previous.filter (fun row => !affected.contains row.key) ++ updates)

def asIsRequestFields : List (String × Shape) :=
  [("job_id", .text), ("previous_publication", nullable digest),
   ("implementation_generation", digest), ("formal_basis", activatedBasis)]

def comparisonRequestFields : List (String × Shape) :=
  asIsRequestFields ++ [("as_is_generation", digest), ("spec_bind_sha256", digest)]

def analysisPublicationFields : List (String × Shape) :=
  [("publisher", .literal "implementation_analysis"), ("data_generation", digest),
   ("settlement", .literal "committed")]

def publish_as_is : Contract :=
  contract .implementationAnalysis "publish_as_is" .publishAsIsGraph .internal [.component .engineRuntime]
    { required := asIsRequestFields } (.record (asIsRequestFields ++ analysisPublicationFields) [])
    [success [.graph, .diagnostics], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def check_spec_bind : Contract :=
  contract .implementationAnalysis "check_spec_bind" .checkSpecBindings .internal [.component .engineRuntime]
    { required := comparisonRequestFields }
    (.record (comparisonRequestFields ++ analysisPublicationFields ++
      [("findings", .array errorRecord), ("unresolved", strings),
       ("unverified", .array (.record [("path", .text), ("occurrence", .text), ("endpoint_id", .text),
         ("reason", .literal "formal_spec_skipped")] []))]) [])
    [success [.graph, .diagnostics], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def implementationAnalysisEndpoints : List Contract := [publish_as_is, check_spec_bind]

end Anechoic.Programmatic.Endpoint
