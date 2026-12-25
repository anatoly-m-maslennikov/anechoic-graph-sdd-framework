import stage2_model

namespace Anechoic.Model.Stage2

structure Diagnostic where
  location : String
  severity : Severity
  message : String
  deriving DecidableEq, Repr

structure BodyCodeBlock where
  info : String
  first_line : Nat
  end_line : Nat
  indent : Nat

structure BodySection where
  heading : String
  text : List String := []
  blocks : List BodyCodeBlock := []
  deriving Inhabited

private structure Fence where
  marker : Char
  width : Nat
  info : String
  indent : Nat

private def fence (line : String) : Option Fence := do
  let chars := line.toList
  let indent := chars.takeWhile (· == ' ')
  if indent.length > 3 then none else do
    let rest := chars.drop indent.length
    let marker ← rest.head?
    let width := (rest.takeWhile (· == marker)).length
    let info := (String.ofList (rest.drop width)).trimAscii.toString
    if (marker != '`' && marker != '~') || width < 3 ||
        (marker == '`' && info.contains '`') then none
    else some ⟨marker, width, info, indent.length⟩

private def heading (line : String) : Option String :=
  let indent := line.toList.takeWhile (· == ' ')
  let rest := String.ofList (line.toList.drop indent.length)
  if indent.length ≤ 3 && (rest == "##" || rest.startsWith "## " || rest.startsWith "##\t") then
    let label := (rest.drop 2).toString.trimAscii.toString
    let without_hashes := String.ofList ((label.toList.reverse.dropWhile (· == '#')).reverse)
    some (if without_hashes.endsWith " " || without_hashes.endsWith "\t" then
      without_hashes.trimAscii.toString else label)
  else none

private def read_sections (body : String) : List BodySection × Bool := Id.run do
  let mut finished := []
  let mut current : BodySection := ⟨"", [], []⟩
  let mut opened : Option (Fence × Nat) := none
  let lines := body.splitOn "\n"
  for (line, index) in lines.zipIdx do
    let mark := fence line
    match opened with
    | some (active, first_line) =>
      if mark.any (fun ending =>
          ending.marker == active.marker && ending.width ≥ active.width && ending.info == "") then
        opened := none
        current := { current with blocks :=
          ⟨active.info, first_line, index, active.indent⟩ :: current.blocks }
    | none =>
      if let some start := mark then
        opened := some (start, index + 1)
      else if let some name := heading line then
        finished := current :: finished
        current := ⟨name, [], []⟩
      else
        current := { current with text := line :: current.text }
  if let some (active, first_line) := opened then
    current := { current with blocks :=
      ⟨active.info, first_line, lines.length, active.indent⟩ :: current.blocks }
  return ((current :: finished).reverse, opened.isSome)

def has_formal_manifest_section (body : String) : Bool :=
  (read_sections body).1.any (·.heading == "Formal Declaration")

def formal_lean_source (body section_heading : String) : Except String String := do
  let (sections, unterminated) := read_sections body
  if unterminated then throw "Unterminated code fence"
  let [observed] := sections.filter (·.heading == section_heading)
    | throw s!"Expected one {section_heading} section"
  let [block] := observed.blocks
    | throw s!"Expected one code block in {section_heading}"
  unless block.info == "lean" do throw s!"Expected a Lean block in {section_heading}"
  let lines := ((body.splitOn "\n").drop block.first_line).take (block.end_line - block.first_line)
  pure (String.join (lines.map fun line =>
    let chars := line.toList
    let spaces := (chars.takeWhile (· == ' ')).length
    String.ofList (chars.drop (min spaces block.indent)) ++ "\n"))

def model_declaration_source (body : String) : Except String String := do
  let headings := (read_sections body).1.map (·.heading)
  let [selected] := headings.filter (fun name => ["Formal Declaration", "Formal Manifest"].contains name)
    | throw "Expected one Formal Declaration section"
  formal_lean_source body selected

private def layout_for_carrier (template : Template) (id : String) : Template :=
  if template.legacy_id == some id || id == "manifest" && template.id == "model_declaration" then
    let legacy := fun (headings : List String) => headings.filterMap fun heading =>
      match heading with
      | "Formal Access" => none
      | "Formal Declaration" => some "Formal Manifest"
      | _ => some heading
    { template with
      sections := legacy template.sections
      section_alternatives := template.section_alternatives.map legacy }
  else template

private def usable_summary (observed : BodySection) : Bool :=
  observed.text.any summary_supplies_filename

