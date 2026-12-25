open CanonStageFixtures

example (binding : IpcBinding) :
    (Contract.publishToBeGraph binding).input.parameters = Unit ∧ (Contract.publishToBeGraph binding).output = BuildReply :=
  ⟨rfl, rfl⟩

example (binding : IpcBinding) : (Contract.publishToBeGraph binding).traits =
    [.derive_status_from_errors, .reply_correlation, .preserve_settlement is_unknown_commit] := rfl

example (binding : IpcBinding) (invocation : Invocation FormalSpecBuilder.Basis) :
    let solution := _root_.publishToBeGraph invocation
    solution.owner = .architecture ∧
      solution.work = .architecture invocation.basis.published_model invocation.basis.published_structure
        invocation.basis.declaration_snapshot ∧
      (Contract.publishToBeGraph binding).side_effects.database_writes =
        (FormalSpecBuilder.access.db.rw.map fun table => FormalSpec.Access.db table .rw) ∧
      publication_matches Anechoic.CanonAtomInputs.architecture
        (publication_effects FormalSpecBuilder.access) solution.publication := by
  simp [_root_.publishToBeGraph, Contract.publishToBeGraph, Contract.access, publication_matches, read_inputs, compile_inputs,
    commit_publication_and_applied_hashes, SideEffects.database_writes]

private def review_contract (owner name : String) (access : FormalSpec.Api.Access := {})
    (caller : CallerRule := .any_component) (calls : List CallDeclaration := []) :
    ReviewedContract :=
  ⟨⟨owner, access, {
    input := .call name, output := BuildReply
    typed_errors := FormalSpec.Api.Reply.typed_errors (.invalid_input "fixture")
    side_effects := .none, caller, calls }, none⟩, "checked contract source", none, none, none⟩

private def compile_spec := review_contract "C214" "compileStructure"

private def publish_spec := review_contract "C215" "publishToBeGraph"

private def inputs (rows : StructureBuilder.Candidate) : SpecInput :=
  ⟨"structure", rows, [⟨"C204", "C214", {}⟩, ⟨"C204", "C215", {}⟩], [], (fun _ _ => none), [], []⟩

private def compile_specs (input : SpecInput) (entries : List (Declaration ReviewedContract)) :=
  compile_declarations spec_invocation.basis input entries [("contract", "source")]

#guard
  structure_candidate.toOption.any fun rows =>
    let entries : List (Declaration ReviewedContract) :=
      [⟨"EP1", "EP1.md", [], .ok compile_spec⟩,
       ⟨"EP2", "foreign.md", [], .ok publish_spec⟩,
       ⟨"EP3", "EP3.md", [], .ok publish_spec⟩]
    (compile_specs (inputs rows) entries).toOption.any fun candidate =>
      candidate.formal_specs.rows.map (fun (id, spec) => (id, spec.source, spec.owner, spec.name)) ==
        [("EP1", "EP1.md", "C214", "compileStructure")] &&
      candidate.formal_specs.rejected.map (·.id) == ["EP2", "EP3"] &&
      candidate.applied_hashes == [("contract", "source")] &&
      (run_builder (_root_.publishToBeGraph spec_invocation) candidate).any fun result =>
        result.execution.reply.errors.isEmpty &&
        result.execution.reply.warnings.map (·.source) == [some "foreign.md", some "EP3.md"] &&
        result.execution.confirmed_effects ==
          [.db "canon.ops_canon_attempts" .rw] ++ publication_effects FormalSpecBuilder.access ++
          [.db "canon.ops_canon_compile_issues" .rw] &&
        result.terminal.any (·.outcome == .committed)

#guard
  structure_candidate.toOption.any fun rows =>
    let input := inputs rows
    let crossing := review_contract "C215" "publishToBeGraph" { imports := [.db_adapter .rw], db := { rw := ["canon.foreign"] } }
    let entries : List (Declaration ReviewedContract) :=
      [⟨"EP1", "EP1.md", ["EP2"], .ok compile_spec⟩, ⟨"EP2", "EP2.md", [], .ok crossing⟩]
    !(compile_specs { input with structure_pin := "foreign" } entries).isOk &&
    (compile_specs input entries).toOption.any fun candidate =>
      candidate.formal_specs.rows.isEmpty &&
      candidate.formal_specs.rejected.map (fun item => (item.id, item.reason)) ==
        [("EP1", "Required declaration was skipped"), ("EP2", "Endpoint Access exceeds its parent limit")]

#guard
  structure_candidate.toOption.any fun rows =>
    let target : EndpointRef := ⟨"C214", "compileStructure"⟩
    let limit : ChildAccessLimit := ⟨"C204", "C215", { calls := [target] }⟩
    let input := { inputs rows with limits := [⟨"C204", "C214", {}⟩, limit] }
    let caller := review_contract "C215" "publishToBeGraph" { calls := [target] }
      .any_component [⟨target, Unit, BuildReply, none⟩]
    let denied := review_contract "C214" "compileStructure" {} (.only [.component "Other Component"])
    let entries : List (Declaration ReviewedContract) :=
      [⟨"EP1", "EP1.md", [], .ok denied⟩, ⟨"EP2", "EP2.md", [], .ok caller⟩]
    (compile_specs input entries).toOption.any fun candidate =>
      candidate.formal_specs.rows.map Prod.fst == ["EP1"] &&
      candidate.formal_specs.rejected.map (fun item => (item.id, item.reason)) ==
        [("EP2", "Call does not meet caller, Access, effect, or signature requirements")]

