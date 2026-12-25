import stage2_validation

open Anechoic.Model.Stage2
open Anechoic.Model (ticket_atom_parent ticket_asset_parent work_report_template
  analysis_report_template spec_proposal_template ticket_filename_code task_template
  epic_template ticket_issue_parent ticket_filename_code_at question_template bug_template
  problem_template risk_template opportunity_template decision_template project_config_atom_parent
  axiom_template anechoic_project_model declared_package_template FormalLanguage
  atom_role_names role_midfix role_midfixes_are_unique)

#guard (ticket_templates.map fun template => (template.id, template.parent)) ==
  [("task", ticket_atom_parent.source), ("issue", ticket_atom_parent.source),
   ("work_report", ticket_asset_parent.source), ("analysis_report", ticket_asset_parent.source),
   ("spec_proposal", ticket_asset_parent.source)]

#guard ([work_report_template, analysis_report_template, spec_proposal_template].map
  ticket_filename_code) == [some "A", some "A", some "A"]
#guard ticket_filename_code { work_report_template with
  name := "Detailed Work Report", parent := work_report_template.ref } == some "A"
#guard ticket_filename_code task_template == some "T"
#guard ticket_filename_code epic_template == some "T"
#guard [question_template, bug_template, problem_template, opportunity_template, risk_template].all
  (fun template => ticket_filename_code template == some "I")
#guard (ticket_filename_code_at (ticket_issue_parent.source ++ "Other")).isNone
#guard (ticket_filename_code decision_template).isNone
#guard (ticket_templates.map (·.filename_code)) == [some "T", some "I", some "A", some "A", some "A"]
#guard (project_templates ++ model_templates).all (·.filename_code.isNone)
#guard ["Specification", "Project Config", "Task", "Issue", "Asset"].map role_midfix ==
  ["S", "PC", "T", "I", "A"]
#guard role_midfix "Afasdfa ddfdfd adsfdf" == "ADA"
#guard role_midfixes_are_unique ["Afasdfa ddfdfd adsfdf", "Project Config"]
#guard !role_midfixes_are_unique ("project catalog" :: atom_role_names)
#guard !role_midfixes_are_unique ("  " :: atom_role_names)
#guard
  let expected := fun (ids : List String) (flow viewpoint owner : String) =>
    ids.map fun id => (id, some flow, some viewpoint, some owner)
  (model_templates.map fun template => (template.id, template.control_flow,
    template.viewpoint_branch.map (·.root), template.governing_component_id)).isPerm (
    expected ["node_declaration", "relation_declaration", "property_declaration",
      "axis_declaration", "derived_property_declaration", "derived_relation_declaration"] "Declarative" "ONT/CONTINUANT" "C225" ++
    expected ["model_declaration", "constraint_declaration"] "Declarative" "ONT/CONTINUANT" "C226" ++
    expected ["validation_declaration"] "Imperative" "ONT/CONTINUANT" "C224" ++
    expected ["workflow_declaration", "lifecycle_declaration"] "Imperative" "ONT/OCCURRENT" "C226")
#guard (project_templates ++ ticket_templates).all fun template =>
  template.control_flow.isNone && template.governing_component_id.isNone
#guard
  let canonical_and_short := ["ONT/CONTINUANT", "ONT/OCCURRENT", "ONT/CONT", "ONT/OCCU"]
  let declared := match Anechoic.Model.viewpoint_axis.rule with
    | some (.closed_list values) => values
    | _ => []
  canonical_and_short.all declared.contains &&
    ("ONT" :: "DOM/CONT" :: "DOM/OCCU" :: canonical_and_short).all fun viewpoint =>
      Anechoic.Model.spec_viewpoint_admitted .project_config none (some viewpoint)
#guard Anechoic.RelationModel.is_work_report_for.endpoints.any fun pair =>
  pair.source.allowed_types.contains work_report_template.ref.name
#guard Anechoic.RelationModel.has_axis_value.endpoints.any fun pair =>
  pair.source.allowed_types.contains project_config_atom_parent.source
#guard project_templates.any fun template =>
  template.address == axiom_template.ref.name && template.parent == anechoic_project_model.address &&
    template.parent_relation == Anechoic.RelationModel.is_contained_by.name

