import ReplyChecks
import RebuildDispatch

namespace Anechoic.Programmatic.Endpoint

def rebuildPublisherLabel : Component → String
  | .processors => "processors"
  | .atomProjection => "atom_projection"
  | .implementationAnalysis => "implementation_analysis"
  | .projectModel => "project_model"
  | .projectStructure => "project_structure"
  | .architecture => "architecture"
  | _ => "unadmitted"

def rebuildEvidencePayload (data : ProcessorRebuildCommit) : Value :=
  let intent := data.request.intent
  .object [
    ("scope", .object [("project", .text intent.scope.project), ("runtime", .text intent.scope.runtime),
      ("instance_id", .text intent.scope.instanceId)]),
    ("job_id", .text intent.jobId), ("target", .text intent.target),
    ("resolved_target", .text data.request.binding.resolvedTarget),
    ("publisher", .text (rebuildPublisherLabel data.publisher)),
    ("anechoic_generation", .text data.request.anechoicGeneration),
    ("implementation_generation", data.request.implementationGeneration.map Value.text |>.getD .nullValue),
    ("data_generation", .text data.dataGeneration), ("settlement", .text "committed")]

/-- The Workbench owner observes the closed Result set and dependency
    selection on the prior state, under the admitted Project scope. -/
structure RebuildMembership where
  scope : Scope
  previousData : String
  target : String
  knownResults : List String
  affected : List String
  deriving DecidableEq, Repr

structure RebuildRefresh where
  intent : RuntimeRebuildIntent
  dispatch : NamedRebuildDispatch
  state : WorkbenchState
  pending : List String
  replacements : List (String × String) := []
  error : Option (Fault × String × String) := none
  deriving DecidableEq, Repr

def beginResultRefresh (before : WorkbenchState) (dispatch : NamedRebuildDispatch)
    (publication : ProcessorRebuildCommit) (membership : RebuildMembership) : Option RebuildRefresh := do
  let terminal ← settleNamedRebuild dispatch publication
  let request := publication.request
  let intent := request.intent
  let known := before.results.map RetainedResult.id
  if acceptsReply request_data_rebuild (.succeeded (rebuildEvidencePayload publication)) &&
      membership.scope == intent.scope && membership.previousData == before.dataPin &&
      membership.target == request.binding.resolvedTarget && membership.knownResults == known &&
      uniqueNames known && uniqueNames membership.affected && membership.affected.all known.contains then
    some { intent := intent, dispatch := terminal,
           state := sourceRefresh before publication.dataGeneration,
           pending := membership.affected }
  else none

def advanceResultRefresh (progress : RebuildRefresh) (id : String)
    (attempt : Except ExplicitError RetainedResult) : Option RebuildRefresh :=
  match progress.error, progress.pending with
  | none, next :: tail =>
    if id != next then none
    else match attempt with
      | .error error =>
        if acceptsReply queryRebuild (.partiallySucceeded none error) then
          some { progress with error := some error.fields }
        else none
      | .ok replacement =>
        let invalidIdentity := replacement.id.isEmpty || replacement.originalRun.isEmpty ||
          progress.replacements.any (fun (prior, _) => prior == replacement.id)
        let refresh := if invalidIdentity then .failed "Invalid Result replacement" else .replaced replacement
        match settleResultRefresh progress.state id refresh with
        | .succeeded state => some { progress with
            state := state, pending := tail, replacements := progress.replacements ++ [(id, replacement.id)] }
        | .failed state message => some { progress with
            state := state, error := some (.io, "invalid_result_replacement", message) }
  | _, _ => none

def completedResultRefresh (progress : RebuildRefresh) : Bool :=
  progress.error.isNone && progress.pending.isEmpty

def rebuildFixture : RuntimeRebuildIntent := ⟨⟨"project-a", "run-a", "instance-a"⟩, "job-a", "atoms"⟩

def rebuildDispatch : RuntimeRebuildRequest :=
  ⟨rebuildFixture, ⟨rebuildFixture.scope, "atoms", "mrt.atoms", .atomProjection, false⟩,
    "staging-2", none⟩

def rebuildPrior : WorkbenchState := ⟨"before", [⟨"r1", "run-1", "before"⟩,
  ⟨"r2", "run-2", "before"⟩], [⟨"view1", "r1"⟩, ⟨"view2", "r2"⟩]⟩

def rebuildMembership : RebuildMembership :=
  ⟨rebuildFixture.scope, "before", "mrt.atoms", ["r1", "r2"], ["r1", "r2"]⟩

def resultRefreshError : ExplicitError := ⟨.io, "refresh_error", "refresh refused"⟩

def rebuildControl : Option RebuildRefresh := do
  let phase ← beginResultRefresh rebuildPrior (.pending rebuildDispatch)
    ⟨rebuildDispatch, .atomProjection, "after"⟩ rebuildMembership
  let phase ← advanceResultRefresh phase "r1" (.ok ⟨"r3", "run-3", "after"⟩)
  advanceResultRefresh phase "r2" (.error resultRefreshError)

example :
    let failed := ExplicitError.mk .sql "rebuild_sql" "Processor failed"
    let lost := ExplicitError.mk .outcomeUnknown "rebuild_reply_lost" "Commit outcome unknown"
    let pending := NamedRebuildDispatch.pending rebuildDispatch
    settleNamedRebuildFailure pending rebuildDispatch .atomProjection (.failed failed) =
      some (.failed rebuildDispatch failed) ∧
    settleNamedRebuildFailure pending rebuildDispatch .atomProjection (.unknown lost) =
      some (.unknown rebuildDispatch lost) ∧
    settleNamedRebuildFailure pending rebuildDispatch .architecture (.failed failed) = none ∧
    settleNamedRebuildFailure (.failed rebuildDispatch failed) rebuildDispatch .atomProjection
      (.unknown lost) = none := by decide

example : rebuildControl.any (fun state => state.state.dataPin == "after" &&
    state.state.views == [⟨"view1", "r3"⟩, ⟨"view2", "r2"⟩] && state.replacements == [("r1", "r3")] &&
    state.error == some resultRefreshError.fields && !completedResultRefresh state) = true := by decide

example : beginResultRefresh rebuildPrior (.pending rebuildDispatch)
    ⟨rebuildDispatch, .architecture, "after"⟩ rebuildMembership = none := by decide

example : beginResultRefresh rebuildPrior (.pending rebuildDispatch)
    ⟨rebuildDispatch, .atomProjection, "after"⟩ { rebuildMembership with knownResults := ["r1"] } = none := by decide

example : (rebuildControl.bind (fun progress => advanceResultRefresh progress "r2"
    (.ok ⟨"r4", "run-4", "after"⟩))).isNone = true := by decide

example :
    let settled := do
      let progress ← beginResultRefresh rebuildPrior (.pending rebuildDispatch)
        ⟨rebuildDispatch, .atomProjection, "after"⟩ rebuildMembership
      let progress ← advanceResultRefresh progress "r1" (.ok ⟨"r3", "run-3", "after"⟩)
      advanceResultRefresh progress "r2" (.ok ⟨"r1", "run-4", "after"⟩)
    settled.any (fun progress => progress.error == some (.io, "invalid_result_replacement", "Invalid Result replacement") &&
      progress.replacements == [("r1", "r3")] && progress.state.views == [⟨"view1", "r3"⟩, ⟨"view2", "r2"⟩]) := by decide

end Anechoic.Programmatic.Endpoint
