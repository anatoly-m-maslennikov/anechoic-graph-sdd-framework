import anechoic_abstract_model

namespace Anechoic.Model

open Anechoic.RelationModel

inductive TemplateScope where
  | model | project | ticket | project_config
  deriving DecidableEq, Repr

example : ([TemplateScope.model, .project, .ticket, .project_config] : List TemplateScope).Nodup := by decide

structure ManifestAxes where
  authority : String
  ontology_level : String

structure Manifest where
  name : String
  parent : String
  parent_relation : Relation
  axes : ManifestAxes

def model_parentage_separator : String := " is_parent_of "

def Manifest.parent_fact (manifest : Manifest) : ModelRelationFact :=
  let separator := match manifest.parent_relation.name with
    | "IS_CONTAINED_BY" => "/"
    | "IS_CHILD_OF" => model_parentage_separator
    | "IS_INSTANCE_OF" => "$"
    | _ => "//"
  ⟨manifest.parent ++ separator ++ manifest.name, manifest.parent_relation, manifest.parent⟩

def manifest_validation : Validation .model Manifest where
  check := fun manifest =>
    Validation.require (!manifest.name.trimAscii.isEmpty && !manifest.name.contains '/' &&
      !manifest.name.contains model_parentage_separator)
      "Manifest name must be one nonblank label" <|>
    Validation.require (!manifest.parent.trimAscii.isEmpty) "Manifest parent must not be blank" <|>
    Validation.require (authority_values.contains manifest.axes.authority)
      "Manifest Authority must be SSOT or Derived" <|>
    Validation.require (["Model", "Project"].contains manifest.axes.ontology_level)
      "Manifest Ontology Level must be Model or Project" <|>
    Validation.require (["IS_CONTAINED_BY", "IS_CHILD_OF", "IS_NARROWER_THAN", "IS_INSTANCE_OF"].contains manifest.parent_relation.name)
      "Manifest parent relation must be containment, parentage, narrowing, or instance membership"

structure Model where
  name : String
  address : String

def model_manifest_validation : Validation .model Model where
  check := fun model =>
    Validation.require (!model.name.trimAscii.isEmpty && !model.address.trimAscii.isEmpty)
      "Model name and address must not be blank"

structure ProjectModel (project_name : String) (shared_model : Model) where
  inherits : Model
  inherits_shared_model : inherits = shared_model := by rfl

def ProjectModel.name {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  project_name ++ " Model"

def ProjectModel.address {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  "ProjectModel"

def project_model_manifest_validation {project_name : String} {shared_model : Model} :
    Validation .model (ProjectModel project_name shared_model) where
  check := fun _ =>
    Validation.require (!project_name.trimAscii.isEmpty) "Project Model owner must not be blank"

structure Project (shared_model : Model) where
  project_name : String
  project_model : Option (ProjectModel project_name shared_model) := none

def Project.name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_name ++ " Project"

def Project.effective_model_name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_model.elim shared_model.name ProjectModel.name

def project_manifest_validation {shared_model : Model} :
    Validation .model (Project shared_model) where
  check := fun project =>
    Validation.require (!project.project_name.trimAscii.isEmpty) "Project name must not be blank"

theorem project_uses_shared_model_without_project_model {shared_model : Model}
    (project : Project shared_model) (absent : project.project_model = none) :
    project.effective_model_name = shared_model.name := by
  simp [Project.effective_model_name, absent]

structure Graph where
  name : String

def graph_manifest_validation : Validation .model Graph where
  check := fun graph =>
    Validation.require (!graph.name.trimAscii.isEmpty) "Graph name must not be blank"

structure PatternManifest (Rule : Type) where
  name : String
  rules : List Rule

def pattern_manifest_validation {Rule : Type} : Validation .model (PatternManifest Rule) where
  check := fun pattern =>
    Validation.require (!pattern.name.trimAscii.isEmpty) "Pattern name must not be blank" <|>
    Validation.require (!pattern.rules.isEmpty) "Pattern must declare at least one rule"

inductive ConstraintScope where
  | model | instance | population

structure InstanceConstraint (Instance : Type) where
  name : String
  properties : List PropertyManifest
  holds : Instance → Prop
  uses_distinct_properties :
    2 ≤ properties.length ∧ (properties.map PropertyManifest.ref).Nodup := by decide

def instance_constraint_validation {Instance : Type} :
    Validation .model (InstanceConstraint Instance) where
  check := fun constraint =>
    Validation.require (!constraint.name.trimAscii.isEmpty) "Instance Constraint name must not be blank"

structure PopulationConstraint (Instance : Type) where
  name : String
  holds : List Instance → Prop

inductive LifecycleEffect where
  | change_status | promote
  deriving DecidableEq, Repr

structure LifecycleTransition where
  from_status : String
  to_status : String
  effect : LifecycleEffect
  validate_revision : Bool := false
  deriving DecidableEq, Repr

structure LifecycleManifest where
  subject : String
  statuses : List String
  initial_status : String
  transitions : List LifecycleTransition
  default_promotion_status : Option String := none

def lifecycle_manifest_validation : Validation .model LifecycleManifest where
  check := fun lifecycle =>
    Validation.require (!lifecycle.subject.trimAscii.isEmpty) "Lifecycle subject must not be blank" <|>
    Validation.require (decide lifecycle.statuses.Nodup && lifecycle.statuses.all (fun status =>
      !status.trimAscii.isEmpty)) "Lifecycle Status names must be distinct and nonblank" <|>
    Validation.require (lifecycle.statuses.contains lifecycle.initial_status)
      "The initial Status must belong to the lifecycle" <|>
    Validation.require (lifecycle.transitions.all (fun edge =>
      edge.from_status != edge.to_status && lifecycle.statuses.contains edge.from_status &&
      lifecycle.statuses.contains edge.to_status)) "Transitions must use distinct declared Statuses" <|>
    Validation.require (decide (lifecycle.transitions.map (fun edge =>
      (edge.from_status, edge.to_status))).Nodup) "A Status transition can be declared only once" <|>
    Validation.require (lifecycle.default_promotion_status.all (fun target =>
      lifecycle.transitions.any (fun edge =>
        edge.from_status == lifecycle.initial_status && edge.to_status == target && edge.effect == .promote)))
      "The default promotion must leave the initial Status along a declared promotion"


theorem constraint_scopes_are_distinct (same : ConstraintScope.model = .instance ∨
    ConstraintScope.model = .population ∨ ConstraintScope.instance = .population) : False := by
  rcases same with same | same | same <;> cases same

theorem instance_constraint_has_multiple_properties {Instance : Type}
    (constraint : InstanceConstraint Instance) :
    2 ≤ (constraint.properties.map PropertyManifest.ref).length := by
  simpa using constraint.uses_distinct_properties.1

def population_constraint_validation {Instance : Type} :
    Validation .model (PopulationConstraint Instance) where
  check := fun constraint =>
    Validation.require (!constraint.name.trimAscii.isEmpty) "Population Constraint name must not be blank"

end Anechoic.Model
