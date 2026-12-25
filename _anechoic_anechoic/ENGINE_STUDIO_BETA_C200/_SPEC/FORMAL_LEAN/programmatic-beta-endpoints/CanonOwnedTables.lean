namespace Anechoic.Programmatic.Endpoint.CanonOwnedTables

inductive Builder where
  | model | structure | formalSpec
  deriving DecidableEq, Repr

def Builder.componentId : Builder → String
  | .model => "C213"
  | .structure => "C214"
  | .formalSpec => "C215"

def Builder.output : Builder → List String
  | .model => ["canon.mrt_model", "canon.mrt_resolved_templates"]
  | .structure => ["canon.mrt_project", "canon.mrt_components", "canon.mrt_endpoints"]
  | .formalSpec => ["canon.mrt_formal_spec"]

def Builder.prefix : Builder → String
  | .model => "canon.ops_model_"
  | .structure => "canon.ops_structure_"
  | .formalSpec => "canon.ops_formal_spec_"

def Builder.applied (builder : Builder) : String := builder.prefix ++ "applied"
def Builder.attempts (builder : Builder) : String := builder.prefix ++ "attempts"
def Builder.issues (builder : Builder) : String := builder.prefix ++ "compile_issues"

def Builder.publication (builder : Builder) : List String := builder.output ++ [builder.applied]
def Builder.tables (builder : Builder) : List String := builder.publication ++ [builder.attempts, builder.issues]

def builders : List Builder := [.model, .structure, .formalSpec]

def runtimeReads : List String := "atom_processor.mrt_current_hashes" :: builders.map Builder.applied

def ownerOf (table : String) : Option Builder := builders.find? fun builder => builder.tables.contains table

inductive Mutation where
  | create | alter | write
  deriving DecidableEq

/-- This checks declared targets against the issuer's authenticated component.
    It does not parse SQL or issue a grant. -/
def admitsTargets (issuedComponent : String) (_operation : Mutation) (targets : List String) : Bool :=
  !targets.isEmpty && targets.all fun table => (ownerOf table).any (·.componentId == issuedComponent)

end Anechoic.Programmatic.Endpoint.CanonOwnedTables
