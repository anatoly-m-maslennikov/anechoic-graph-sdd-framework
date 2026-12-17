import C214
import C215
import CanonModelEndpoint
import ModelEngineFixtures
import CanonAttemptFixtures

open CanonBuilder FormalSpec
open Anechoic.Programmatic (Component)
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply TransactionRequest)

private def invocation : Invocation Unit := ⟨⟨"test-project", "test-runtime", "test-instance"⟩, "7", ()⟩

private def access (owner : Component) : Api.Access :=
  if owner == .projectStructure then StructureBuilder.access else FormalSpecBuilder.access

private def graph (owner : Component) : BuildGraph invocation Nat :=
  read_inputs (if owner == .projectStructure then Anechoic.CanonAtomInputs.structure_input
    else Anechoic.CanonAtomInputs.architecture) fun inputs =>
    compile_inputs inputs fun candidate =>
      commit_publication_and_applied_hashes candidate (access owner)

private def observe (publish : Bool) {output : Type} (step : Step invocation Nat output) :
    Observation output BuildError Api.Warning Access :=
  match step with
  | .read _ => ⟨.ok ⟨(), rfl, [("atom_processor.mrt_atoms", ["input row"])]⟩, [], []⟩
  | .compile _ => ⟨.ok 1, [⟨"Skipped declaration", some "source"⟩], []⟩
  | .publish candidate =>
    if publish then ⟨.ok ⟨invocation, candidate, "commit", rfl, rfl, by decide⟩, [], []⟩
    else ⟨.error ⟨.internal_error .publish_failed "trace", []⟩, [], []⟩

private def fixture_sha256 (_ : String) : String := String.ofList (List.replicate 64 'a')

private def store := CanonAttemptFixtures.store invocation.scope ⟨"project", "store"⟩

private def solution (owner : Component) : BuildSolution invocation Nat :=
  ⟨owner, CanonAttemptFixtures.work owner, graph owner⟩

private def began (owner : Component) :=
  Anechoic.CanonBuildRun.start (solution owner).plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope owner 7)

#guard [Component.projectStructure, .architecture].all fun owner =>
  let completed := (began owner).result.toOption.map fun admitted =>
    (solution owner).execute admitted store "trace" (observe true)
  completed.any fun result => result.execution.reply.errors.isEmpty &&
    result.execution.reply.warnings.length == 1 &&
    result.execution.confirmed_effects ==
      [.db "canon.ops_canon_attempts" .rw] ++ publication_effects (access owner) ++
      [.db "canon.ops_canon_compile_issues" .rw] &&
    result.terminal.any (·.outcome == .committed)

#guard
  let completed := (began .architecture).result.toOption.map fun admitted =>
    (solution .architecture).execute admitted store "trace" (observe false)
  completed.any fun result => result.execution.reply.errors.length == 1 &&
    result.terminal.any (·.outcome == .failed "publish_failed")

#guard
  let lost := { store with commit := fun request =>
    (⟨.done, .ok ⟨request.connection, "foreign", "commit"⟩, []⟩ : DatabaseReply CommitReceipt) }
  let graph := (began .architecture).result.toOption
  (graph.map fun admitted => (solution .architecture).execute admitted lost "trace" (observe true)).any
    fun result => result.terminal.isNone && result.execution.reply.errors.length == 1 &&
      result.execution.confirmed_effects ==
        [.db "canon.ops_canon_attempts" .rw, .db "canon.mrt_formal_spec" .rw, .db "canon.ops_canon_applied" .rw]

#guard
  let stale := CanonAttemptFixtures.invocation invocation.scope .architecture 8
  let attempted := Anechoic.CanonBuildRun.start (solution .architecture).plan store "trace" stale
  match attempted.result with
  | .error ⟨.invalid_input _, []⟩ => attempted.confirmed_effects.isEmpty
  | _ => false

#guard
  let basis : ModelCompiler.BuildBasis := ⟨invocation.scope.project, "source", "canonical"⟩
  let plan := Anechoic.CanonModelEndpoint.plan invocation.scope "7" basis "templates"
  let admitted := Anechoic.CanonBuildRun.start plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope .projectModel 7)
  (admitted.result.toOption.map fun start =>
      Anechoic.CanonModelEndpoint.build_model invocation.scope "7" basis "templates" start store "trace" fixture_sha256
        (fun _ => ModelEngineFixtures.observe .committed)).any
    fun result => result.execution.reply.errors.isEmpty && result.terminal.any (·.outcome == .committed)

#guard
  let basis : ModelCompiler.BuildBasis := ⟨invocation.scope.project, "source", "canonical"⟩
  let plan := Anechoic.CanonModelEndpoint.plan invocation.scope "7" basis "templates"
  let admitted := Anechoic.CanonBuildRun.start plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope .projectModel 7)
  (admitted.result.toOption.map fun start =>
      Anechoic.CanonModelEndpoint.build_model invocation.scope "7" basis "templates" start store "trace" fixture_sha256
        (fun _ => ModelEngineFixtures.observe (.write_failure (.commit_outcome_unknown "publish")))).any
    fun result => result.execution.reply.errors.length == 1 &&
      result.terminal.any (·.outcome == .unknown "commit_outcome_unknown")

#guard
  let original : ModelCompiler.ApplicableModel :=
    ⟨[("Atom", .str "identity"), ("validation", .str "minimum one")], [("template", .str "form") ]⟩
  let reordered := { original with declarations := original.declarations.reverse }
  let rules_changed := { original with declarations := [("Atom", .str "identity"),
    ("validation", .str "minimum two")] }
  let templates_changed := { original with templates := [("template", .str "revised form")] }
  let material := Anechoic.CanonModelEndpoint.applicable_model_hash_input
  (material original).toOption == (material reordered).toOption &&
    (material original).toOption != (material rules_changed).toOption &&
    (material original).toOption != (material templates_changed).toOption &&
    !(material { original with declarations := original.declarations ++ original.declarations }).isOk

#guard
  let basis : ModelCompiler.BuildBasis := ⟨invocation.scope.project, "source", "canonical"⟩
  let plan := Anechoic.CanonModelEndpoint.plan invocation.scope "7" basis "templates"
  let admitted := Anechoic.CanonBuildRun.start plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope .projectModel 7)
  admitted.result.toOption.any fun start =>
    let result := Anechoic.CanonModelEndpoint.build_model invocation.scope "7" basis "templates" start
      store "trace" (fun _ => "") (fun _ => ModelEngineFixtures.observe .committed)
    result.terminal.any (·.outcome == .failed "compile_failed") &&
      !result.execution.confirmed_effects.contains (.db "canon.mrt_model" .rw)
