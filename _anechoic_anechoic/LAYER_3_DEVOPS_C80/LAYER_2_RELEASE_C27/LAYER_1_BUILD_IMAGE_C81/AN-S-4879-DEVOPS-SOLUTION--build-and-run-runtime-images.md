---
atom_family: SPEC
atom_id: AN-S-4879
container:
  component: C81
tier: 0
context:
  template: solution
  lens: DevOps
relations:
  ANSWERS:
  - AN-S-4704@15
  IS_REPLACEMENT_FOR:
  - AN-S-4879@3
  - AN-S-4879@4
  - AN-S-4879@5
  - AN-S-4879@6
  - AN-S-4879@7
  - AN-S-4879@8
state:
  status: active
  version: 9
  updated_at: '2026-12-01T21:18:05.938360+00:00'
---

## Summary

Build and run runtime images.

## Claim

### Prose Claim

Prune build cache before a build only to meet the free-space floor in
AN-S-4733. Apply its cache budget after delivery. Build the interpreter and
dependency bytecode cache in a stable image layer. Compile Studio source
separately and copy Framework Version metadata after compilation.

Put standalone runtime image build scratch under the Project-relative
`.anechoic_tmp/build/runtime_images/` directory. Keep release-owned image build
scratch under its owning release run's staging directory as specified by
AN-S-3290.

Record context preparation, space checks, and build duration. Include cache
hits and export duration when BuildKit reports them.

Use the immutable image ID for Project startup. Wait for a healthy probe and
report a blocking probe diagnostic to the caller.

Provide C63 one read-only inspection of the recorded production container.
Check its immutable image, Project labels, port and mounts once. Return its
running state without waiting for health or changing container state.

Before removing a verified failed-start container, attach any available
bounded, sanitized health-probe observations to its durable archive.
Keep the container if the required archive cannot be saved. If no probe
observation is available, preserve the normal archive and removal rules.

### Formal Claim

```python
component_workflow(
    component='C81',
    action='build_and_run_runtime_images',
    machine={
        'id': 'c81_build_and_run_runtime_images',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'request_received': {'target': 'selecting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'runtime_images', 'detail': {'transport': 'cli', 'runner': 'uv', 'path': 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py'}}}},
            }},
            'selecting': {'on': {
                'build_selected': {'target': 'building', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'build-image'}}}},
                'run_selected': {'target': 'planning', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'run-image'}}}},
            }},
            'building': {'on': {
                'image_built': {'target': 'reporting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81', 'outcome': 'image_built'}}},
            }},
            'planning': {'on': {
                'plan_prepared': {'target': 'deciding_apply', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81', 'outcome': 'launch_plan_prepared'}}},
            }},
            'deciding_apply': {'on': {
                'plan_only': {'target': 'reporting_plan', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'apply': False}}}},
                'apply': {'target': 'awaiting_applied_launch', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'apply': True}}}},
            }},
            'awaiting_applied_launch': {'on': {
                'runtime_ready': {'target': 'reporting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'apply_shared_runtime_launch', 'outcome': 'runtime_ready', 'detail': {'apply': True, 'verify_mcp': False}}}},
                'mcp_verified': {'target': 'reporting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'apply_shared_runtime_launch', 'outcome': 'mcp_verified', 'detail': {'apply': True, 'verify_mcp': True}}}},
            }},
            'reporting_plan': {'on': {
                'plan_reported': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'launch_planned'}}},
            }},
            'reporting': {'on': {
                'image_result_recorded': {'target': 'returning_result', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81.image_result', 'outcome': 'reported'}}},
            }},
            'returning_result': {'on': {
                'result_reported': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'image_result_reported'}}},
            }},
            'reported': {'type': 'final'},
        },
    },
)
```