#guard ["axis_pattern_declaration", "relation_pattern_declaration", "node_pattern_declaration", "property_pattern_declaration"].all fun template =>
  revision_diagnostics .spec .model template (some "ONT") canonical_revision_validation true true "" ==
    [⟨"Template", .error, "Template is not admitted in this scope"⟩] &&
  revision_diagnostics .project_config .model template (some "ONT") canonical_revision_validation true true "" ==
    [⟨"Template", .error, "Template is not admitted in this scope"⟩]
#guard
  let parent_of := fun (child parent : String) =>
    (lookup_template .spec .model child).any fun template =>
      (lookup_template .spec .model parent).any fun ancestor =>
        template.parent == ancestor.address && template.parent_relation == Anechoic.RelationModel.is_narrower_than.name
  parent_of "derived_property_declaration" "property_declaration" &&
    parent_of "derived_relation_declaration" "relation_declaration"
#guard (lookup_template .spec .model "derived_property_declaration").any fun template =>
  template.parent.endsWith "//Property Declaration" && template.sections == ["Meaning", "Formal Declaration"]
#guard (lookup_template .project_config .model "derived_relation_declaration").any fun template =>
  template.parent.endsWith "//Relation Declaration" && template.sections == ["Meaning", "Formal Declaration"]
#guard (lookup_template .spec .project "derived_relation_declaration").isNone
#guard (lookup_template .spec .model "lifecycle_declaration").any fun template =>
  template.sections == ["Meaning", "Formal Declaration"] &&
    template.viewpoint_branch.any (fun branch => branch.admits "ONT/OCCU" && !branch.admits "ONT/CONT")
#guard (lookup_template .spec .project "lifecycle_declaration").isNone

#guard templates_for .project_config .model == templates_for .spec .model
#guard (templates_for .project_config .model).any (·.id == "model_declaration")
#guard revision_diagnostics .project_config .model "project_model_declaration" (some "ONT")
  canonical_revision_validation true true "" == [⟨"Template", .error, "Template is not admitted in this scope"⟩]
#guard (templates_for .spec .project).any (·.id == declared_package_template.token)
#guard revision_diagnostics .spec .project "component_seed_declaration" (some "SWE")
  canonical_revision_validation true true "" == [⟨"Template", .error, "Template is not admitted in this scope"⟩]

private def mix (seed salt : Nat) : Nat :=
  ((seed ^^^ salt) * 6364136223846793005 + 1442695040888963407) % 18446744073709551616

private def render_section (seed : Nat) (name : String) (language : FormalLanguage := .lean) : String :=
  if (name.splitOn " ").contains "Formal" then
    let code := match language with
      | .lean => s!"-- ## Hidden {seed}\ndef value_{seed} := {seed}"
      | .sql => s!"-- ## Hidden {seed}\nCREATE TABLE value_{seed} (id INTEGER);"
      | .json => "{\"type\":\"object\"}"
    s!"## {name}\n\n~~~{language.fence_tag}\n{code}\n~~~\n\n"
  else s!"## {name}\n\nText {seed}\n\n"

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Stage 2 case failed: {name}")

private def check_template (seed : Nat) (template : Template) : IO Nat := do
  let sections := "Summary" :: template.sections
  let shuffled := if seed % 2 == 0 then sections else sections.reverse
  let render := fun name => render_section seed name (template.language_for name)
  let compose (names : List String) := String.join (names.map render)
  let valid := compose shuffled
  let check := content_diagnostics template false canonical_revision_validation
  require (template.id ++ " valid") (check valid).isEmpty
  require (template.id ++ " unknown") (check (valid ++ render s!"Other {seed}") ==
    [⟨s!"Other {seed}", .warning, "Undeclared section"⟩])
  let mut count := 2
  for name in sections do
    let omitted := compose (shuffled.filter (· != name))
    let expected := if name == "Summary" then
      Diagnostic.mk name .error "Summary is required for the filename"
      else Diagnostic.mk name .warning "Missing section"
    let remaining := template.sections.filter (· != name)
    let admitted_alternate := name != "Summary" && template.section_alternatives.contains remaining
    require (template.id ++ " missing " ++ name)
      (check omitted == (if admitted_alternate then [] else [expected]))
    require (template.id ++ " duplicate " ++ name) (check (valid ++ render name) ==
      [⟨name, .warning, "Repeated section"⟩])
    count := count + 2
    if name == "Summary" then
      require (template.id ++ " Draft summary") (content_diagnostics template true
        canonical_revision_validation omitted).isEmpty
      count := count + 1
    if (name.splitOn " ").contains "Formal" then
      let warning := [⟨name, .warning, s!"Expected exactly one fenced {(template.language_for name).display_name} block"⟩]
      let formal_body := omitted ++ s!"## {name}\n\n"
      require (template.id ++ " no block " ++ name) (check formal_body == warning)
      require (template.id ++ " two blocks " ++ name)
        (check (formal_body ++ "~~~lean\ndef a := 1\n~~~\n~~~lean\ndef b := 2\n~~~\n") == warning)
      require (template.id ++ " wrong block language " ++ name)
        (check (formal_body ++ "~~~python\na = 1\n~~~\n") == warning)
      count := count + 3
  return count

