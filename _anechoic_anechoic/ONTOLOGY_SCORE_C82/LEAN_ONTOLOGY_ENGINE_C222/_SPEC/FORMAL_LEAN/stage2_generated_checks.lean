import stage2_validation

open Anechoic.Model.Stage2

private def mix (seed salt : Nat) : Nat :=
  ((seed ^^^ salt) * 6364136223846793005 + 1442695040888963407) % 18446744073709551616

private def render_section (seed : Nat) (name : String) : String :=
  if (name.splitOn " ").contains "Formal" then
    s!"## {name}\n\n~~~lean\n-- ## Hidden {seed}\ndef value_{seed} := {seed}\n~~~\n\n"
  else s!"## {name}\n\nText {seed}\n\n"

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Stage 2 case failed: {name}")

private def check_template (seed : Nat) (template : Template) : IO Nat := do
  let sections := "Summary" :: template.sections
  let shuffled := if seed % 2 == 0 then sections else sections.reverse
  let compose (names : List String) := String.join (names.map (render_section seed))
  let valid := compose shuffled
  let check := content_diagnostics template false canonical_revision_validation
  require (template.id ++ " valid") (check valid).isEmpty
  require (template.id ++ " unknown") (check (valid ++ render_section seed s!"Other {seed}") ==
    [⟨s!"Other {seed}", .warning, "Undeclared section"⟩])
  let mut count := 2
  for name in sections do
    let omitted := compose (shuffled.filter (· != name))
    let expected := if name == "Summary" then
      Diagnostic.mk name .error "Summary is required for the filename"
      else Diagnostic.mk name .warning "Missing section"
    require (template.id ++ " missing " ++ name) (check omitted == [expected])
    require (template.id ++ " duplicate " ++ name) (check (valid ++ render_section seed name) ==
      [⟨name, .warning, "Repeated section"⟩])
    count := count + 2
    if name == "Summary" then
      require (template.id ++ " Draft summary") (content_diagnostics template true
        canonical_revision_validation omitted).isEmpty
      count := count + 1
    if (name.splitOn " ").contains "Formal" then
      let warning := [⟨name, .warning, "Expected exactly one fenced Lean block"⟩]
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

#eval show IO Unit from do
  let seed := (← IO.getRandomBytes 8).foldl (fun value byte => value * 256 + byte.toNat) 0
  let mut count := 0
  for round in [:8] do
    let value := mix seed round
    for template in model_templates ++ project_templates ++ ticket_templates do
      count := count + (← check_template value template)
    count := count + (← check_roots value)
    let body := render_section value "Summary" ++ render_section value "Purpose"
    let policy := {canonical_revision_validation with header := .warning}
    require "Project Config cannot select the Project branch"
      ((revision_diagnostics .project_config .project "component_manifest" policy true false body) ==
        [⟨"Template", .warning, "Template is not admitted in this scope"⟩])
    require "Project Config inherits Workflow Manifest"
      (build_diagnostics .project_config .model "workflow_manifest" true
        (render_section value "Summary" ++ render_section value "Meaning" ++ render_section value "Formal Manifest")).isEmpty
    require "invalid Header blocks canonical revision"
      ((revision_diagnostics .spec .project "component_manifest"
        canonical_revision_validation false false body).head?.any (·.severity == .error))
    let endpoint : EndpointSignature := ⟨s!"EP{value}", "check", [], "Report"⟩
    require "Endpoint with no arguments" (validate_endpoint_signatures [endpoint] [endpoint]).isOk
    require "Endpoint output mismatch" (!(validate_endpoint_signatures [endpoint]
      [{ endpoint with output_type := "Unit" }]).isOk)
    let conflicting := { endpoint with output_type := "Unit" }
    let rejects_duplicate := fun signatures =>
      match validate_endpoint_signatures signatures [endpoint] with
      | .error message => message == "Repeated Endpoint ID in Manifests"
      | .ok _ => false
    require "duplicate Endpoint Manifest IDs with distinct outputs"
      (rejects_duplicate [endpoint, conflicting])
    require "duplicate Endpoint Manifest IDs with identical signatures"
      (rejects_duplicate [endpoint, endpoint])
    let incomplete := { endpoint with output_type := "" }
    require "Endpoint output must be present in both Manifests"
      (!(validate_endpoint_signatures [incomplete] [incomplete]).isOk)
    count := count + 8
  IO.println s!"PASS Stage 2 random validation: {count} cases, seed {seed}"
