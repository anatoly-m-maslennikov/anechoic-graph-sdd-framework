import model_ownership_checks

open Lean Anechoic.Model Anechoic.ManifestChecks Anechoic.RelationModel

namespace Anechoic.GeneratedValidation

private inductive Expectation where
  | valid
  | invalid (diagnostic : String)
  | uncovered (because : String)

private structure Case where
  name : String
  model : ModelEntity
  declaration : Json
  input : Option Json
  expected : Expectation

private def Case.describe (sample : Case) : Json :=
  let (result, detail) := match sample.expected with
    | .valid => ("valid", "")
    | .invalid diagnostic => ("invalid", diagnostic)
    | .uncovered because => ("uncovered", because)
  Json.mkObj [
    ("case", toJson sample.name), ("entity", toJson sample.model.kind.name),
    ("target", toJson (if sample.input.isSome then "instance" else "model")),
    ("generated_declaration", sample.declaration), ("input", toJson sample.input),
    ("expected", toJson result), ("expected_detail", toJson detail)]

private structure Selection where
  family : AtomFamily
  kind : NodeRef
  template : Option AtomTemplate

private def selections : List Selection :=
  [AtomFamily.spec, .ticket, .project_config].flatMap fun family =>
    let concrete := (atom_templates family compiled_project_config_templates).map fun template =>
      ⟨family, template.ref, some template⟩
    match family with
    | .spec => ⟨family, spec_atom_family.node_ref, none⟩ :: concrete
    | .ticket => concrete
    | .project_config => ⟨family, project_config_atom_family.node_ref, none⟩ :: concrete

private def seeded (seed salt : Nat) : Nat :=
  let mixed := (seed + salt) * 6364136223846793005 + 1442695040888963407
  (mixed % 18446744073709551616) / 4294967296

