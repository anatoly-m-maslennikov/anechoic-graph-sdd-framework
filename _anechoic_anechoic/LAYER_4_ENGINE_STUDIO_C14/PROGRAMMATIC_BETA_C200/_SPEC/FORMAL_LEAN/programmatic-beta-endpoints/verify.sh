#!/bin/sh
set -eu

[ "$#" -eq 1 ] || { printf '%s\n' 'Usage: sh verify.sh /absolute/path/to/lean' >&2; exit 2; }
lean=$1
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
base="$root/../programmatic-beta-spec"
project="$root/../../.."
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export PATH="$(dirname -- "$lean"):$PATH"
mkdir "$scratch/project"
export LEAN_PATH="$scratch"
"$lean" --version

cd "$base"
shasum -a 256 -c SHA256SUMS >/dev/null
for m in anechoic_model_types compiled_atom_model compiled_model_checks anechoic_model project.compiled_model project.anechoic_model project.anechoic_structure project.anechoic_boundaries project.anechoic_contract project.anechoic_solution EnabledProjects DatabaseAuthority DataRoles FormalActivationInputs RuntimeReceipts Runtime Processing FormalWorkHashes Intake FormalAttemptHistory FormalProcessorReceipts Services FileAuthority Manifest MethodStandards; do
    source=$(printf '%s' "$m" | tr . /)
    "$lean" -o "$scratch/$source.olean" "$source.lean"
done

cd "$root"
modules='RebuildTargets RoutePolicy BetaShapes LifecycleFilePlan Processors EngineRuntime LoaderContracts DbServer AnechoicLoader ImplementationLoader ProjectModel ProjectStructure Architecture ImplementationAnalysis AtomProjection AtomRevisionPolicy AtomArchivePolicy EpicLifecyclePolicy AtomLifecycle ComponentLifecycle SpecBindLifecycle ApiBackend Mcp IweConsole DbAdapter FileAdapter FileRouting WorkbenchInputs WorkbenchShapes WorkbenchQuery WorkbenchWorkspace Inventory CurrentBindings SchemaChecks WorkbenchReplySemantics ReplyChecks RebuildDispatch LifecycleFileOutcome LifecycleFileBatch WorkbenchHandoff ServiceRouting CatalogBindings ServiceRoutingChecks OwnerHandoff EpicPromotion WorkbenchViewState ComponentContracts EntryManifest RuntimeEntries PipelineEntries ServiceEntries ConsoleEntries CompleteInventory ErrorPolicy StorageContract ProjectDataCatalog PipelineDataFlow FormalProcessing ToolFileOutcome ResultDelivery EndpointAdmission RuntimeSupervision LifecycleChecks'
set --
for m in $modules; do
    "$lean" -o "$scratch/$m.olean" "$m.lean"
    set -- "$@" "$m.lean"
done

extract_lean_section() {
    awk -v heading="$2" '
        $0 == heading { in_section = 1; next }
        in_section && !in_lean && /^## / { exit }
        in_section && $0 == "```lean" { in_lean = 1; next }
        in_lean && $0 == "```" { complete = 1; exit }
        in_lean { print }
        END { if (!complete) exit 1 }
    ' "$1" > "$3" || {
        printf 'Missing Lean block in %s (%s)\n' "$1" "$2" >&2
        return 1
    }
}

for atom in "$project"/01_draft/*-SPEC-METHOD_STANDARD--*.md; do
    name=$(basename "$atom" .md)
    extract_lean_section "$atom" '## Formal Standard' "$scratch/$name.lean"
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/$name.lean"
    set -- "$@" "$scratch/$name.lean"
done

c201_manifest="$project/01_draft/AN-S-5308@2-draft-SPEC-COMPONENT_MANIFEST--declare-engine-runtime.md"
c201_solution="$project/ENGINE_RUNTIME_C201/01_draft/AN-S-5417@1-draft-SPEC-DECISION--run-engine-runtime.md"
extract_lean_section "$c201_manifest" '## Component Boundaries' "$scratch/c201_boundaries.lean"
extract_lean_section "$c201_manifest" '## Component Contract' "$scratch/c201_contract.lean"
extract_lean_section "$c201_solution" '#### Startup' "$scratch/c201_solution.lean"
for section in c201_boundaries c201_contract; do
    "$lean" --root="$scratch" -o "$scratch/$section.olean" "$scratch/$section.lean"
done
"$lean" --root="$scratch" "$scratch/c201_solution.lean"
set -- "$@" "$scratch/c201_boundaries.lean" "$scratch/c201_contract.lean" "$scratch/c201_solution.lean"

c213_manifest="$project/PROCESSORS_C204/01_draft/AN-S-5320@2-draft-SPEC-COMPONENT_MANIFEST--declare-project-model.md"
c213_endpoint="$project/PROCESSORS_C204/PROJECT_MODEL_C213/01_draft/AN-S-5359@2-draft-SPEC-ENTRY_MANIFEST--rebuild-model.md"
extract_lean_section "$c213_manifest" '## Formal Boundaries' "$scratch/c213_boundaries.lean"
extract_lean_section "$c213_manifest" '## Component Contract' "$scratch/c213_contract.lean"
extract_lean_section "$c213_manifest" '## Solution' "$scratch/c213_solution.lean"
extract_lean_section "$c213_endpoint" '## Identity' "$scratch/c213_endpoint_identity.lean"
extract_lean_section "$c213_endpoint" '## Contract declaration' "$scratch/c213_endpoint_contract.lean"
extract_lean_section "$c213_endpoint" '## Solution declaration' "$scratch/c213_endpoint_solution.lean"
cat "$scratch/c213_endpoint_identity.lean" "$scratch/c213_endpoint_contract.lean" \
    "$scratch/c213_endpoint_solution.lean" > "$scratch/c213_endpoint.lean"
for section in c213_boundaries c213_contract c213_solution c213_endpoint; do
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/$section.lean"
    set -- "$@" "$scratch/$section.lean"
done
printf '%s\n' 'PASS C213 Model Engine and Endpoint Draft sections'

checks='EpicPromotionChecks RebuildRetirementChecks RouteChecks FileChecks DatabaseChecks CatalogBindingChecks PublicAdmissionChecks LoaderChecks AnalysisProjectionChecks WorkbenchResultState WorkbenchBindingChecks WorkbenchReplyChecks WorkbenchReplyBindingChecks StorageSqlChecks PipelineExecutionChecks ComponentWiring EndpointAdmissionChecks InvokeToolBinding'
for m in $checks; do
    "$lean" "$m.lean"
    set -- "$@" "$m.lean"
done
"$lean" --run ContractChecks.lean
"$lean" --run ErrorPolicyChecks.lean
"$lean" --root="$base" --run "$base/StatementLimit.lean" "$@" ContractChecks.lean ErrorPolicyChecks.lean
