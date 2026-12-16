import C214
import C215

open CanonBuilder FormalSpec

private def invocation : Invocation Unit := ⟨⟨"test-project", "test-runtime", "test-instance"⟩, "attempt", ()⟩

private def graph : BuildGraph invocation Nat :=
  read_inputs fun inputs =>
    compile_inputs inputs fun candidate =>
      commit_publication_and_applied_hashes candidate FormalSpecBuilder.access

private def observe (publish : Bool) {output : Type} (step : Step invocation Nat output) :
    Observation output BuildError Api.Warning Access :=
  match step with
  | .read => ⟨.ok ⟨(), rfl, [("atom_processor.mrt_atoms", ["input row"])]⟩, [], []⟩
  | .compile _ => ⟨.ok 1, [⟨"Skipped declaration", some "source"⟩], []⟩
  | .publish candidate =>
    if publish then ⟨.ok ⟨invocation, candidate, "commit", rfl, rfl, by decide⟩, [], []⟩
    else ⟨.error ⟨.internal_error .publish_failed "trace", []⟩, [], []⟩

private def persist (record : AttemptRecord) : Except (BuildFailure × String) (AttemptReceipt record) :=
  .ok ⟨record, rfl, "record-commit", by decide⟩

private theorem graph_result (publish : Bool) :
    graph.run (observe publish) =
      ⟨⟨if publish then [] else [.internal_error .publish_failed "trace"],
        [⟨"Skipped declaration", some "source"⟩]⟩,
        if publish then publication_effects FormalSpecBuilder.access else []⟩ := by
  cases publish <;>
    simp [graph, read_inputs, compile_inputs, commit_publication_and_applied_hashes, Graph.run, observe,
      Errors.to_list]

example : (graph.run (observe true)).confirmed_effects =
    [.db "canon.mrt_formal_spec" .rw, .db "canon.ops_canon_applied" .rw] := by
  rw [graph_result]
  decide

example :
    let build := graph.run (observe false)
    build.confirmed_effects = [] ∧ build.reply.errors.length = 1 ∧ build.reply.warnings.length = 1 :=
  by simp [graph_result]

example :
    let recorded := record_build_outcome invocation (graph.run (observe true)) persist
    let success := match (reply recorded).result with | .success => true | .fail _ => false
    success = true ∧ recorded.reply.warnings.length = 1 ∧
      recorded.confirmed_effects = [.db "canon.mrt_formal_spec" .rw, .db "canon.ops_canon_applied" .rw,
        .db "canon.ops_canon_attempts" .rw, .db "canon.ops_canon_compile_issues" .rw] :=
  by simp only [graph_result]; decide

example :
    let build := graph.run (observe true)
    let recorded := record_build_outcome invocation build
      (fun _ => .error (.record_attempt_failed, "trace"))
    let failed := match (reply recorded).result with | .success => false | .fail _ => true
    failed = true ∧ recorded.confirmed_effects = build.confirmed_effects ∧ recorded.reply.warnings.length = 1 :=
  by simp only [graph_result]; decide
