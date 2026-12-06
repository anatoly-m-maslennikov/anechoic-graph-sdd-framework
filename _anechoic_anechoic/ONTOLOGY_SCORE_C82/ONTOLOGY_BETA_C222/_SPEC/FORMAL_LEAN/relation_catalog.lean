import Lean

namespace Anechoic.RelationModel

inductive Authority where
  | ssot | derived
  deriving DecidableEq, Repr

inductive EndpointLevel where
  | model_entities | instances | model_entities_or_instances
  deriving DecidableEq, Repr

structure Endpoint where
  level : EndpointLevel
  allowed_types : List String := []
  reference_form : Option String := none
  deriving DecidableEq, Repr

structure EndpointPair where
  source : Endpoint
  target : Endpoint
  deriving DecidableEq, Repr

structure Cardinality where
  minimum : Nat
  maximum : Option Nat
  deriving DecidableEq, Repr

inductive EndpointSide where
  | source | target
  deriving DecidableEq, Repr

def EndpointSide.reverse : EndpointSide → EndpointSide
  | .source => .target
  | .target => .source

structure EndpointConstraint where
  side : EndpointSide
  applies_to : Option String := none
  allowed_other_types : Option (List String) := none
  other_count : Option Cardinality := none
  deriving DecidableEq, Repr

abbrev RelationFacts := String → String → String → Prop

inductive RelationDefinition where
  | ssot
  | from_evidence (governing_spec : String)
  | transitive_closure_of (relation : String)
  | derived (holds : RelationFacts → String → String → Prop)

inductive NotationContext where
  | canonical | concern_path
  deriving DecidableEq, Repr

inductive NotationOperandOrder where
  | source_then_target | target_then_source
  deriving DecidableEq, Repr

structure ShortNotation where
  context : NotationContext
  symbol : String
  operand_order : NotationOperandOrder
  deriving DecidableEq, Repr

def ShortNotation.endpoints (entry : ShortNotation) (left right : α) : α × α :=
  match entry.operand_order with
  | .source_then_target => (left, right)
  | .target_then_source => (right, left)

structure Relation where
  name : String
  endpoints : List EndpointPair
  definition : RelationDefinition
  acyclic : Bool := false
  endpoint_constraints : List EndpointConstraint := []
  forbidden_status_pairs : List (String × String) := []
  short_notations : List ShortNotation := []
  axes : List (String × String) := []

def Relation.authority (relation : Relation) : Authority :=
  match relation.definition with
  | .ssot => .ssot
  | _ => .derived

structure IsCounterpartOf where
  source : Relation
  target : Relation
  source_is_derived : source.authority = .derived

def counterpart_relation (name : String) (original : Relation)
    (axes : List (String × String) := original.axes)
    (short_notations : List ShortNotation := []) : IsCounterpartOf where
  source := {
    name := name
    endpoints := original.endpoints.map (fun pair => ⟨pair.target, pair.source⟩)
    definition := .derived (fun facts source target => facts original.name target source)
    acyclic := original.acyclic
    endpoint_constraints := original.endpoint_constraints.map
      (fun rule => { rule with side := rule.side.reverse })
    forbidden_status_pairs := original.forbidden_status_pairs.map
      (fun (source, target) => (target, source))
    short_notations := short_notations
    axes := axes
  }
  target := original
  source_is_derived := rfl


-- CONTAINS_RECURSIVELY
def contains_recursively : Relation where
  name := "CONTAINS_RECURSIVELY"
  endpoints := [
    { source := { level := .model_entities_or_instances }
      target := { level := .model_entities_or_instances } }
  ]
  definition := .transitive_closure_of "CONTAINS"

-- IS_RECURSIVELY_CONTAINED_BY
def is_recursively_contained_by := counterpart_relation "IS_RECURSIVELY_CONTAINED_BY" contains_recursively

-- IS_DERIVED_FROM
def is_derived_from : Relation where
  name := "IS_DERIVED_FROM"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//Derived"] }
      target := { level := .instances, allowed_types := ["Carrier"], reference_form := some "exact_source_content_version" } }
  ]
  definition := .from_evidence "AN-S-2680"

