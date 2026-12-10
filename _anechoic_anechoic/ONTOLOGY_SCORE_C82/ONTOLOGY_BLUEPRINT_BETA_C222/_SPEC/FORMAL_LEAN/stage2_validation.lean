import stage2_model

namespace Anechoic.Model.Stage2

structure Diagnostic where
  location : String
  severity : Severity
  message : String
  deriving DecidableEq, Repr

structure BodySection where
  heading : String
  text : List String := []
  blocks : List String := []
  deriving Inhabited

private structure Fence where
  marker : Char
  width : Nat
  info : String

private def fence (line : String) : Option Fence := do
  let chars := line.toList
  let indent := chars.takeWhile (· == ' ')
  if indent.length > 3 then none else do
    let rest := chars.drop indent.length
    let marker ← rest.head?
    let width := (rest.takeWhile (· == marker)).length
    if (marker != '`' && marker != '~') || width < 3 then none else
      some ⟨marker, width, (String.ofList (rest.drop width)).trimAscii.toString⟩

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
  let mut opened : Option Fence := none
  for line in body.splitOn "\n" do
    let mark := fence line
    match opened with
    | some active =>
      if mark.any (fun ending =>
          ending.marker == active.marker && ending.width ≥ active.width && ending.info == "") then
        opened := none
    | none =>
      if let some start := mark then
        opened := some start
        current := { current with blocks := start.info :: current.blocks }
      else if let some name := heading line then
        finished := current :: finished
        current := ⟨name, [], []⟩
      else
        current := { current with text := line :: current.text }
  return ((current :: finished).reverse.drop 1, opened.isSome)

private def usable_summary (observed : BodySection) : Bool :=
  observed.text.any (fun line => line.toList.any Char.isAlphanum)

def content_diagnostics (template : Template) (is_draft : Bool)
    (policy : RevisionValidation) (body : String) : List Diagnostic := Id.run do
  let (sections, unterminated) := read_sections body
  let expected := "Summary" :: template.sections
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
    if (name.splitOn " ").contains "Formal" then
      for observed in found do
        unless observed.blocks == ["lean"] do
          issues := ⟨name, policy.content, "Expected exactly one fenced Lean block"⟩ :: issues
  for observed in sections do
    unless expected.contains observed.heading do
      issues := ⟨observed.heading, policy.content, "Undeclared section"⟩ :: issues
  return issues.reverse

def revision_diagnostics (family : AtomFamily) (scope : TemplateScope) (template_id : String)
    (policy : RevisionValidation) (header_valid is_draft : Bool) (body : String) : List Diagnostic :=
  let header_issues :=
    if header_valid then [] else [⟨"Header", policy.header, "Invalid Header"⟩]
  match (templates_for family scope).find? (·.id == template_id) with
  | none => header_issues ++ [⟨"Template", policy.header, "Template is not admitted in this scope"⟩]
  | some template => header_issues ++ content_diagnostics template is_draft policy body

def build_diagnostics (family : AtomFamily) (scope : TemplateScope) (template_id : String)
    (header_valid : Bool) (body : String) : List Diagnostic :=
  (revision_diagnostics family scope template_id canonical_revision_validation
    header_valid false body).map fun issue => { issue with severity := .warning }

def validate_roots (project_name : String) (has_project_model : Bool)
    (roots : List RootDeclaration) : Except String Unit :=
  if project_name.trimAscii.isEmpty then .error "Missing Project name"
  else if roots.isPerm (expected_roots project_name has_project_model) then .ok ()
  else .error s!"Expected {anechoic_model.name} and {project_name} Structure with the declared optional Model"

def validate_endpoint_signatures (declared listed : List EndpointSignature) : Except String Unit := do
  unless (declared.map (·.id)).Nodup do throw "Repeated Endpoint ID in Manifests"
  unless (listed.map (·.id)).Nodup do throw "Repeated Endpoint ID"
  for signature in listed do
    unless signature.id.startsWith "EP" && signature.id != "EP" &&
        ((signature.id.drop 2).toString.toList.all Char.isDigit) do
      throw s!"Invalid Endpoint ID {signature.id}"
    if signature.name.trimAscii.isEmpty || signature.output_type.trimAscii.isEmpty ||
        signature.inputs.any (fun input => input.name.trimAscii.isEmpty || input.type_name.trimAscii.isEmpty) then
      throw s!"Incomplete Endpoint signature: {signature.id}"
    unless declared.contains signature do
      throw s!"Endpoint signature differs from its Manifest: {signature.id}"

end Anechoic.Model.Stage2
