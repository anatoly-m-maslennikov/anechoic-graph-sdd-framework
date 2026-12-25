open FormalSpec Anechoic.Model Anechoic.AtomValidationFixtures

private def selected_status_source : AtomRevision := ⟨"AN-S-100", 3, .spec, "ready"⟩

private def selected_status_basis : StatusBasis :=
  let source := selected_status_source
  let occupied : LifecyclePopulationEntry := ⟨⟨"AN-S-200", 2, .spec, "archived"⟩, some "Other", "Specification"⟩
  ⟨"Specification", entity_model spec_atom_family.node_ref, source,
    fixture { status := .str source.status, version := Lean.toJson source.version },
    [⟨source, some "Summary", "Specification"⟩, occupied], fun _ => .ok (), []⟩

private def status_fixture (id target : String) (version : Nat) : Lean.Json :=
  fixture { id := some #[.str id], status := .str target, version := Lean.toJson version }

private def status_ports (candidate : Lean.Json) :
    StatusPorts Contract.atom_lifecycle_change_atom_status.input.parameters where
  read_basis := fun _ => .ok selected_status_basis
  plan_destination := fun _ _ _ => .ok candidate
  apply_and_read := fun _ _ _ revision _ => .ok ⟨⟨revision.atom_id, revision.version⟩, revision.status⟩

private def archive_request : Contract.atom_lifecycle_change_atom_status.input.parameters :=
  ⟨.object [("atom_id", .text "AN-S-100"), ("version", .integer 3), ("target_status", .text "archived")], by decide⟩

private def promote_request : Contract.atom_lifecycle_change_atom_status.input.parameters :=
  ⟨.object [("atom_id", .text "AN-S-100"), ("version", .integer 3), ("target_status", .text "active")], by decide⟩

#guard
  let run := fun id version =>
    (_root_.atom_lifecycle_change_atom_status (status_ports (status_fixture id "archived" version)) archive_request).val
  replyKind (run "AN-S-100" 3) == .succeeded &&
    replyKind (run "AN-S-200" 2) == .refused &&
    replyKind (run "AN-S-300" 1) == .refused &&
    replyKind (run "AN-S-100" 1) == .refused

#guard
  let run := fun id version =>
    (_root_.atom_lifecycle_change_atom_status (status_ports (status_fixture id "active" version)) promote_request).val
  let saved_ref := fun reply => match reply with
    | .succeeded output => workbenchText output "ref_id"
    | _ => none
  saved_ref (run "AN-S-100" 3) == some "AN-S-100@3" &&
    saved_ref (run "AN-S-300" 1) == some "AN-S-300@1" &&
    replyKind (run "AN-S-300" 3) == .refused &&
    replyKind (run "AN-S-200" 1) == .refused &&
    replyKind (run "XY-S-300" 1) == .refused &&
    replyKind (run "AN-T-300" 1) == .refused
