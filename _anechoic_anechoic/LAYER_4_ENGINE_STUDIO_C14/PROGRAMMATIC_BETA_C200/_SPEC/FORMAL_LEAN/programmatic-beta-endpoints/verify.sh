#!/bin/sh
set -eu

case "$#" in
    1|2|3|4) ;;
    *) printf '%s\n' 'Usage: sh verify.sh LEAN [CONTRACT_COMPARISON_JSON [VERIFIED_C213_PACKAGE [DELIVERY_DIRECTORY]]]' >&2; exit 2 ;;
esac
contract_comparison=${2-}
c213_package=${3-}
lean=$1
delivery_directory=${4-}
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
base="$root/../programmatic-beta-spec"
project="$root/../../.."
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export PATH="$(dirname -- "$lean"):$PATH"
library="$scratch/library"
mkdir -p "$library/project"
delivery_directory=${delivery_directory:-"$scratch/delivery"}
export LEAN_PATH="$library"
"$lean" --version

cd "$base"
shasum -a 256 -c SHA256SUMS >/dev/null
for m in DatabaseFailure anechoic_model_types compiled_atom_model compiled_model_checks anechoic_model project.compiled_model project.anechoic_model project.anechoic_structure project.anechoic_boundaries project.anechoic_contract project.anechoic_solution EnabledProjects DatabaseAuthority DataRoles FormalActivationInputs RuntimeReceipts Runtime Processing FormalWorkHashes Intake FormalAttemptHistory FormalProcessorReceipts Services FileAuthority Manifest MethodStandards; do
    source=$(printf '%s' "$m" | tr . /)
    "$lean" -o "$library/$source.olean" "$source.lean"
done

python3 "$root/../policy-library/verify.py" "$lean" --report-dir "$scratch/contract-check"
contract_modules="$scratch/contract-check/runs/baseline"
export LEAN_PATH="$library:$contract_modules"

cd "$root"
modules='RebuildTargets RoutePolicy BetaShapes LifecycleFilePlan Processors EngineRuntime LoaderContracts DbServer AnechoicLoader ImplementationLoader ProjectModel ProjectStructure Architecture ImplementationAnalysis AtomProjection AtomRevisionPolicy AtomArchivePolicy EpicLifecyclePolicy AtomLifecycle ComponentLifecycle SpecBindLifecycle ApiBackend Mcp IweConsole DbAdapter FileAdapter FileRouting WorkbenchInputs WorkbenchShapes WorkbenchQuery WorkbenchWorkspace Inventory CurrentBindings SchemaChecks WorkbenchReplySemantics ReplyChecks RebuildDispatch LifecycleFileOutcome LifecycleFileBatch WorkbenchHandoff ServiceRouting CatalogBindings ServiceRoutingChecks OwnerHandoff EpicPromotion WorkbenchViewState ComponentContracts EntryManifest RuntimeEntries PipelineEntries ServiceEntries ConsoleEntries CompleteInventory ErrorPolicy StorageContract ProjectDataCatalog PipelineDataFlow FormalProcessing ToolFileOutcome ResultDelivery EndpointAdmission RuntimeSupervision LifecycleChecks'
set -- "$base/DatabaseFailure.lean"
for m in $modules; do
    "$lean" -o "$library/$m.olean" "$m.lean"
    set -- "$@" "$m.lean"
done

repo=$(git -C "$root" rev-parse --show-toplevel)
engine="$repo/LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine"
policy="$repo/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS/beta_lifecycle_policy.json"
if [ -z "$c213_package" ]; then
    blueprint="$repo/_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/_SPEC/FORMAL_LEAN"
    c213_package="$scratch/model-package"
    python3 "$engine/verify.py" "$lean" --blueprint "$blueprint" --package-dir "$c213_package"
