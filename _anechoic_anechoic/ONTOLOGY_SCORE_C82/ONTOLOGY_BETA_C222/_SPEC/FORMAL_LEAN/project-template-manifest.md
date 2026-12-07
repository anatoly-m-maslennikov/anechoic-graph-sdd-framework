# Project Template Manifest

## Meaning

A Project holds the Atoms, Components, and Relations governed by its Model.
Its own Project Model is optional.

## Formal Manifest

```lean
structure Project (shared_model : Model) where
  project_name : String
  project_model : Option (ProjectModel project_name shared_model) := none

def Project.name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_name ++ " Project"

def Project.effective_model_name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_model.elim shared_model.name ProjectModel.name
```

## Formal Validation

```lean
def project_manifest_validation {shared_model : Model} :
    Validation .model (Project shared_model) where
  check := fun project =>
    Validation.require (!project.project_name.trimAscii.isEmpty) "Project name must not be blank"

theorem project_uses_shared_model_without_project_model {shared_model : Model}
    (project : Project shared_model) (absent : project.project_model = none) :
    project.effective_model_name = shared_model.name := by
  simp [Project.effective_model_name, absent]
```
