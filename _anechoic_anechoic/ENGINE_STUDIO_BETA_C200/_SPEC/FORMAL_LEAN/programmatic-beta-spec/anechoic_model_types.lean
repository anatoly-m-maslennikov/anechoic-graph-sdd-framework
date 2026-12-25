import Lean
import LAYER_1_LEAN_EDSL_C224.model_declaration_anechoic_lean_edsl_declaration

namespace Anechoic.Programmatic.Endpoint

inductive Shape where
  | text | boolean | u64 | i64 | nullValue | json | atomRevisionRef
  | literal (value : String) | literalBool (value : Bool)
  | enum (values : List String) | range (minimum maximum : Nat)
  | array (item : Shape) | nonemptyArray (item : Shape) | tuple (items : List Shape) | dictionary (value : Shape)
  | record (required optional : List (String × Shape))
  | alternatives (choices : List Shape) | ref (name : String)
  deriving BEq, Repr

def nullable (shape : Shape) : Shape := .alternatives [.nullValue, shape]

def strings : Shape := .array .text

inductive Value where
  | nullValue | text (value : String) | boolean (value : Bool) | integer (value : Int)
  | number (encoded : String) | array (items : List Value) | object (fields : List (String × Value))
  deriving Repr

end Anechoic.Programmatic.Endpoint

namespace Anechoic.Programmatic.Model

open Lean
open Anechoic.Programmatic.Endpoint

structure PrimaryEntityManifest where
  root_properties : List String
  identity : List String

structure PropertyRefinement where
  base_entity : String
  property_path : String
  required_value : String

structure RelationTargetConstraint where
  relation_name : String
  source_entity : String
  target_entities : List String
  targets_per_source : Anechoic.RelationModel.Cardinality

def RelationTargetConstraint.accepts (rule : RelationTargetConstraint) (targets : List String) : Bool :=
  Anechoic.Model.cardinality_allows rule.targets_per_source targets.length && targets.all rule.target_entities.contains

inductive DeclarationKind where
  | node | property | relation
  deriving DecidableEq, Repr

structure Declaration where
  subject : String
  kind : DeclarationKind
  binding : Json

structure RelationBinding where
  name : String
  arguments : Json
  reversed : Bool

structure InstanceCheck where
  entity : String
  name : String
  subject : String
  source : String
  check : List (String × Value) → Bool

structure CompiledModel where
  descriptor_sha256 : String
  fields : List (String × Json)
  declarations : Array Declaration
  relations : Array RelationBinding
  checks : Array InstanceCheck

def CompiledModel.descriptor (model : CompiledModel) : Json :=
  Json.mkObj (model.fields ++ [("bindings", Json.mkObj [
    ("declarations", .arr (model.declarations.map fun row => .arr #[.str row.subject, row.binding])),
    ("endpoints", Json.mkObj (model.relations.toList.map fun row =>
      (row.name, .arr #[row.arguments, .bool row.reversed]))),
    ("checks", .arr (model.checks.map fun row =>
      .arr #[.str row.entity, .str row.name, .str row.subject, .str row.source]))])])

def CompiledModel.declarations_of_kind (model : CompiledModel) (kind : DeclarationKind) :
    Array Declaration :=
  model.declarations.filter (·.kind == kind)

def CompiledModel.check_instance (model : CompiledModel) (entity name : String)
    (fields : List (String × Value)) : Option Bool :=
  (model.checks.find? (fun check => check.entity == entity && check.name == name)).map
    fun check => check.check fields

end Anechoic.Programmatic.Model