-- IS_SOURCE_FOR
def is_source_for := counterpart_relation "IS_SOURCE_FOR" is_derived_from

-- CARRIES_SSOT_FOR
def carries_ssot_for : Relation where
  name := "CARRIES_SSOT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Carrier"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], reference_form := some "exact_atom_revision" } },
    { source := { level := .instances, allowed_types := ["Carrier"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Asset", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Family", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Recorded//Event Record", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module", "Graph/Node//Artifact//SSOT//Realization/Structure/Package", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Prompt", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit"] } }
  ]
  definition := .ssot
  endpoint_constraints := [
    { side := .target, other_count := some ⟨1, some 1⟩ }
  ]

-- HAS_SSOT_CARRIER
def has_ssot_carrier := counterpart_relation "HAS_SSOT_CARRIER" carries_ssot_for

-- IS_PROPERTY_OF
def is_property_of : Relation where
  name := "IS_PROPERTY_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Node", "Property"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, other_count := some ⟨0, some 1⟩ }
  ]
  short_notations := [⟨.canonical, ".", .target_then_source⟩]

-- HAS_PROPERTY
def has_property := counterpart_relation "HAS_PROPERTY" is_property_of

-- IS_NARROWER_THAN
def is_narrower_than : Relation where
  name := "IS_NARROWER_THAN"
  endpoints := [
    { source := { level := .model_entities }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  acyclic := true
  short_notations := [⟨.canonical, "<//", .source_then_target⟩]

-- HAS_NARROWER
def has_narrower := counterpart_relation "HAS_NARROWER" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])

-- IS_INSTANCE_OF
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]

-- HAS_INSTANCE
def has_instance := counterpart_relation "HAS_INSTANCE" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])

-- HAS_AXIS_VALUE
def has_axis_value : Relation where
  name := "HAS_AXIS_VALUE"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Actor", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//project_config", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis//Temporality/Continuant"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis//Temporality/Occurrent"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT"] } }
  ]
  definition := .ssot
  short_notations := [⟨.concern_path, ">|", .source_then_target⟩]
  axes := [("Functional", "no"), ("Transitive", "no")]

-- IS_AXIS_VALUE_FOR
def is_axis_value_for := counterpart_relation "IS_AXIS_VALUE_FOR" has_axis_value (axes := [("Functional", "no"), ("Transitive", "no")])
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])

-- IS_CONTAINED_BY
def is_contained_by : Relation where
  name := "IS_CONTAINED_BY"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Graph", "Carrier"] }
      target := { level := .model_entities, allowed_types := ["Model"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node", "Graph/Relation", "Graph/eDSL", "Graph/Axis", "Graph/Lens"] }
      target := { level := .model_entities, allowed_types := ["Graph"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Filesystem", "Carrier/Database"] }
      target := { level := .model_entities, allowed_types := ["Carrier"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Filesystem/Folder", "Carrier/Filesystem/File"] }
      target := { level := .model_entities, allowed_types := ["Carrier/Filesystem"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Database/Database Record"] }
      target := { level := .model_entities, allowed_types := ["Carrier/Database"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis//Temporality/Continuant", "Graph/Axis//Temporality/Occurrent"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis//Temporality"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts", "Graph/Node//Artifact//SSOT//Prescribed/Structure"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Family", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Companion Container"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts", "Graph/Node//Artifact//SSOT//Realization/Structure"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Asset", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Prompt"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/eDSL/Classes", "Graph/eDSL/Functions"] }
      target := { level := .model_entities, allowed_types := ["Graph/eDSL"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/eDSL/Classes/Format", "Graph/eDSL/Classes/Cardinality"] }
      target := { level := .model_entities, allowed_types := ["Graph/eDSL/Classes"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] } },
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Graph"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Seed Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec", other_count := some ⟨0, some 0⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Entry Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ }
  ]

-- CONTAINS
def contains := counterpart_relation "CONTAINS" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])

-- IS_BLOCKED_BY
def is_blocked_by : Relation where
  name := "IS_BLOCKED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Task"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Task"], reference_form := some "base_atom_id" } }
  ]
  definition := .ssot
  acyclic := true

-- BLOCKS
def blocks := counterpart_relation "BLOCKS" is_blocked_by

-- IS_WORK_REPORT_FOR
def is_work_report_for : Relation where
  name := "IS_WORK_REPORT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Work Report"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Task"], reference_form := some "base_atom_id" } }
  ]
  definition := .ssot
  endpoint_constraints := [
    { side := .source, other_count := some ⟨1, some 1⟩ }
  ]

-- HAS_WORK_REPORT
def has_work_report := counterpart_relation "HAS_WORK_REPORT" is_work_report_for

-- IS_CHILD_OF
def is_child_of : Relation where
  name := "IS_CHILD_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec", other_count := some ⟨0, some 0⟩ }
  ]

-- IS_PARENT_FOR
def is_parent_for := counterpart_relation "IS_PARENT_FOR" is_child_of

-- IS_REPLACEMENT_FOR
def is_replacement_for : Relation where
  name := "IS_REPLACEMENT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] } }
  ]
  definition := .ssot
  forbidden_status_pairs := [("active", "active")]

-- IS_REPLACED_BY
def is_replaced_by := counterpart_relation "IS_REPLACED_BY" is_replacement_for

-- SERVES
def serves : Relation where
  name := "SERVES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal"] } }
  ]
  definition := .ssot