def content_diagnostics (template : Template) (is_draft : Bool)
    (policy : RevisionValidation) (body : String) : List Diagnostic := Id.run do
  let (sections, unterminated) := read_sections body
  let observed_headings := (sections.drop 1).map (·.heading) |>.filter (· != "Summary")
  let alternate := template.section_alternatives.find? fun headings =>
    observed_headings.all headings.contains && headings.all observed_headings.contains
  let expected := "Summary" :: alternate.getD template.sections
  let language := template.formal_language
  let address := some ⟨template.address⟩
  let endpoint := template_in_branch address declared_package_template.ref &&
    !template_in_branch address declared_schema_template.ref
  let mut issues := []
  if unterminated then
    issues := [⟨"Content", policy.content, "Unterminated code fence"⟩]
  for name in expected do
    let found := sections.filter (·.heading == name)
    if name == "Summary" && !is_draft && !(found.any usable_summary) then
      issues := ⟨name, policy.missing_summary, "Summary is required for the filename"⟩ :: issues
    else if found.isEmpty && name != "Summary" then
      issues := ⟨name, policy.content, "Missing section"⟩ :: issues
    if found.length > 1 then
      issues := ⟨name, policy.content, "Repeated section"⟩ :: issues
    if alternate.isSome && expected.contains "Claim" && name == "Details" || name == "Claim" then
      for observed in found do
        if !observed.blocks.isEmpty || !observed.text.any (fun line => !line.trimAscii.isEmpty) then
          issues := ⟨name, policy.content, "Expected nonempty prose"⟩ :: issues
    if name.startsWith "Formal " then
      let language := template.language_for name
      for observed in found do
        if observed.blocks.map (·.info) != [language.fence_tag] then
          issues := ⟨name, policy.content, s!"Expected exactly one fenced {language.display_name} block"⟩ :: issues
        else if name == "Formal Claim" && found.length == 1 && (observed.text.any (fun line => !line.trimAscii.isEmpty) ||
            !(formal_lean_source body name).toOption.any (fun code => !code.trimAscii.isEmpty)) then
          issues := ⟨name, policy.content, "Expected a nonempty Lean block only"⟩ :: issues
  for observed in sections.drop 1 do
    unless expected.contains observed.heading do
      issues := ⟨observed.heading, policy.content, "Undeclared section"⟩ :: issues
  for observed in sections do
    if endpoint && !observed.heading.startsWith "Formal " &&
        observed.blocks.any (fun block => block.info != language.fence_tag) then
      let location := if observed.heading.isEmpty then "Content" else observed.heading
      issues := ⟨location, policy.content, s!"Expected {language.display_name} in every code fence"⟩ :: issues
  return issues.reverse

def revision_diagnostics (family : AtomFamily) (scope : TemplateScope) (template_id : String)
    (viewpoint : Option String) (policy : RevisionValidation)
    (header_valid is_draft : Bool) (body : String) (additions : List AtomTemplate := []) : List Diagnostic :=
  let header_issues :=
    if header_valid then [] else [⟨"Header", policy.header, "Invalid Header"⟩]
  match lookup_template family scope template_id additions with
  | none => header_issues ++ [⟨"Template", policy.header, "Template is not admitted in this scope"⟩]
  | some template =>
    let viewpoint_path := String.intercalate "." (atom_context_viewpoint family).ref.path
    let viewpoint_issues := template.viewpoint_branch.toList.filterMap fun branch =>
      if viewpoint.any branch.admits then none
      else some ⟨viewpoint_path, policy.header, s!"Expected a Viewpoint in the {branch.root} branch"⟩
    header_issues ++ viewpoint_issues ++ content_diagnostics (layout_for_carrier template template_id) is_draft policy body

def build_diagnostics (family : AtomFamily) (scope : TemplateScope) (template_id : String)
    (viewpoint : Option String) (header_valid : Bool) (body : String) : List Diagnostic :=
  (revision_diagnostics family scope template_id viewpoint canonical_revision_validation
    header_valid false body).map fun issue => { issue with severity := .warning }

def validate_roots (project_name : String) (has_project_model : Bool)
    (roots : List RootDeclaration) : Except String Unit :=
  if project_name.trimAscii.isEmpty then .error "Missing Project name"
  else if roots.isPerm (expected_roots project_name has_project_model) then .ok ()
  else .error s!"Expected {anechoic_model.name} and {project_name} Structure with the declared optional Model"

def validate_endpoint_signatures (declared listed : List EndpointSignature) : Except String Unit := do
  unless (declared.map (·.id)).Nodup do throw "Repeated Endpoint ID in Declarations"
  unless (listed.map (·.id)).Nodup do throw "Repeated Endpoint ID"
  for signature in listed do
    unless signature.id.startsWith "EP" && signature.id != "EP" &&
        ((signature.id.drop 2).toString.toList.all Char.isDigit) do
      throw s!"Invalid Endpoint ID {signature.id}"
    if signature.name.trimAscii.isEmpty || signature.output_type.trimAscii.isEmpty ||
        signature.inputs.any (fun input => input.name.trimAscii.isEmpty || input.type_name.trimAscii.isEmpty) then
      throw s!"Incomplete Endpoint signature: {signature.id}"
    unless declared.contains signature do
      throw s!"Endpoint signature differs from its Declaration: {signature.id}"

end Anechoic.Model.Stage2