```python
component_workflow(
    component='C81', action='apply_shared_runtime_launch',
    machine={
        'id': 'c81_apply_shared_runtime_launch', 'initial': 'idle',
        'states': {
            'idle': {'on': {
                'apply_requested': {'target': 'selecting_apply', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'runtime_images', 'detail': {'command': 'run-image', 'apply': True}}}},
            }},
            'selecting_apply': {'on': {
                'apply_selected': {'target': 'launching', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'shared_runtime_launch', 'outcome': 'apply_selected'}}},
            }},
            'launching': {'on': {
                'launch_requested': {'target': 'waiting_for_readiness', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C21', 'outcome': 'launch_requested'}}},
            }},
            'waiting_for_readiness': {'on': {
                'ready': {'target': 'deciding_probe', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C21', 'outcome': 'ready'}}},
            }},
            'deciding_probe': {'on': {
                'probe_skipped': {'target': 'reporting_ready', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'verify_mcp': False}}}},
                'probe_selected': {'target': 'requesting_probe', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'verify_mcp': True}}}},
            }},
            'requesting_probe': {'on': {
                'probe_requested': {'target': 'probing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'shared_runtime_mcp_probe', 'outcome': 'requested'}}},
            }},
            'probing': {'on': {
                'probe_verified': {'target': 'reporting_verified', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'shared_runtime_mcp', 'outcome': 'verified'}}},
            }},
            'reporting_ready': {'on': {
                'runtime_ready': {'target': 'ready_result', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'runtime_ready'}}},
            }},
            'reporting_verified': {'on': {
                'mcp_verified': {'target': 'verified_result', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'mcp_verified'}}},
            }},
            'ready_result': {'type': 'final'}, 'verified_result': {'type': 'final'},
        },
    },
)
```

```python
component_workflow(
    component='C81',
    action='build_project_image',
    machine={
        'id': 'c81_build_project_image',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'request_received': {'target': 'building', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'build_project_image'}}},
            }},
            'building': {'on': {
                'image_built': {'target': 'returning', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81.image', 'outcome': 'built'}}},
            }},
            'returning': {'on': {
                'image_returned': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'succeeded'}}},
            }},
            'reported': {'type': 'final'},
        },
    },
)
```

```python
component_workflow(
    component='C81',
    action='start_project_runtime',
    machine={
        'id': 'c81_start_project_runtime',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'request_received': {'target': 'launching', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'start_project_runtime'}}},
            }},
            'launching': {'on': {
                'launch_requested': {'target': 'checking_health', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81.project_container', 'outcome': 'launch_requested'}}},
            }},
            'checking_health': {'on': {
                'endpoint_health_checked': {'target': 'returning', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81.mcp_endpoint', 'outcome': 'healthy'}}},
            }},
            'returning': {'on': {
                'endpoint_returned': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'succeeded'}}},
            }},
            'reported': {'type': 'final'},
        },
    },
)
```

### Lean model

Folder-only startup requires multi-Project mode. Omit `container.mode`
or set it to `projects`. Reject `project` before service readiness.

This model covers canonical settings lookup, the same-path Projects bind, and the startup readiness condition. The runtime rereads the canonical file at the mounted root and validates it before serving on the published port. Image resolution and validation supply the immutable image identity, the image defaults, and typed overrides.