private def field (name : String) (values : Array Json := #[]) (children : Array Json := #[]) : Json :=
  .arr #[.str name, .arr values, .arr children]

private def property (declaration : PropertyDeclaration) (values : Array Json) : Json :=
  field declaration.property.name values

private def change_values (rows : Array Json) (name : String) (values : Array Json) : Array Json :=
  rows.map fun entry =>
    match entry with
    | .arr #[.str key, _, children] =>
      if key == name then .arr #[.str key, .arr values, children] else entry
    | _ => entry

private def under (input : Json) : List String → (Array Json → Array Json) → Json
  | [], edit => .arr (edit (input.getArr?.toOption.getD #[]))
  | owner :: rest, edit =>
    .arr ((input.getArr?.toOption.getD #[]).map fun entry =>
      match entry with
      | .arr #[.str name, values, children] =>
        if name == owner then .arr #[.str name, values, under children rest edit] else entry
      | _ => entry)

private def read_value (input : Json) : List String → Except String Json
  | [] => .error "Expected a Property path"
  | name :: path => do
    let entries ← input.getArr?
    let some row := entries.find? (fun row => (row.getArr?.toOption.getD #[])[0]? == some (.str name))
      | throw s!"Missing generated Property {name}"
    match row with
    | .arr #[_, .arr #[value], _] => if path.isEmpty then return value else throw "Expected a Property owner"
    | .arr #[_, _, children] => read_value children path
    | _ => throw "Malformed generated Property occurrence"

private def revision (seed : Nat) : Nat :=
  let candidate := 1 + seeded seed 17 % 10000
  match Atom.Header.Revision.version.value.rule with
  | some (.predicate _ decision witness) =>
    if @decide _ (decision candidate) then candidate else witness.getD candidate
  | _ => candidate

private def selected_status (selected : Selection) (seed : Nat) : String :=
  let statuses := (allowed_atom_statuses selected.family).filter fun status =>
    selected.family != .ticket || ticket_template_status_applicable selected.template status
  statuses[seeded seed 29 % statuses.length]?.getD "draft"

private def revision_rule (scope : NodeRef) (status : String) (version : Nat) : EntityInstanceRule :=
  let declaration : InstanceConstraint (String × Nat) := {
    name := "Generated Status and Version constraint"
    properties := [Atom.Header.Revision.status, Atom.Header.Revision.version]
    holds := fun (actual_status, actual_version) => actual_status = status ∧ actual_version = version
  }
  compile_instance_rule scope declaration (fun input => do
    let actual_status ← (← read_value input Atom.Header.Revision.status.ref.path).getStr?
    let actual_version ← (← read_value input Atom.Header.Revision.version.ref.path).getNat?
    return (actual_status, actual_version))
    (fun value => inferInstanceAs (Decidable (value.1 = status ∧ value.2 = version)))

private def sample_input (selected : Selection) (seed : Nat) (generated : Array Json)
    (status_override : Option String := none) : Json :=
  let status := status_override.getD (selected_status selected seed)
  let template := selected.template.or (if selected.family == .spec then some decision_template else none)
  let context := template.toArray.map fun declared =>
    property Atom.Header.Directive.template #[.str declared.token]
  let task_label := if selected.kind == epic_template.ref then "Subepic" else "Subtask"
  let role := atom_role selected.family selected.kind
  let abbreviation := role_midfix role
  let header := #[
    field Atom.Header.identity.property.name #[] #[
      property Atom.Header.Identity.node_kind #[.str "Atom"],
      property Atom.Header.Identity.role #[.str role],
      property Atom.Header.Identity.id #[.str s!"AN-{abbreviation}-{seed % 1000000 + 100}"]],
    field Atom.Header.relations.property.name #[] #[
      field is_contained_by.name #[.str s!"C{seed % 20 + 1}"]],
    field Atom.Header.revision.property.name #[] #[
      property Atom.Header.Revision.status #[.str status],
      property Atom.Header.Revision.version #[toJson (revision seed)]]
    ]
  let context := if selected.family == .spec then
      let tier : Int := if selected.kind == solution_template.ref || selected.kind == axiom_template.ref then 0 else 1
      let viewpoint := if template_in_branch (some selected.kind) ⟨structure_declaration_parent.source⟩ then
        "SWE" else "SPEC"
      context.push (field "Specification" #[] #[property Atom.Header.Directive.Specification.tier #[toJson tier],
          property Atom.Header.Directive.Specification.viewpoint #[.str viewpoint]])
    else if selected.kind == task_template.ref || selected.kind == epic_template.ref then
      context.push (field "Ticket" #[] #[property Atom.Header.Directive.Ticket.label #[.str task_label]])
    else context
  let header := if context.isEmpty then header else header.push (field Atom.Header.directive.property.name #[] context)
  .arr #[
    field Atom.header.property.name #[] header,
    field Atom.content.property.name #[]
      (#[property Atom.Content.summary #[.str s!"Generated summary {seed}"]] ++ generated)]

private def basis (selected : Selection) : ModelEntity where
  kind := selected.kind
  parents := compiled_atom_parents
  properties := compiled_atom_properties
  model_config_templates := compiled_project_config_templates

private def describe_bounds (bounds : Cardinality) : Json :=
  Json.mkObj [("min", toJson bounds.minimum), ("max", toJson bounds.maximum)]

private def describe_property (declaration : PropertyDeclaration) (format : Name)
    (allowed_values : List Json) : Json :=
  Json.mkObj [
    ("path", toJson declaration.ref.path), ("scope", toJson (declaration.ref.node.map (·.name))),
    ("occurrences", describe_bounds declaration.cardinality),
    ("value_cardinality", describe_bounds declaration.value.cardinality),
    ("format", toJson format.toString), ("authority", toJson declaration.authority),
    ("allowed_values", toJson allowed_values)]

private def cases (selected : Selection) (seed : Nat) : List Case := Id.run do
  let name := s!"Generated {seed % 1000000}"
  let label := s!"{selected.kind.name} / {seed}"
  let count := 1 + seeded seed 41 % 3
  let mandatory := seeded seed 43 % 2 == 0
  let bounds : Cardinality := ⟨if mandatory then 1 else 0, some 1⟩
  let owner : PropertySubject := .owned (.property ⟨some selected.kind, Atom.content.ref.path⟩)
  let (decl, values, compiled, allowed, wrong_type) :=
    if seeded seed 59 % 2 == 0 then
      let number := seeded seed 71 % 10000
      let decl : PropertyDeclaration := {
        property := ⟨name⟩
        subject := owner
        authority := "SSOT"
        cardinality := bounds
        value := { format := Nat, cardinality := exactly count,
                   rule := some (.closed_list [number]) }
      }
      let allowed := toJson number
      (decl, Array.replicate count allowed, compile_property_rule decl nat_value_codec, allowed, Json.str "invalid")
    else
      let word := s!"Value {seeded seed 71}"
      let decl : PropertyDeclaration := {
        property := ⟨name⟩
        subject := owner
        authority := "SSOT"
        cardinality := bounds
        value := { format := String, cardinality := exactly count,
                   rule := some (.closed_list [word]) }
      }
      let allowed := Json.str word
      (decl, Array.replicate count allowed, compile_property_rule decl string_value_codec, allowed, toJson (42 : Nat))
  let source := basis selected
  let model := { source with properties := source.properties ++ [compiled] }
  let generated_fields := #[property decl values]
  let data := sample_input selected seed generated_fields
  let description := describe_property decl compiled.format [allowed]
  let test := fun title input expected =>
    (⟨label ++ ": " ++ title, model, description, input, expected⟩ : Case)
  let malformed_cardinality : PropertyDeclaration := { decl with cardinality := ⟨2, some 1⟩ }
  -- The dependent codec is selected alongside the Property declaration above.
  let bad_bounds := { compiled with occurrences := malformed_cardinality.cardinality }
  let bad_values := { compiled with values := ⟨2, some 1⟩ }
  let orphan : PropertyDeclaration := {
    decl with subject := .owned (.property ⟨some selected.kind, ["Missing Parent"]⟩)
  }
  let invalid_authority := { compiled with authority := "Unknown" }
  let conflicting_version : PropertyDeclaration := {
    Atom.Header.Revision.version with
    subject := .owned (.property ⟨some selected.kind, Atom.Header.revision.ref.path⟩)
    value := { format := Nat, cardinality := exactly 1, rule := some (.closed_list [0]) }
  }
  let inconsistent := compile_property_rule conflicting_version nat_value_codec
  let invalid_model := fun title rules manifest error =>
    (⟨label ++ ": " ++ title, { source with properties := source.properties ++ rules },
      manifest, none, .invalid error⟩ : Case)
  let derived_decl := {
    decl with
    authority := "Derived"
    formula := some { input := decl.value.format, evaluate := fun value => value }
  }
  let derived := {
    compiled with
    authority := derived_decl.authority
    declaration_issue := property_declaration_validation.check derived_decl
  }
  let derived_model := { source with properties := source.properties ++ [derived] }
  let derived_description := describe_property derived_decl compiled.format [allowed]
  let rejected_value := match allowed with
    | .str word => .str (word ++ "-refused")
    | _ => toJson ((allowed.getNat?.toOption.getD 0) + 1)
  let removed := under data ["Content"] (fun rows =>
    rows.filter (fun row => (row.getArr?.toOption.getD #[])[0]? != some (.str name)))
  let mut generated := [
    test "valid model" none .valid,
    test "valid instance" (some data) .valid,
    test "omitted Property" (some removed)
      (if mandatory then .invalid s!"Content.{name}: invalid Property occurrence count" else .valid),
    test "too many Property occurrences" (some (under data ["Content"] (fun rows =>
      rows ++ #[property decl values, property decl values])))
      (.invalid s!"Content.{name}: invalid Property occurrence count"),
    test "wrong value format" (some (under data ["Content"] (fun rows =>
      change_values rows name (Array.replicate count wrong_type)))) (.invalid s!"Content.{name}:"),
    test "wrong value cardinality" (some (under data ["Content"] (fun rows =>
      change_values rows name (values.push allowed)))) (.invalid s!"Content.{name}: invalid value count"),
    test "value outside the declared list" (some (under data ["Content"] (fun rows =>
      change_values rows name (Array.replicate count rejected_value)))) (.invalid s!"Content.{name}: Value violates"),
    invalid_model "inverted Property cardinality" [bad_bounds] (describe_property malformed_cardinality compiled.format [allowed])
      s!"Content.{name}: invalid compiled Property declaration",
    invalid_model "named Property allows two occurrences" [{compiled with occurrences := ⟨0, some 2⟩}]
      description s!"Content.{name}: invalid compiled Property declaration",
    invalid_model "unbounded named Property occurrences" [{compiled with occurrences := ⟨0, none⟩}]
      description s!"Content.{name}: invalid compiled Property declaration",
    invalid_model "inverted value cardinality" [bad_values] (Json.mkObj [("property", description), ("value_cardinality", describe_bounds bad_values.values)])
      s!"Content.{name}: invalid compiled Property declaration",
    invalid_model "duplicate Property" [compiled, compiled] description "Duplicate Model Property",
    invalid_model "missing Property owner" [{ compiled with ref := orphan.ref, owner := orphan.subject }]
      (describe_property orphan compiled.format [allowed]) s!"Missing Parent.{name}: unknown Property owner",
    invalid_model "invalid Authority" [invalid_authority]
      (Json.mkObj [("property", description), ("authority", .str "Unknown")]) s!"Content.{name}: Property Authority",
    invalid_model "disjoint inherited Version rules" [inconsistent]
      (describe_property conflicting_version inconsistent.format [toJson (0 : Nat)])
      "Header.Revision.version: inherited value rules",
    ⟨label ++ ": omit Derived Property", derived_model, derived_description, some removed, .valid⟩,
    ⟨label ++ ": author Derived Property", derived_model, derived_description, some data,
      .invalid s!"Content.{name}: Derived Property cannot be authored"⟩
  ]
  if selected.kind == task_template.ref || selected.kind == component_declaration_template.ref then
    let parent_id := s!"AN-T-{seed % 1000000 + 1000100}"
    let atom := field is_child_of.name #[.str parent_id]
    let component := field is_contained_by.name #[.str s!"C{seed % 20 + 1}"]
    let parents (rows : Array Json) := under data Atom.Header.relations.ref.path (fun _ => rows)
    let only_atom := if selected.kind == task_template.ref then Expectation.valid
      else .invalid "Header.Relations: Template requires a Component container"
    let no_group := under data ["Header"] (fun rows =>
      rows.filter (fun row => (row.getArr?.toOption.getD #[])[0]? != some (.str "Relations")))
    generated := generated ++ [
      test "Atom parent" (some (parents #[atom])) only_atom,
      test "both parent Relations" (some (parents #[atom, component])) .valid,
      test "no parent Relation" (some (parents #[]))
        (.invalid "Header.Relations: expected one or two parent Relations"),
      test "missing Relations group" (some no_group) (.invalid "Header.Relations: invalid Property occurrence count")]
    if selected.kind == task_template.ref then
      let own_parent := under (parents #[atom]) Atom.Header.identity.ref.path (fun rows =>
        change_values rows Atom.Header.Identity.id.property.name #[.str parent_id])
      generated := generated ++ [
        test "duplicate Atom parent key" (some (parents #[atom, atom]))
          (.invalid "Header.Relations.IS_CHILD_OF: invalid Property occurrence count"),
        test "Atom is its own parent" (some own_parent) (.invalid "Header.Relations.IS_CHILD_OF:")]
  if selected.family == .spec then
    let invalid_tier := under data ["Header", "Directive", "Specification"] (fun rows =>
      change_values rows Atom.Header.Directive.Specification.tier.property.name #[.str "not an integer"])
    let absent_tier := under data ["Header", "Directive", "Specification"] (fun rows =>
      rows.filter (fun row =>
        (row.getArr?.toOption.getD #[])[0]? != some (.str Atom.Header.Directive.Specification.tier.property.name)))
    generated := generated ++ [
      test "Tier format" (some invalid_tier) (.invalid "Header.Directive.Specification.Tier:"),
      test "Tier is required" (some absent_tier) (.invalid "Header.Directive.Specification.Tier:")
    ]
  if selected.kind == axiom_template.ref || selected.kind == declared_package_template.ref then
    let with_viewpoint := fun value : Json => under data ["Header", "Directive", "Specification"] (fun rows =>
      change_values rows Atom.Header.Directive.Specification.viewpoint.property.name #[value])
    generated := generated ++ [
      test "declared Viewpoint" (some (with_viewpoint (.str "SPEC"))) .valid,
      test "wrong Viewpoint" (some (with_viewpoint (.str "DES"))) (.invalid "Header.Directive.Specification.Viewpoint:")
    ]
  if selected.kind == task_template.ref || selected.kind == epic_template.ref then
    let custom_label := s!"Navigation {seed}"
    let mutation := under data ["Header", "Directive", "Ticket"] (fun rows =>
      (rows.filter fun entry => (entry.getArr?.toOption.getD #[])[0]? != some (.str "Label")).push
        (property Atom.Header.Directive.Ticket.label #[.str custom_label]))
    generated := generated ++ [test "open navigation label" (some mutation) .valid]
  if selected.template.isSome || selected.family == .spec then
    let parent := if selected.template.isNone then decision_template.ref else selected.kind
    let child : NodeRef := ⟨parent.name ++ "//" ++ name⟩
    let narrowing : ModelRelationFact := ⟨child.name, is_narrower_than, parent.name⟩
    let child_model := { model with kind := child, parents := narrowing :: model.parents }
    let manifest := Json.mkObj [
      ("name", .str name), ("parent", .str parent.name), ("relation", .str narrowing.relation.name),
      ("inherited_generated_property", description)]
    let ambiguous := { child_model with parents := narrowing :: child_model.parents }
    generated := generated ++ [
      ⟨label ++ ": generated subtype", child_model, manifest, none, .valid⟩,
      ⟨label ++ ": generated subtype instance", child_model, manifest, some data, .valid⟩,
      ⟨label ++ ": duplicate subtype parent", ambiguous,
        Json.mkObj [("entity", manifest), ("parent_occurrences", toJson (2 : Nat))], none,
        .invalid "Expected exactly one narrowing parent"⟩
    ]
  if selected.kind == task_template.ref || selected.kind == epic_template.ref then
    let status := selected_status selected seed
    let version := revision seed
    let inherited_rule := revision_rule ticket_atom_family.node_ref status version
    let local_rule := revision_rule selected.kind status version
    let joint := { model with instance_rules := [inherited_rule, local_rule], instance_witness := some data }
    let constraint_manifest := Json.mkObj [
      ("scope", .str selected.kind.name), ("upstream", .str ticket_atom_family.node_ref.name),
      ("status", .str status), ("version", toJson version), ("property", description)]
    let incompatible := { joint with instance_rules := [inherited_rule, revision_rule selected.kind status (version + 1)] }
    let mutated := under data Atom.Header.revision.ref.path (fun rows =>
      change_values rows Atom.Header.Revision.version.property.name #[toJson (version + 1)])
    generated := generated ++ [
      ⟨label ++ ": compatible upstream and local constraints", joint, constraint_manifest, none, .valid⟩,
      ⟨label ++ ": disjoint upstream and local constraints", incompatible,
        Json.mkObj [("constraint", constraint_manifest), ("local_version", toJson (version + 1))], none,
        .invalid "Invalid Model instance witness"⟩,
      ⟨label ++ ": inherited Instance Constraint", joint, constraint_manifest, some mutated,
        .invalid (ticket_atom_family.node_ref.name ++ ": " ++ inherited_rule.name)⟩
    ]
  return generated

private def missing_templates : List Case :=
  [(AtomFamily.spec, spec_atom_family.node_ref, "axiom"), (.spec, spec_atom_family.node_ref, "entry_declaration"),
    (.ticket, ticket_atom_family.node_ref, "work_report"), (.project_config, project_config_atom_family.node_ref, "workflow")]
    |>.filterMap fun (family, kind, token) =>
      if atom_template_admitted family (some token) compiled_project_config_templates then none
      else some ⟨s!"legacy {token}", basis ⟨family, kind, none⟩, Json.mkObj [("template", .str token)],
        none, .uncovered "The compiled Model has no declaration for this Template"⟩

private def missing_properties : List Case :=
  [["Header", "Directive", "Specification", "Tier"], ["Header", "Directive", "Specification", "Viewpoint"],
   ["Header", "Directive", "Project Config", "Viewpoint"], ["Header", "Directive", "Ticket", "Priority"],
   ["Header", "Directive", "Ticket", "Target", "Component"],
   ["Header", "Directive", "Ticket", "Target", "Endpoint"]].filterMap fun path =>
    if compiled_atom_properties.any (·.ref.path == path) then none
    else some ⟨s!"missing {String.intercalate "." path}", basis ⟨.spec, spec_atom_family.node_ref, none⟩,
      Json.mkObj [("property", toJson path)], none,
      .uncovered "The compiled Model has no Property declaration at this path"⟩

private def observed (sample : Case) : Except String Unit :=
  match sample.input with
  | none => (validate_model_entity sample.model).map (fun _ => ())
  | some instance_value => validate_entity_instance sample.model instance_value

private def random_seed : IO Nat := do
  let bytes ← IO.getRandomBytes 8
  return bytes.foldl (fun seed byte => seed * 256 + byte.toNat) 0

private def env_nat (name : String) (fallback : IO Nat) : IO Nat := do
  match ← IO.getEnv name with
  | none => fallback
  | some raw =>
    let some value := raw.toNat?
      | throw (IO.userError s!"{name} must be a natural number")
    return value

#eval show IO Unit from do
  let concrete := selections.filter (·.template.isSome)
  let witnesses ← concrete.mapM fun selected => do
    let status := if selected.family == .ticket then "in_queue" else "active"
    let input := sample_input selected 0 #[] (some status)
    let resolve (relation : Relation) (reference : String) :=
      if relation.name == "IS_CONTAINED_BY" && reference == "C1" then some component.ref else none
    if let .error issue := validate_entity_instance (basis selected) input (some resolve) then
      throw (IO.userError s!"No valid witness for {selected.kind.name}: {issue}")
    pure (Json.mkObj [("template", toJson selected.kind.name),
      ("family", toJson selected.family.marker), ("input", input)])
  unless !witnesses.isEmpty do
    throw (IO.userError "No concrete Atom Templates were checked")
  IO.println s!"PASS {witnesses.length} concrete Atom Template witnesses against the compiled Model"
  let seed ← env_nat "ANECHOIC_VALIDATION_SEED" random_seed
  let rounds ← env_nat "ANECHOIC_VALIDATION_ROUNDS" (pure 4)
  if rounds == 0 then throw (IO.userError "ANECHOIC_VALIDATION_ROUNDS must be positive")
  let corpus := (List.range rounds).flatMap (fun round =>
    selections.zipIdx.flatMap (fun (selected, index) => cases selected (seeded seed (round * selections.length + index))))
    ++ missing_templates ++ missing_properties
  let expected := Json.mkObj [("seed", toJson seed), ("rounds", toJson rounds),
    ("template_witnesses", toJson witnesses), ("cases", .arr (corpus.map Case.describe).toArray)]
  if let some output ← IO.getEnv "ANECHOIC_VALIDATION_CORPUS" then
    IO.FS.writeFile output (expected.pretty ++ "\n")
  let mut valid_count := 0
  let mut invalid_count := 0
  let mut uncovered_count := 0
  let mut failures := #[]
  for sample in corpus do
    match sample.expected with
    | .uncovered _ => uncovered_count := uncovered_count + 1
    | .valid =>
      valid_count := valid_count + 1
      if let .error issue := observed sample then
        failures := failures.push s!"{sample.name}: expected valid, got {issue}"
    | .invalid wanted =>
      invalid_count := invalid_count + 1
      match observed sample with
      | .ok _ => failures := failures.push s!"{sample.name}: expected {wanted}, got valid"
      | .error issue =>
        unless issue.startsWith wanted do
          failures := failures.push s!"{sample.name}: expected {wanted}, got {issue}"
  IO.println s!"Generated cases seed {seed}: {valid_count} valid, {invalid_count} invalid, {uncovered_count} uncovered"
  unless failures.isEmpty do
    for failure in failures do IO.println failure
    throw (IO.userError s!"{failures.size} generated validation cases disagreed with their expectations")
  IO.println "PASS generated Model and instance validation cases"

end Anechoic.GeneratedValidation