private def check_roots (seed : Nat) : IO Nat := do
  let project := s!"Project {seed}"
  let canonical := RootDeclaration.mk .canonical_model "Anechoic Canonical Model"
  let structure_root := RootDeclaration.mk .project_structure (project ++ " Structure")
  let project_model := RootDeclaration.mk .project_model (project ++ " Model")
  let required := [structure_root, canonical]
  let all := project_model :: required
  require "two roots" (validate_roots project false required).isOk
  require "three roots" (validate_roots project true all).isOk
  require "undeclared third root" (!(validate_roots project false all).isOk)
  require "missing declared optional root" (!(validate_roots project true required).isOk)
  require "missing Structure root" (!(validate_roots project false [canonical]).isOk)
  require "extra root" (!(validate_roots project true (canonical :: all)).isOk)
  require "wrong project root name" (!(validate_roots "Another" true all).isOk)
  require "wrong canonical root name"
    (!(validate_roots project false [{canonical with name := "Other Model"}, structure_root]).isOk)
  return 8

private def check_viewpoint_branches (seed : Nat) : IO Unit := do
  let continuant := ["ONT/CONTINUANT", "ONT/CONT", "DOM/CONT", "SPEC//DES//DOM//CONTINUANT"]
  let occurrent := ["ONT/OCCURRENT", "ONT/OCCU", "DOM/OCCU", "SPEC//DES//DOM//OCCURRENT"]
  let cases := [
    (.project, "component_declaration", ["SWE", "SPEC//SWE//QA", "SWE/SWD/SWA"], ["ONT/CONT", "SWE/Unknown", "SWEX"]),
    (.project, "declared_package", ["SWE/DevOps", "SWE/SWD/Internal API/IPC"], ["DOM/OCCU", "SWE///QA"]),
    (.project, "table_ddl", ["SWE", "SWE/SWD"], ["ONT", "SPEC"]),
    (.project, "view_ddl", ["SWE", "SWE/SWD"], ["ONT", "SPEC"]),
    (.project, "materialized_view_ddl", ["SWE", "SWE/SWD"], ["ONT", "SPEC"]),
    (.project, "project_declaration", ["SWE", "SWE/SWD"], ["ONT", "SPEC"])] ++
    ("declaration" :: model_templates.map (·.id)).map fun id =>
      let (accepted, opposite) := if ["workflow_declaration", "lifecycle_declaration"].contains id then
        (occurrent, continuant) else (continuant, occurrent)
      (.model, id, accepted, opposite ++ ["ONT", "DOM", "SPEC//DES//DOM", "SWE", "ONT/Unknown", "DOMX/CONT"])
  for (scope, id, accepted, refused) in cases do
    let some template := lookup_template .spec scope id
      | throw (IO.userError s!"Missing Template {id}")
    let body := String.join (("Summary" :: template.sections).map (fun name => render_section seed name (template.language_for name)))
    for family in (if scope == .model then [.spec, .project_config] else [.spec]) do
      let location := if family == .project_config then "Header.Directive.Project Config.Viewpoint"
        else "Header.Directive.Specification.Viewpoint"
      for viewpoint in accepted do
        require s!"{family.marker} {id} admits {viewpoint}"
          ((revision_diagnostics family scope id (some viewpoint) canonical_revision_validation true false body).isEmpty)
      for viewpoint in none :: refused.map some do
        let issues := revision_diagnostics family scope id viewpoint canonical_revision_validation true false body
        require s!"{family.marker} {id} refuses {viewpoint}"
          (issues.map (fun issue => (issue.location, issue.severity)) == [(location, .error)])