-- IS_SERVED_BY
def is_served_by := counterpart_relation "IS_SERVED_BY" serves

-- CONTRIBUTES_TO
def contributes_to : Relation where
  name := "CONTRIBUTES_TO"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] } }
  ]
  definition := .ssot

-- HAS_CONTRIBUTION
def has_contribution := counterpart_relation "HAS_CONTRIBUTION" contributes_to

-- IS_SOLUTION_FOR
def is_solution_for : Relation where
  name := "IS_SOLUTION_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract"] } }
  ]
  definition := .ssot

-- HAS_SOLUTION
def has_solution := counterpart_relation "HAS_SOLUTION" is_solution_for

-- ANSWERS
def answers : Relation where
  name := "ANSWERS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Solution"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Manifest"] } }
  ]
  definition := .ssot

-- IS_ANSWERED_BY
def is_answered_by := counterpart_relation "IS_ANSWERED_BY" answers

-- HAS_REALIZATION
def has_realization : Relation where
  name := "HAS_REALIZATION"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } }
  ]
  definition := .ssot

-- IS_REALIZATION_OF
def is_realization_of := counterpart_relation "IS_REALIZATION_OF" has_realization

-- IMPORTS
def imports : Relation where
  name := "IMPORTS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4861"

-- IS_IMPORTED_BY
def is_imported_by := counterpart_relation "IS_IMPORTED_BY" imports

-- IS_SIBLING_OF
def is_sibling_of : Relation where
  name := "IS_SIBLING_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4865"

-- IS_UPSTREAM_LAYER_FOR
def is_upstream_layer_for : Relation where
  name := "IS_UPSTREAM_LAYER_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4866"

-- IS_DOWNSTREAM_LAYER_FOR
def is_downstream_layer_for := counterpart_relation "IS_DOWNSTREAM_LAYER_FOR" is_upstream_layer_for

-- CALLS_API_OF
def calls_api_of : Relation where
  name := "CALLS_API_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4868"

-- HAS_API_CALLER
def has_api_caller := counterpart_relation "HAS_API_CALLER" calls_api_of

-- STARTS_PROCESS_OF
def starts_process_of : Relation where
  name := "STARTS_PROCESS_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4870"

-- HAS_PROCESS_STARTED_BY
def has_process_started_by := counterpart_relation "HAS_PROCESS_STARTED_BY" starts_process_of

-- READS_STATE_OWNED_BY
def reads_state_owned_by : Relation where
  name := "READS_STATE_OWNED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4872"

-- HAS_STATE_READER
def has_state_reader := counterpart_relation "HAS_STATE_READER" reads_state_owned_by

-- WRITES_STATE_OWNED_BY
def writes_state_owned_by : Relation where
  name := "WRITES_STATE_OWNED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4874"

