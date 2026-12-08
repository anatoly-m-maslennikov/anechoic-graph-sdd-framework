import project.anechoic_boundaries

namespace Anechoic.Programmatic

inductive Section where
  | identity | boundaries | contract | solution | formalClaim
  deriving DecidableEq, Repr

/-- Model Manifests declare entities, relations, and Occurrents.
    The Endpoint kind covers API Endpoint and API Group Entry Manifests. -/
inductive ManifestKind where
  | model | project | component | seed | endpoint | solution | otherManifest | otherAtom
  deriving DecidableEq, Repr

structure SectionKey where
  atomId : String
  part : Section
  deriving DecidableEq, Repr

structure FormalSource where
  key : SectionKey
  kind : ManifestKind
  active : Bool
  templateDefinesSection : Bool
  formalText : String
  deriving DecidableEq, Repr

structure HashRow where
  key : SectionKey
  hash : String
  updatedAt : String
  deriving DecidableEq, Repr

def defaultSectionOwner (kind : ManifestKind) (part : Section) : Option Component :=
  match kind, part with
  | .model, _ => some .projectModel
  | _, .formalClaim => none
  | .component, .identity | .seed, .identity => some .projectStructure
  | .component, .boundaries | .component, .contract | .component, .solution
  | .seed, .boundaries | .seed, .contract | .seed, .solution
  | .endpoint, .identity | .endpoint, .boundaries | .endpoint, .contract | .endpoint, .solution
  | .solution, .solution => some .architecture
  | _, _ => none

/-- The Processor-owned SQL view supplies each staged typed section and the SQL hash and clock. -/
def hashSource (sqlHash : String → String) (sqlNow : String) (source : FormalSource) : Option HashRow :=
  if source.active && (defaultSectionOwner source.kind source.key.part).isSome &&
      (!([Section.formalClaim, .solution].contains source.key.part) || source.templateDefinesSection) then
    some ⟨source.key, sqlHash source.formalText, sqlNow⟩
  else none

inductive SourceObservation where
  | ignored
  | present (row : HashRow) | removed (key : SectionKey)
  | unreadable (error : String) | malformed (error : String)
  deriving DecidableEq, Repr

inductive SectionDelta where
  | unchanged | apply (row : HashRow) | remove (key : SectionKey) | failed (error : String)
  deriving DecidableEq, Repr

def compareHash (current : SourceObservation) (applied : Option HashRow) : SectionDelta :=
  match current with
  | .ignored => .unchanged
  | .unreadable error | .malformed error => .failed error
  | .removed key =>
    match applied with
    | none => .unchanged
    | some row =>
      if row.key == key then .remove key else .failed "Mismatched formal section"
  | .present row =>
    match applied with
    | none => .apply row
    | some prior =>
      if prior.key != row.key then .failed "Mismatched formal section"
      else if prior.hash == row.hash then .unchanged else .apply row

/-- Exact typed declaration sets and required predecessor outputs for dispatch. -/
inductive FormalWork where
  | model (manifests templates : String)
  | structure (model identities : String)
  | architecture (model structurePin declarations : String)
  deriving DecidableEq, Repr

structure FormalQueuedInputs where
  manifest : String
  work : FormalWork
  deriving DecidableEq, Repr

structure BuildBasis where
  project : String
  processor : Component
  generationPins : List String
  sectionHashes : List (SectionKey × String)
  /-- Removals confirmed by a valid revision within the pinned staging coverage. -/
  confirmedRemovals : List SectionKey := []
  formalInputs : Option FormalQueuedInputs := none
  deriving DecidableEq, Repr

inductive Attempt where
  | pending | committed | failed (error : String) | unknown (error : String)
  deriving DecidableEq, Repr

structure AttemptRecord where
  basis : BuildBasis
  outcome : Attempt
  deriving DecidableEq, Repr

/-- The prior output belongs to one Processor. The applied rows form the Project ledger. -/
structure Publication where
  basis : Option BuildBasis := none
  outputPin : Option String := none
  applied : List HashRow := []
  project : Option String := none
  deriving DecidableEq, Repr

def belongsToProcessors (component : Component) : Bool :=
  component == .processors || parent component == some .processors

def updatedSection : SectionDelta → Option SectionKey
  | .apply row => some row.key
  | .remove key => some key
  | _ => none

