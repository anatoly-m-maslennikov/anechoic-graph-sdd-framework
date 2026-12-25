import C214
import ImplementationAnalysis

namespace RealizationConformance

open Anechoic.Programmatic.Endpoint

structure ComponentFolder where
  component : String
  path : List String

structure CodeUnit where
  path : List String
  module_name : String
  qualified_name : String
  line : Nat
  end_line : Nat
  deriving BEq

structure SourceBinding where
  endpoint_id : String
  component : String
  unit : CodeUnit

private def proper_path (path : List String) : Bool :=
  !path.isEmpty && path.all (fun part => !part.isEmpty && part != "." && part != ".." && !part.contains '/')

def owning_component (folders : List ComponentFolder) (path : List String) : Option String := do
  if !proper_path path then none else
    let enclosing := folders.filter (fun folder => proper_path folder.path && folder.path.isPrefixOf path)
    let deepest := enclosing.filter fun folder => enclosing.all (·.path.length ≤ folder.path.length)
    match deepest with
    | [owner] => some owner.component
    | _ => none

def matching_code_unit (folders : List ComponentFolder) (units : List CodeUnit)
    (binding : SourceBinding) : Bool :=
  owning_component folders binding.unit.path == some binding.component &&
    !binding.unit.module_name.trimAscii.isEmpty && !binding.unit.qualified_name.trimAscii.isEmpty &&
    binding.unit.line > 0 && binding.unit.line ≤ binding.unit.end_line &&
    (units.filter (· == binding.unit)).length == 1

def binding_matches (structure_rows : StructureBuilder.Candidate) (folders : List ComponentFolder)
    (units : List CodeUnit) (bindings : List SourceBinding) (binding : SourceBinding) : Bool :=
  match bindings.filter (·.unit == binding.unit) with
  | [bound] => bound.endpoint_id == binding.endpoint_id && bound.component == binding.component &&
    matching_code_unit folders units binding &&
      structure_rows.identities.rows.any fun (id, identity) =>
        id == binding.endpoint_id && identity.kind == .endpoint && identity.parent == some binding.component
  | _ => false

structure BindingSnapshot where
  structure_pin : String
  structure_rows : StructureBuilder.Candidate
  folders : List ComponentFolder
  units : List CodeUnit
  bindings : List SourceBinding

def compare_bound_site (request : ComparisonRequest) (as_is : AsIsCommit)
    (binding_scope : Anechoic.Programmatic.RuntimeScope) (bind_pin : String)
    (snapshot : BindingSnapshot) (binding : SourceBinding) (site : AsIsSite) (line : Nat)
    (resolve : String → String → String → AsIsSite → AccessEvidence) : AccessFinding :=
  let path := match site with | .importSite path _ | .callSite path _ => path
  if path == String.intercalate "/" binding.unit.path && binding.unit.line ≤ line && line ≤ binding.unit.end_line &&
      snapshot.structure_pin == request.basis.formal.structurePin &&
      snapshot.structure_rows.basis.published_model == request.basis.formal.model &&
      !snapshot.structure_pin.isEmpty && admitsComparison as_is binding_scope bind_pin request &&
      binding_matches snapshot.structure_rows snapshot.folders snapshot.units snapshot.bindings binding then
    evaluateAccess resolve request site
  else .unresolved site

end RealizationConformance
