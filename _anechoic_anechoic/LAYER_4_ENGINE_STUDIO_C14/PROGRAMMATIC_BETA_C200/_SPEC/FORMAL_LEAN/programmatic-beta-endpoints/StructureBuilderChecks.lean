open CanonStageFixtures

example (binding : IpcBinding) :
    (Contract.compileStructure binding).input.parameters = Unit ∧ (Contract.compileStructure binding).output = BuildReply :=
  ⟨rfl, rfl⟩

example (binding : IpcBinding) : (Contract.compileStructure binding).traits =
    [.derive_status_from_errors, .reply_correlation, .preserve_settlement is_unknown_commit] := rfl

example (binding : IpcBinding) (invocation : Invocation StructureBuilder.Basis) :
    let solution := _root_.compileStructure invocation
    solution.owner = .projectStructure ∧
      solution.work = .structure invocation.basis.published_model invocation.basis.identity_snapshot ∧
      (Contract.compileStructure binding).side_effects.database_writes =
        (StructureBuilder.access.db.rw.map fun table => FormalSpec.Access.db table .rw) ∧
      publication_matches Anechoic.CanonAtomInputs.structure_input
        (publication_effects StructureBuilder.access) solution.publication := by
  simp [_root_.compileStructure, Contract.compileStructure, Contract.access, publication_matches, read_inputs, compile_inputs,
    commit_publication_and_applied_hashes, SideEffects.database_writes]

#guard
  let scenario := structure_candidate.toOption
  scenario.any fun candidate =>
    candidate.identities.rows.map Prod.fst == ["C14", "C204", "C214", "C215", "EP1", "EP2"] &&
    candidate.identities.rejected.map (·.id) == ["EP3", "C999", "EP4"] &&
    candidate.applied_hashes == [("identity", "source")] &&
    (run_builder (_root_.compileStructure structure_invocation) candidate).any fun result =>
      result.execution.reply.errors.isEmpty &&
      result.execution.reply.warnings.map (·.source) == [some "EP3.md", some "C999.md", some "EP4.md"] &&
      result.execution.confirmed_effects ==
          [.db "canon.ops_canon_attempts" .rw] ++ publication_effects StructureBuilder.access ++
          [.db "canon.ops_canon_compile_issues" .rw] &&
        result.terminal.any (·.outcome == .committed)

#guard
  let draft := _root_.compileStructure structure_invocation
  structure_candidate.toOption.any fun candidate =>
    (run_builder draft candidate (some (.internal_error .publish_failed "trace"))).any fun result =>
      result.execution.reply.errors.length == 1 &&
      result.terminal.any (·.outcome == .failed "publish_failed") &&
      !(result.execution.confirmed_effects.contains (.db "canon.mrt_project" .rw))

#guard
  !(StructureBuilder.compile_identities structure_invocation.basis
    { identity_model with pin := "foreign" } roster []).isOk &&
  let missing_name : Declaration StructureBuilder.Identity :=
    ⟨"EP5", "missing-name.md", [], .ok ⟨.endpoint, some "C214", some "C214",
      Lean.Json.mkObj [("id", .str "EP5"), ("owner", .str "C214")]⟩⟩
  (StructureBuilder.compile_identities structure_invocation.basis identity_model (roster ++ [missing_name]) [])
    |>.toOption.any (fun candidate => candidate.identities.rejected.any (·.source == "missing-name.md"))

#guard
  let shadow := identity_row "C14" "Shadow" .component (some "C204") (some (order false none))
  let loop := identity_row "C100" "Cycle" .component (some "C100") (some (order false none))
  let child := identity_row "EP6" "childOfCycle" .endpoint (some "C100")
  (StructureBuilder.compile_identities structure_invocation.basis identity_model
    (shadow :: roster ++ [loop, child]) []).toOption.any fun candidate =>
      candidate.identities.rows.map Prod.fst == ["C14", "C204", "C214", "C215", "EP1", "EP2"] &&
      candidate.identities.rejected.map (·.id) == ["C14", "EP3", "C999", "EP4", "C100", "EP6"]

#guard
  (StructureBuilder.compile_identities structure_invocation.basis identity_model [] []).toOption.any fun candidate =>
    candidate.identities.rows.isEmpty &&
    candidate.identities.rejected.map (·.reason) == ["No usable Project Identity"]

#guard (List.range 24).all fun number =>
  let id := "EP" ++ toString (100 + number)
  let row := identity_row id "generated" .endpoint (some "C214")
  let valid := (StructureBuilder.compile_identities structure_invocation.basis identity_model (roster ++ [row]) [])
  let invalid := (StructureBuilder.compile_identities structure_invocation.basis identity_model
    (roster ++ [identity_row id "generated" .endpoint (some id)]) [])
  valid.toOption.any (fun c => c.identities.rows.any (·.1 == id)) &&
    invalid.toOption.any (fun c => c.identities.rejected.any (·.id == id) &&
      !c.identities.rows.any (·.1 == id))