fi
export LEAN_PATH="$LEAN_PATH:$c213_package"
"$lean" --run "$engine/export_lifecycle_policy.lean" --check "$policy"
printf '%s\n' 'PASS Current lifecycle policy matches the compiled C213 Model'
python3 "$root/../policy-library/formal_delivery.py" "$delivery_directory" --lean "$lean"
export LEAN_PATH="$(cat "$delivery_directory/lean-path.txt")"
delivery=$(CDPATH='' cd -- "$delivery_directory" && pwd)
beta="$delivery/LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200"
db_server="$beta/DB_SERVER_C202/formal_spec"
db_adapter="$beta/DB_ADAPTER_C209/formal_spec"
runtime="$beta/ENGINE_RUNTIME_C201/formal_spec"
processors="$beta/PROCESSORS_C204"
model="$processors/PROJECT_MODEL_C213/formal_spec"
tools="$beta/TOOLS_C205"
lifecycle="$tools/ATOM_REVISION_LIFECYCLE_TOOLS_C218/formal_spec"
"$lean" -DwarningAsError=true AtomLifecycleContractChecks.lean
"$lean" -DwarningAsError=true -o "$library/PilotParentChildChecks.olean" PilotParentChildChecks.lean
printf '%s\n' 'PASS Pilot Component Access fits the declared parent limits'
"$lean" -DwarningAsError=true PilotPeerChecks.lean
printf '%s\n' 'PASS Pilot peer calls and adapter import admission'
check_component_imports() {
    awk '
        /^[[:space:]]*((public|meta)[[:space:]]+)*import[[:space:]]/ &&
            $0 !~ /^import C[0-9][0-9][0-9][[:space:]]*$/ {
            print FILENAME ":" FNR ": expected a component ID import" > "/dev/stderr"
            invalid = 1
        }
        END { exit invalid }
    ' "$@"
}

check_component_imports "$lifecycle/AtomLifecycleContract.lean" "$lifecycle/AtomLifecycleSolution.lean" \
    "$lifecycle/C218_atom_lifecycle_create_update_atom.lean" "$lifecycle/C218_atom_lifecycle_change_atom_status.lean"
set -- "$@" "$beta"/formal_spec/standards/*.lean "$runtime"/c201_*.lean \
    "$db_server"/C202_*.lean "$db_server/DbServerContract.lean" \
    "$db_adapter"/C209_*.lean "$db_adapter/DbAdapterContract.lean" \
    "$contract_modules/LocalDatabase.lean" \
    "$model/ModelEngineContract.lean" "$model"/C213_*.lean \
    "$lifecycle/AtomLifecycleContract.lean" "$lifecycle/AtomLifecycleSolution.lean" "$lifecycle"/C218_*.lean \
    AtomLifecycleContractChecks.lean PilotParentChildChecks.lean PilotPeerChecks.lean \
    "$processors/formal_spec/ProcessorsContract.lean" "$tools/formal_spec/ToolsContract.lean" \
    "$root/../policy-library/FormalSpecBackend.lean" "$root/../policy-library/EndpointContracts.lean" \
    "$root/../policy-library/ParentChildContracts.lean" \
    "$root/../policy-library/PeerContracts.lean" "$root/../policy-library/IsolatedContractChecks.lean" \
    "$root/../policy-library/ParentChildContractChecks.lean" "$root/../policy-library/PeerContractChecks.lean" \
    "$root/../policy-library/ReplyTraitChecks.lean" \
    "$model/ModelCompilerSolution.lean" "$model/ModelCompilerRecords.lean" \
    "$root/../policy-library/SpecConsistency.lean" "$root/../policy-library/PilotGuarantees.lean" \
    "$root/../policy-library/ModelEngineFixtures.lean" "$root/../policy-library/ModelEngineChecks.lean"
printf '%s\n' 'PASS C213 and C218 Component Contracts and Endpoint Drafts'

checks='EpicPromotionChecks RebuildRetirementChecks RouteChecks FileChecks DatabaseChecks CatalogBindingChecks PublicAdmissionChecks LoaderChecks AnalysisProjectionChecks WorkbenchResultState WorkbenchBindingChecks WorkbenchReplyChecks WorkbenchReplyBindingChecks StorageSqlChecks PipelineExecutionChecks ComponentWiring EndpointAdmissionChecks InvokeToolBinding'
for m in $checks; do
    "$lean" "$m.lean"
    set -- "$@" "$m.lean"
done
"$lean" --run ContractChecks.lean
"$lean" --run ErrorPolicyChecks.lean
"$lean" --root="$base" --run "$base/StatementLimit.lean" "$@" ContractChecks.lean ErrorPolicyChecks.lean

if [ -n "$contract_comparison" ]; then
    LEAN_PATH="$library:$LEAN_PATH" "$lean" -DwarningAsError=true --run CanonComparison.lean "$contract_comparison"
fi