private def check_fences (seed : Nat) : IO Nat := do
  let some template := (templates_for .spec .project).find? (·.id == "decision")
    | throw (IO.userError "Missing Decision Template")
  let body := String.join (["Summary", "Decision", "Details"].map (fun name => render_section seed name))
  let heading := s!"Other {seed}"
  let check := content_diagnostics template false canonical_revision_validation
  let hidden := s!"## {heading}\n"
  require "valid backtick fence hides its example heading"
    ((check (body ++ "```text\n" ++ hidden ++ "```\n")).isEmpty)
  require "tilde fence can contain backticks in its info string"
    ((check (body ++ "~~~text `annotation`\n" ++ hidden ++ "~~~\n")).isEmpty)
  require "invalid backtick fence cannot hide an undeclared heading"
    ((check (body ++ "```text `annotation`\n" ++ hidden ++ "```\n")).contains
      ⟨heading, .warning, "Undeclared section"⟩)
  let formal_body := "## Summary\nSample\n\n## Meaning\n\n```lean\ndef example_value := 0\n```\n" ++
    "## Formal Declaration\n\n  ~~~~lean\n  def value := 1\n  ~~~~~\n"
  require "body validation admits a Lean example outside the formal section"
    (build_diagnostics .spec .model "node_declaration" (some "ONT/CONT") true formal_body).isEmpty
  require "source extraction uses only the formal section and removes fence indentation"
    (match formal_lean_source formal_body "Formal Declaration" with
     | .ok code => code == "def value := 1\n"
     | .error _ => false)
  return 5

#eval show IO Unit from do
  let seed := (← IO.getRandomBytes 8).foldl (fun value byte => value * 256 + byte.toNat) 0
  check_viewpoint_branches seed
  let mut count := 0
  for round in [:8] do
    let value := mix seed round
    for template in template_catalog do
      count := count + (← check_template value template)
    count := count + (← check_roots value)
    count := count + (← check_fences value)
    let body := render_section value "Summary" ++ render_section value "Purpose"
    let policy := {canonical_revision_validation with header := .warning}
    require "Project Config cannot select the Project branch"
      ((revision_diagnostics .project_config .project "component_declaration" (some "SWE") policy true false body) ==
        [⟨"Template", .warning, "Template is not admitted in this scope"⟩])
    require "Project Config inherits Workflow Declaration"
      (build_diagnostics .project_config .model "workflow_declaration" (some "ONT/OCCU") true
        (render_section value "Summary" ++ render_section value "Meaning" ++ render_section value "Formal Declaration")).isEmpty
    require "invalid Header blocks canonical revision"
      ((revision_diagnostics .spec .project "component_declaration" (some "SWE")
        canonical_revision_validation false false body).head?.any (·.severity == .error))
    let endpoint : EndpointSignature := ⟨s!"EP{value}", "check", [], "Report"⟩
    require "Endpoint with no arguments" (validate_endpoint_signatures [endpoint] [endpoint]).isOk
    require "Endpoint output mismatch" (!(validate_endpoint_signatures [endpoint]
      [{ endpoint with output_type := "Unit" }]).isOk)
    let conflicting := { endpoint with output_type := "Unit" }
    let rejects_duplicate := fun signatures =>
      match validate_endpoint_signatures signatures [endpoint] with
      | .error message => message == "Repeated Endpoint ID in Declarations"
      | .ok _ => false
    require "duplicate Declared Package Declaration IDs with distinct outputs"
      (rejects_duplicate [endpoint, conflicting])
    require "duplicate Declared Package Declaration IDs with identical signatures"
      (rejects_duplicate [endpoint, endpoint])
    let incomplete := { endpoint with output_type := "" }
    require "Endpoint output must be present in both Declarations"
      (!(validate_endpoint_signatures [incomplete] [incomplete]).isOk)
    count := count + 8
  IO.println s!"PASS Stage 2 random validation: {count} cases, seed {seed}"