```lean
namespace MountedStartup

abbrev Root := { path : System.FilePath // path.isAbsolute = true }
abbrev Port := { n : Nat // 0 < n ∧ n ≤ 65535 }
abbrev Positive := { n : Nat // 0 < n }
abbrev ImageId := Fin (2 ^ 256)

structure Settings where
  port : Port
  temporaryHours : Positive := ⟨48, by decide⟩
  releaseLogsDays : Positive := ⟨30, by decide⟩
  deriving DecidableEq

structure Overrides where
  port : Option Port := none
  temporaryHours : Option Positive := none
  releaseLogsDays : Option Positive := none

-- A valid file has passed TOML and value validation. Invalid includes unreadable files.
inductive RootFile where
  | absent | valid (values : Overrides) | invalid | singleProject

structure Image where
  id : ImageId
  defaults : Settings

structure Platform where
  resolve : Option String → Option Image
  read : System.FilePath → RootFile

structure Bind where
  host : Root
  container : Root

structure Plan where
  image : Image
  bind : Bind
  effective : Settings

def settingsPath (root : Root) : System.FilePath :=
  root.val / ".anechoic_global_runtime_settings.toml"

def overlay (defaults : Settings) (values : Overrides) : Settings :=
  ⟨values.port.getD defaults.port, values.temporaryHours.getD defaults.temporaryHours,
   values.releaseLogsDays.getD defaults.releaseLogsDays⟩

def effective (image : Image) : RootFile → Option Settings
  | .absent => some image.defaults
  | .valid values => some (overlay image.defaults values)
  | .invalid | .singleProject => none

-- The platform supplies the image resolver and filesystem. The only required Operator input is root.
def launch (root : Root) (platform : Platform) (tag : Option String := none) : Option Plan := do
  let image ← platform.resolve tag
  let settings ← effective image (platform.read (settingsPath root))
  return ⟨image, ⟨root, root⟩, settings⟩

-- The container opens its own view of the canonical file before passing the settings gate.
def serve (plan : Option Plan) (running : ImageId) (published : Port)
    (read : System.FilePath → RootFile) : Option Settings := do
  let selected ← plan
  let runtime ← effective selected.image (read (settingsPath selected.bind.container))
  if running = selected.image.id ∧ published = selected.effective.port ∧ published = runtime.port
    then return runtime else none

theorem only_canonical_file_participates (root : Root) (a b : Platform) (tag : Option String)
    (image : a.resolve tag = b.resolve tag)
    (canonical : a.read (settingsPath root) = b.read (settingsPath root)) :
    launch root a tag = launch root b tag := by simp only [launch, image, canonical]

theorem absent_uses_selected_image (root : Root) (p : Platform) (tag : Option String) (i : Image)
    (selected : p.resolve tag = some i) (absent : p.read (settingsPath root) = .absent) :
    launch root p tag = some ⟨i, ⟨root, root⟩, i.defaults⟩ := by
  simp [launch, selected, absent, effective]

theorem valid_uses_only_declared_overrides (root : Root) (p : Platform) (tag : Option String)
    (i : Image) (v : Overrides) (selected : p.resolve tag = some i)
    (valid : p.read (settingsPath root) = .valid v) :
    launch root p tag = some ⟨i, ⟨root, root⟩, overlay i.defaults v⟩ := by
  simp [launch, selected, valid, effective]

theorem invalid_blocks_service (root : Root) (p : Platform) (tag : Option String)
    (bad : p.read (settingsPath root) = .invalid) (running : ImageId) (published : Port)
    (read : System.FilePath → RootFile) :
    serve (launch root p tag) running published read = none := by
  cases selected : p.resolve tag <;> simp [launch, serve, selected, bad, effective]

theorem single_project_cannot_launch (root : Root) (p : Platform) (tag : Option String)
    (bad : p.read (settingsPath root) = .singleProject) :
    launch root p tag = none := by
  cases selected : p.resolve tag <;> simp [launch, selected, bad, effective]

theorem single_project_cannot_serve_after_reread (plan : Plan)
    (running : ImageId) (published : Port)
    (read : System.FilePath → RootFile)
    (bad : read (settingsPath plan.bind.container) = .singleProject) :
    serve (some plan) running published read = none := by
  simp [serve, bad, effective]

theorem retention_only_inherits_port (i : Image) (hours days : Positive) :
    effective i (.valid { temporaryHours := some hours, releaseLogsDays := some days }) =
      some ⟨i.defaults.port, hours, days⟩ := rfl

theorem serving_requires_pinned_image_and_published_port (requested : Option Plan)
    (running : ImageId) (published : Port) (read : System.FilePath → RootFile) (runtime : Settings)
    (served : serve requested running published read = some runtime) :
    ∃ plan, requested = some plan ∧
      effective plan.image (read (settingsPath plan.bind.container)) = some runtime ∧
      running = plan.image.id ∧ published = plan.effective.port ∧ published = runtime.port := by
  cases requested with
  | none => simp [serve] at served
  | some plan =>
    cases checked : effective plan.image (read (settingsPath plan.bind.container)) with
    | none => simp [serve, checked] at served
    | some observed =>
      by_cases same : running = plan.image.id ∧ published = plan.effective.port ∧ published = observed.port
      · have eq : observed = runtime := by
          simp [serve, checked, same] at served
          exact served.2
        subst runtime
        exact ⟨plan, rfl, checked, same⟩
      · simp [serve, checked, same] at served

theorem invalid_container_settings_block_service (plan : Plan) (running : ImageId) (published : Port)
    (read : System.FilePath → RootFile) (bad : read (settingsPath plan.bind.container) = .invalid) :
    serve (some plan) running published read = none := by simp [serve, bad, effective]

theorem matching_publication_admits_valid_runtime_settings (plan : Plan) (runtime : Settings)
    (read : System.FilePath → RootFile)
    (valid : effective plan.image (read (settingsPath plan.bind.container)) = some runtime)
    (ports : runtime.port = plan.effective.port) :
    serve (some plan) plan.image.id plan.effective.port read = some runtime := by
  simp [serve, valid, ports]

theorem absent_retains_image_specific_settings (i : Image) :
    effective i .absent = some i.defaults := rfl

theorem unresolved_image_blocks_service (root : Root) (p : Platform)
    (tag : Option String) (running : ImageId) (published : Port) (read : System.FilePath → RootFile)
    (missing : p.resolve tag = none) :
    serve (launch root p tag) running published read = none := by
  simp [launch, missing, serve]

end MountedStartup
```