#guard
  structure_candidate.toOption.any fun rows =>
    (compile_specs (inputs rows) [⟨"EP1", "EP1.md", [], .ok compile_spec⟩]).toOption.any fun candidate =>
      let failed := FormalSpec.CallError.internal_error (.database (.commit_outcome_unknown "publish")) "trace"
      (run_builder (_root_.publishToBeGraph spec_invocation) candidate (some failed)).any fun result =>
        result.execution.reply.errors.length == 1 &&
        result.terminal.any (·.outcome == .unknown "commit_outcome_unknown") &&
        !(result.execution.confirmed_effects.contains (.db "canon.mrt_formal_spec" .rw))

#guard
  structure_candidate.toOption.any fun rows =>
    let access : FormalSpec.Api.Access := { imports := [.module "unsigned"] }
    let input := { inputs rows with limits := [⟨"C204", "C215", access⟩] }
    let entries : List (Declaration ReviewedContract) :=
      [⟨"EP2", "EP2.md", [], .ok (review_contract "C215" "publishToBeGraph" access)⟩]
    (compile_specs input entries).toOption.any fun candidate =>
      candidate.formal_specs.rows.isEmpty &&
      candidate.formal_specs.rejected.map (·.reason) == ["Import lacks a matching admitted provider"]

#guard
  structure_candidate.toOption.any fun rows =>
    (compile_specs (inputs rows) [⟨"EP1", "EP1.md", [], .ok compile_spec⟩]).toOption.any fun candidate =>
      let solution := _root_.publishToBeGraph spec_invocation
      let store := CanonAttemptFixtures.store spec_invocation.scope ⟨"fixture-project", "store"⟩
      let stale := CanonAttemptFixtures.invocation spec_invocation.scope .architecture 8
      let start := Anechoic.CanonBuildRun.start solution.plan store "trace" stale
      let foreign_commit (request : Anechoic.LocalDatabase.TransactionRequest) :
          Anechoic.LocalDatabase.DatabaseReply Anechoic.LocalDatabase.CommitReceipt :=
        ⟨.done, .ok ⟨request.connection, "foreign", "commit"⟩, []⟩
      (match start.result with
        | .error ⟨.invalid_input _, []⟩ => start.confirmed_effects.isEmpty
        | _ => false) &&
      (run_builder solution candidate none foreign_commit).any fun result =>
        result.terminal.isNone && result.execution.reply.errors.length == 1 &&
        result.execution.confirmed_effects ==
          [.db "canon.ops_canon_attempts" .rw, .db "canon.mrt_formal_spec" .rw, .db "canon.ops_canon_applied" .rw]

#guard
  structure_candidate.toOption.any fun rows =>
    let spec := { compile_spec with
      formal_access := some "checked access source"
      formal_solution := some "checked solution source" }
    let input := inputs rows
    let review : SolutionReview :=
      ⟨spec.contract.ref, spec.formal_contract, "checked solution source", [], [], ["example_trait"], spec.formal_access⟩
    let adopted := { input with traits := [⟨"example_trait", .only [.component "Structure"]⟩] }
    let entries : List (Declaration ReviewedContract) := [⟨"EP1", "EP1.md", [], .ok spec⟩]
    let check := fun basis => (compile_specs basis entries).toOption.any
    check { adopted with solutions := [review] } (fun c =>
      c.formal_specs.rows.map (fun (id, published) => (id, published.formal_access)) ==
        [("EP1", spec.formal_access)]) &&
    check { input with solutions := [review] }
      (fun c => c.formal_specs.rejected.map (·.reason) == ["Unadmitted Solution Behavior Trait"]) &&
    check { adopted with solutions := [{ review with access_source := none }] }
      (fun c => c.formal_specs.rejected.map (·.reason) ==
        ["Checked Solution does not match the submitted Access, Contract, and Solution"]) &&
    check { adopted with solutions := [{ review with contract_source := "stale" }] }
      (fun c => c.formal_specs.rejected.map (·.reason) ==
        ["Checked Solution does not match the submitted Access, Contract, and Solution"]) &&
    check { adopted with solutions := [{ review with calls := [(⟨"C215", "publishToBeGraph"⟩, none)] }] }
      (fun c => c.formal_specs.rejected.map (·.reason) ==
        ["Solution calls an Endpoint not declared by its Contract"]) &&
    check { adopted with solutions := [{ review with effects := [.write_db "canon.foreign"] }] }
      (fun c => c.formal_specs.rejected.map (·.reason) == ["Solution declares an effect outside its Contract"])

#guard structure_candidate.toOption.any fun rows =>
  let trait : Trait BuildReply := .reply_correlation
  let contract := { compile_spec.contract with
    contract := { compile_spec.contract.contract with traits := [trait] } }
  let entries : List (Declaration ReviewedContract) :=
    [⟨"EP1", "EP1.md", [], .ok { compile_spec with contract }⟩]
  let accepted := inputs rows
  let provider : TraitDeclaration := ⟨trait.name, .only [.component "Structure"]⟩
  let checked := fun catalog => (compile_specs { accepted with traits := catalog } entries).toOption
  (checked [provider]).any (fun candidate => candidate.formal_specs.rows.map Prod.fst == ["EP1"]) &&
    [[], [provider, provider], [{ provider with callers := .only [.component "Architecture"] }]].all
      fun catalog => (checked catalog).any fun candidate =>
        candidate.formal_specs.rejected.map (·.reason) == ["Unadmitted Contract Behavior Trait"]
