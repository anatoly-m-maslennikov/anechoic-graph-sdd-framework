open FormalSpec

private def source_ref : AtomPolicy.AtomRef := ⟨"AN-S-123", 1⟩

private def selected_revision : AuthoringEditBasis :=
  ⟨⟨source_ref.atomId, source_ref.version, .spec, "draft"⟩, "Specification", "t1"⟩

private def edit_request : Contract.atom_lifecycle_create_update_atom.input.parameters :=
  ⟨.object [("atom_id", .text "AN-S-123@1-draft"), ("edit", .boolean true), ("content", .text "new body")], by decide⟩

private def saved_source (id status ref : String) (version : Int)
    (content := "new body") (header := "{}") (path := "atoms/revision.md") : SavedSource :=
  let source := Value.object [("atom_id", .text id), ("ref_id", .text ref), ("status", .text status),
    ("version", .integer version), ("updated_at", .text "t2"), ("filename", .text "revision.md"),
    ("path", .text path), ("header", .text header), ("content", .text content)]
  if valid : conforms 32 authoredAtomResult (.object [("source", source)]) then ⟨source, valid⟩
  else ⟨.object [("atom_id", .text "none"), ("ref_id", .text "none"), ("status", .text "none"),
    ("version", .integer 1), ("updated_at", .text "t2"), ("filename", .text "revision.md"),
    ("path", .text "atoms/revision.md"), ("header", .text "{}"), ("content", .text "content")], by decide⟩

private def edit_ports (destination : AtomRevision) (saved : SavedSource) :
    AuthoringPorts Contract.atom_lifecycle_create_update_atom.input.parameters where
  read_basis := fun _ => .ok ⟨Anechoic.AtomValidationFixtures.entity_model decision_template.ref,
    .edit source_ref, some selected_revision⟩
  plan_destination := fun _ _ _ => .ok ⟨destination, "atoms/revision.md", "{}", "new body"⟩
  apply_and_read := fun _ _ _ _ _ => .ok saved

private def unused_derived : Release.DerivedPorts Contract.atom_lifecycle_create_update_atom.input.parameters where
  read := fun _ _ => .error ⟨invalid_authoring_basis, rfl⟩
  plan := fun _ _ _ _ => .error ⟨invalid_authoring_basis, rfl⟩
  validatePopulationAndPlacement := fun _ _ _ => .error ⟨invalid_authoring_basis, rfl⟩
  guardedCreate := fun _ _ => .error invalid_authoring_basis

#guard
  let expected := selected_revision.revision
  let exact := saved_source "AN-S-123" "draft" "AN-S-123@1-draft" 1
  let foreign := saved_source "AN-S-456" "draft" "AN-S-456@7-draft" 7
  let wrong_status := saved_source "AN-S-123" "ready" "AN-S-123@1" 1
  let wrong_ref := saved_source "AN-S-123" "draft" "AN-S-123@2-draft" 1
  let run destination saved :=
    replyKind (_root_.atom_lifecycle_create_update_atom (edit_ports destination saved) unused_derived edit_request).val
  run expected exact == .succeeded && run expected foreign == .unknown &&
    run expected wrong_status == .unknown && run expected wrong_ref == .unknown &&
    run expected (saved_source "AN-S-123" "draft" "AN-S-123@1-draft" 1 "previous body") == .unknown &&
    run expected (saved_source "AN-S-123" "draft" "AN-S-123@1-draft" 1 "new body" "stale") == .unknown &&
    run expected (saved_source "AN-S-123" "draft" "AN-S-123@1-draft" 1 "new body" "{}" "other.md") == .unknown &&
    run { expected with version := 7 } foreign == .failed

#guard
  let request := fun copy => Value.object [("atom_id", .text "AN-S-123@1-draft"), ("copy", .boolean copy)]
  let selected := some selected_revision
  let selector := AtomPolicy.SourceSelector.draft source_ref
  let other := AtomPolicy.SourceSelector.draft ⟨"AN-S-456", 8⟩
  let draft := selected_revision.revision
  admits_authoring_basis (.object []) .create none &&
    admits_authoring_basis (request true) (.copy selector) selected &&
    admits_authoring_basis (request false) (.revise selector) selected &&
    !admits_authoring_basis (request true) .create none &&
    !admits_authoring_basis (request true) (.revise selector) selected &&
    !admits_authoring_basis (request true) (.copy other) selected &&
    admits_authoring_destination .create none draft &&
    admits_authoring_destination (.copy selector) selected { draft with atom_id := "AN-S-456" } &&
    !admits_authoring_destination (.copy selector) selected draft &&
    admits_authoring_destination (.revise selector) selected { draft with version := 2 } &&
    !admits_authoring_destination (.revise selector) selected { draft with atom_id := "AN-S-456", version := 2 }


#guard
  let request : Contract.atom_lifecycle_create_update_atom.input.parameters :=
    ⟨.object [("summary", .text "Task")], by decide⟩
  let run := fun id ref =>
    let ports : AuthoringPorts Contract.atom_lifecycle_create_update_atom.input.parameters := {
      read_basis := fun _ => .ok ⟨Anechoic.AtomValidationFixtures.entity_model task_template.ref, .create, none⟩
      plan_destination := fun _ _ _ =>
        .ok ⟨⟨id, 1, .ticket, "draft"⟩, "atoms/revision.md", "{}", "new body"⟩
      apply_and_read := fun _ _ _ _ _ => .ok (saved_source id "draft" ref 1) }
    replyKind (_root_.atom_lifecycle_create_update_atom ports unused_derived request).val
  run "AN-T-456" "AN-T-456@1-draft" == .succeeded &&
    run "AN-I-456" "AN-I-456@1-draft" == .failed