### Lean Project isolation

The normal shared runtime admits distinct Project keys below the mounted
Projects root. A key identifies the canonical Project root and its control
root. The persistent state owned by a key includes the applicable Model,
Atoms, Project Structure, and Realization Graph.

The model assumes canonical paths and validated Projects. It checks that
one Project's write preserves another Project's state across restart.
Packaged acceptance exercises two Projects under one mount.

```lean
namespace MountedProjectIsolation

structure ProjectKey where
  root : List String
  controlRoot : List String
  deriving DecidableEq

structure ProjectState (Value : Type) where
  applicableModel : Value
  atoms : Value
  structureGraph : Value
  realizationGraph : Value

abbrev Store (Value : Type) := ProjectKey → Option (ProjectState Value)

-- Paths in a key have already passed canonical path and Project validation.
-- The normal shared runtime admits child Projects under the mounted root.
def admitted (mount : List String) (project : ProjectKey) : Bool :=
  mount.isPrefixOf project.root && project.root != mount

def restartRead {Value : Type} (mount : List String) (disk : Store Value)
    (project : ProjectKey) : Option (ProjectState Value) :=
  if admitted mount project then disk project else none

def persist {Value : Type} (mount : List String) (disk : Store Value)
    (project : ProjectKey) (state : ProjectState Value) : Store Value :=
  fun key => if admitted mount project && key == project then some state else disk key

theorem unadmitted_project_cannot_read {Value : Type} (mount : List String)
    (disk : Store Value) (project : ProjectKey) (outside : admitted mount project = false) :
    restartRead mount disk project = none := by
  simp [restartRead, outside]

theorem unadmitted_project_cannot_write {Value : Type} (mount : List String)
    (disk : Store Value) (project : ProjectKey) (state : ProjectState Value)
    (outside : admitted mount project = false) :
    persist mount disk project state = disk := by
  funext key
  simp [persist, outside]

theorem admitted_project_recovers_its_state {Value : Type} (mount : List String)
    (disk : Store Value) (project : ProjectKey) (state : ProjectState Value)
    (inside : admitted mount project = true) :
    restartRead mount (persist mount disk project state) project = some state := by
  simp [restartRead, persist, inside]

theorem distinct_project_write_preserves_read {Value : Type} (mount : List String)
    (disk : Store Value) (written reader : ProjectKey) (state : ProjectState Value)
    (separate : reader ≠ written) :
    restartRead mount (persist mount disk written state) reader =
      restartRead mount disk reader := by
  simp [restartRead, persist, separate]

theorem two_projects_remain_independent_after_restart {Value : Type} (mount : List String)
    (disk : Store Value) (first second : ProjectKey)
    (updated previous : ProjectState Value)
    (firstInside : admitted mount first = true)
    (secondInside : admitted mount second = true) (separate : second ≠ first)
    (secondStored : disk second = some previous) :
    let retained := persist mount disk first updated
    restartRead mount retained first = some updated ∧
      restartRead mount retained second = some previous := by
  exact ⟨admitted_project_recovers_its_state mount disk first updated firstInside, by
    rw [distinct_project_write_preserves_read mount disk first second updated separate]
    simp [restartRead, secondInside, secondStored]⟩

end MountedProjectIsolation
```