-- HAS_STATE_WRITER
def has_state_writer := counterpart_relation "HAS_STATE_WRITER" writes_state_owned_by

-- PUBLISHES_EVENTS_CONSUMED_BY
def publishes_events_consumed_by : Relation where
  name := "PUBLISHES_EVENTS_CONSUMED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4876"

-- CONSUMES_EVENTS_PUBLISHED_BY
def consumes_events_published_by := counterpart_relation "CONSUMES_EVENTS_PUBLISHED_BY" publishes_events_consumed_by

-- APPLIES
def applies : Relation where
  name := "APPLIES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom"] } }
  ]
  definition := .ssot

-- IS_APPLIED_BY
def is_applied_by := counterpart_relation "IS_APPLIED_BY" applies

-- IS_COUNTERPART_OF
def is_counterpart_of : Relation where
  name := "IS_COUNTERPART_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Derived Relation"] }
      target := { level := .model_entities, allowed_types := ["Relation"] } }
  ]
  definition := .ssot

example : blocks.source.name = "BLOCKS" ∧ blocks.target.name = "IS_BLOCKED_BY" := ⟨rfl, rfl⟩

example : blocks.source.endpoints =
    is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts "IS_BLOCKED_BY" target source := Iff.rfl

example : is_recursively_contained_by.source.authority = .derived ∧
    is_recursively_contained_by.target.authority = .derived := ⟨rfl, rfl⟩

example : is_property_of.endpoints = [
    ⟨{level := .model_entities, allowed_types := ["Property"]},
      {level := .model_entities, allowed_types := ["Node", "Property"]}⟩] := rfl

example : is_property_of.endpoint_constraints =
    [{side := .source, other_count := some ⟨0, some 1⟩}] := rfl

#guard is_contained_by.endpoint_constraints.any fun rule =>
  rule.side == .source && rule.applies_to ==
    some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom" &&
    rule.other_count == some ⟨1, some 1⟩

example : contains.source.endpoint_constraints =
    is_contained_by.endpoint_constraints.map
      (fun rule => {rule with side := rule.side.reverse}) := rfl

#guard is_child_of.endpoints.length == 2

example : has_ssot_carrier.source.endpoint_constraints =
    [{side := .source, other_count := some ⟨1, some 1⟩}] := rfl

example : is_counterpart_of.authority = .ssot := rfl

example : is_counterpart_of.endpoints =
    [{source := {level := .model_entities, allowed_types := ["Derived Relation"]},
      target := {level := .model_entities, allowed_types := ["Relation"]}}] := rfl

example : contains.source.short_notations =
    [⟨.canonical, "/", .source_then_target⟩] := rfl

example : has_narrower.source.short_notations =
    [⟨.canonical, "//", .source_then_target⟩] := rfl

example : is_narrower_than.short_notations =
    [⟨.canonical, "<//", .source_then_target⟩] := rfl

example : is_property_of.short_notations =
    [⟨.canonical, ".", .target_then_source⟩] := rfl

example : is_property_of.authority = .ssot := rfl

example : is_contained_by.short_notations = [] := rfl
example : is_instance_of.short_notations =
    [⟨.canonical, "<$", .source_then_target⟩] := rfl

example : has_instance.source.short_notations =
    [⟨.canonical, "$", .source_then_target⟩] := rfl
example : has_property.source.short_notations = [] := rfl

example : has_axis_value.short_notations =
    [⟨.concern_path, ">|", .source_then_target⟩] := rfl

example : is_axis_value_for.source.short_notations =
    [⟨.concern_path, "|<", .source_then_target⟩] := rfl

example : is_counterpart_of.short_notations = [] := rfl

example : (ShortNotation.mk .canonical "." .target_then_source).endpoints "x" "y" =
    ("y", "x") := rfl

example : (ShortNotation.mk .canonical "/" .source_then_target).endpoints "x" "y" =
    ("x", "y") := rfl

#guard contains.source.endpoints.any fun pair =>
  pair.source.level == .model_entities &&
    pair.source.allowed_types.contains "Graph" && pair.target.allowed_types.contains "Property"

end Anechoic.RelationModel