def validUpdate (sectionOwner : SectionKey → Option Component)
    (basis : BuildBasis) (previous : List HashRow) (delta : SectionDelta) : Bool :=
  match delta with
  | .apply row =>
    sectionOwner row.key == some basis.processor &&
      basis.sectionHashes.contains (row.key, row.hash) &&
      !previous.any (fun prior => prior.key == row.key && prior.hash == row.hash)
  | .remove key =>
    sectionOwner key == some basis.processor && basis.confirmedRemovals.contains key &&
      previous.any (fun prior => prior.key == key)
  | .unchanged => true
  | .failed _ => false

def applyDelta (sqlNow : String) (applied : List HashRow) (delta : SectionDelta) : List HashRow :=
  match delta with
  | .apply row => { row with updatedAt := sqlNow } :: applied.filter (fun prior => prior.key != row.key)
  | .remove key => applied.filter (fun prior => prior.key != key)
  | _ => applied

def appliedMatchesInputs (sectionOwner : SectionKey → Option Component)
    (basis : BuildBasis) (applied : List HashRow) : Bool :=
  (basis.sectionHashes.all fun (key, hash) =>
    sectionOwner key != some basis.processor ||
      applied.any (fun row => row.key == key && row.hash == hash)) &&
  (basis.confirmedRemovals.all fun key =>
    sectionOwner key != some basis.processor || !applied.any (fun row => row.key == key))

inductive PublishOutcome where
  | committed (state : Publication) | refused (previous : Publication) (error : String)
  | unknown (error : String)
  deriving DecidableEq, Repr

def prepareProcessorOutput (build : Except String α) (validate : α → Except String Unit)
    (translate : α → Except String β) : Except String β := do
  let output ← build
  validate output
  translate output

/-- The settlement supplies the SQL clock for Last applied in the same transaction as the output.
    The section owner resolver comes from the admitted Manifest routing. -/
def commitBuild (sectionOwner : SectionKey → Option Component) (previous : Publication)
    (basis : BuildBasis) (prepared : Except String String) (sqlNow : String)
    (updates : List SectionDelta) (outcome : Attempt) : PublishOutcome :=
  match prepared, outcome with
  | .error error, _ => .refused previous error
  | .ok output, .committed =>
    let validPrior := previous.project.all (· == basis.project) &&
      (previous.project.isSome || previous.applied.isEmpty) &&
      previous.basis.isSome == previous.outputPin.isSome &&
      previous.basis.all (fun prior => previous.project == some prior.project &&
        prior.processor == basis.processor)
    let inputKeys := basis.sectionHashes.map Prod.fst ++ basis.confirmedRemovals
    let updateKeys := updates.filterMap updatedSection
    let priorKeys := previous.applied.map (·.key)
    let applied := updates.foldl (applyDelta sqlNow) previous.applied
    let validBasis := !basis.project.isEmpty && !basis.generationPins.isEmpty &&
      basis.generationPins.all (fun pin => !pin.isEmpty) &&
      basis.sectionHashes.all (fun input => !input.2.isEmpty)
    if !belongsToProcessors basis.processor then
      .refused previous "Only Processors publish build output"
    else if let some error := updates.findSome? (fun delta =>
        match delta with | .failed error => some error | _ => none) then
      .refused previous error
    else if inputKeys.any (fun key => !(sectionOwner key).any belongsToProcessors) then
      .refused previous "Formal input has no declared Processor owner"
    else if validPrior && validBasis && !output.isEmpty && !sqlNow.isEmpty &&
        inputKeys.all (fun key => !key.atomId.isEmpty) &&
        inputKeys.eraseDups.length == inputKeys.length &&
        updateKeys.eraseDups.length == updateKeys.length &&
        priorKeys.eraseDups.length == priorKeys.length &&
        updates.all (validUpdate sectionOwner basis previous.applied) &&
        appliedMatchesInputs sectionOwner basis applied then
      .committed ⟨some basis, some output, applied, some basis.project⟩
    else .refused previous "Build output or formal inputs are invalid"
  | .ok _, .failed error => .refused previous error
  | .ok _, .unknown error => .unknown error
  | .ok _, .pending => .refused previous "Build has not committed"

def removableStaging (eligible retained : List String) : List String :=
  eligible.filter (fun generation => !retained.contains generation)

end Anechoic.Programmatic
