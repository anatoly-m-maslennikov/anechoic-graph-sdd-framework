#!/bin/sh
set -eu

case "$#" in
    1|2|3) ;;
    *) printf '%s\n' 'Usage: sh verify.sh LEAN [CONTRACT_COMPARISON_JSON [VERIFIED_C213_PACKAGE]]' >&2; exit 2 ;;
esac
contract_comparison=${2-}
settlement_cases=${ANECHOIC_DB_SETTLEMENT_CASES-}
case "$settlement_cases" in
    ''|/*) ;;
    *) printf '%s\n' 'ANECHOIC_DB_SETTLEMENT_CASES must be an absolute output path.' >&2; exit 2 ;;
esac
c211_load_cases=${ANECHOIC_C211_LOAD_CASES-}
case "$c211_load_cases" in
    ''|/*) ;;
    *) printf '%s\n' 'ANECHOIC_C211_LOAD_CASES must be an absolute output path.' >&2; exit 2 ;;
esac
stage1_effect_cases=${ANECHOIC_STAGE1_EFFECT_CASES-}
case "$stage1_effect_cases" in
    ''|/*) ;;
    *) printf '%s\n' 'ANECHOIC_STAGE1_EFFECT_CASES must be an absolute output path.' >&2; exit 2 ;;
esac
lean=$1
# Match the physical paths emitted by the policy verifier's Path.resolve(),
# including when an archive is launched through a symlink such as /tmp.
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
base="$root/../programmatic-spec"
project=$(CDPATH='' cd -- "$root/../../.." && pwd -P)
repo=$(git -C "$root" rev-parse --show-toplevel)
c213_package=${3:-"$repo/LAYER_1_META_ONTOLOGY_C9/.lean-build"}
if [ ! -f "$c213_package/C213.olean" ]; then
    printf '%s\n' "Build the C9 Lean package before verification: $c213_package" >&2
    exit 1
fi
c213_package=$(CDPATH='' cd -- "$c213_package" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export PATH="$(dirname -- "$lean"):$PATH"
mkdir "$scratch/project"
export LEAN_PATH="$scratch:$c213_package"
"$lean" --version

cd "$base"
shasum -a 256 -c SHA256SUMS >/dev/null
# DatabaseFailure and anechoic_model_types have no edge between them.  Their
# private caches are admitted to $scratch only after both Lean processes finish.
python3 "$root/stage1_lean_parallel.py" --lean "$lean" --source-root "$base" \
    --cache "$scratch" --c213-package "$c213_package"
for m in compiled_atom_model compiled_model_checks anechoic_model project.compiled_model project.anechoic_model project.anechoic_structure project.anechoic_boundaries project.anechoic_contract project.anechoic_solution EnabledProjects DatabaseAuthority DataRoles FormalActivationInputs RuntimeReceipts Runtime Processing FormalWorkHashes Intake FormalAttemptHistory FormalProcessorReceipts Services FileAuthority Manifest Resources RuntimeChecks ServingOwnership MethodStandards; do
    source=$(printf '%s' "$m" | tr . /)
    "$lean" -o "$scratch/$source.olean" "$source.lean"
done

"$lean" -DwarningAsError=true FormalActivationChecks.lean
"$lean" -DwarningAsError=true RuntimeChildChecks.lean
"$lean" -DwarningAsError=true FormalQueueChronologyChecks.lean

python3 "$root/../policy-library/verify.py" "$lean" --report-dir "$scratch/contract-check"
contract_modules="$scratch/contract-check/runs/baseline"
export LEAN_PATH="$scratch:$contract_modules:$c213_package"
beta_atom() {
    python3 "$root/../policy-library/studio_atoms.py" "$project" "$@"
}

"$lean" --root="$scratch" -DwarningAsError=true "$scratch/contract-check/component_identities.lean"

cd "$root"
python3 "$root/process_lifecycle_checks.py" "$repo" "$root/../REGISTRATION.json" > "$scratch/ProcessRoleAdoption.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/ProcessRoleAdoption.lean"
printf '%s\n' 'PASS exact top-level process lifecycle adoptions'
python3 "$root/stage_one_ddl.py" "$project" --hash-view > "$scratch/CurrentFormalHashesDDL.lean"
"$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/CurrentFormalHashesDDL.olean" "$scratch/CurrentFormalHashesDDL.lean"
modules='RebuildTargets RoutePolicy StudioShapes LifecycleFilePlan Processors EngineRuntime LoaderContracts DbServer AnechoicLoader ImplementationLoader ProjectModel ProjectStructure Architecture ImplementationAnalysis AtomProjection AtomRevisionPolicy AtomArchivePolicy EpicLifecyclePolicy AtomLifecycle ComponentLifecycle SpecBindLifecycle ApiBackend Mcp IweConsole DbAdapter FileAdapter FileRouting WorkbenchInputs WorkbenchShapes WorkbenchQuery WorkbenchWorkspace Inventory CurrentBindings SchemaChecks WorkbenchReplySemantics ReplyChecks RebuildDispatch LifecycleFileOutcome LifecycleFileBatch WorkbenchHandoff ServiceRouting CatalogBindings ServiceRoutingChecks OwnerHandoff EpicPromotion WorkbenchViewState ComponentContracts EntryManifest RuntimeEntries PipelineEntries ServiceEntries ConsoleEntries CompleteInventory ErrorPolicy StorageContract ProjectDataCatalog PipelineDataFlow FormalProcessing ToolFileOutcome ResultDelivery EndpointAdmission RuntimeSupervision LifecycleChecks'
set -- "$base/DatabaseFailure.lean" "$contract_modules"/Policies/*.lean
for m in $modules ForegroundTransactions AnechoicStageSql AnechoicLoadSolution PublishedAtomSchema ParsedAtomRows AtomSectionProjection AtomProjectionCommands AtomProjectionSolution AtomProjectionScoped PrepareSchemaSolution CanonOwnedTables OwnedSchemaAdmission OwnedSchemaSolution BootstrapModelSolution C204 C211 C217 \
    FileAdapterTypes FileAdapterReadSolution FileAdapterWriteSolution C210 CanonAttemptStore CanonAttemptFixtures RuntimeReadiness RuntimeEndpoint RuntimeProjectAdmission RuntimeWatcher RuntimeStop RuntimeStart RuntimeHashDiscovery RuntimeFormalDispatch RuntimeManifestReload C201; do
    "$lean" -o "$scratch/$m.olean" "$m.lean"
    set -- "$@" "$m.lean"
done

"$lean" --root="$scratch" -DwarningAsError=true "$scratch/contract-check/authored_endpoints.lean"
{
    cat "$scratch/contract-check/ActiveEndpointSources.lean"
    printf '%s\n' 'open Anechoic.Programmatic Anechoic.Programmatic.Endpoint' \
        '#guard activeEndpoints.length == 35 && activeEndpoints.all isAdmittedEndpoint' \
        '#guard (activeComponentInventory .workbench).groups.flatMap (·.members.map (·.name)) == [queryRun.name]' \
        '#guard !activeEndpoints.any (fun spec => [dispatch_processor.name, find_pending_formal_work.name, publishToBeGraph.name].contains spec.name)' \
        '#guard [compileStructure.name, atom_lifecycle_create_update_atom.name, atom_lifecycle_change_atom_status.name].all (fun name => activeEndpoints.any (·.name == name))' \
        '#guard (activeComponentInventory .sourceLoaders).direct.map (·.declaration.name) == ["start_loaders", "stop_loaders"]'
} > "$scratch/ActiveEndpointSources.lean"
"$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/ActiveEndpointSources.olean" "$scratch/ActiveEndpointSources.lean"
"$lean" -DwarningAsError=true -o "$scratch/AtomLifecycleModelRules.olean" AtomLifecycleModelRules.lean
set -- "$@" AtomLifecycleModelRules.lean
"$lean" --root="$root" -DwarningAsError=true -o "$scratch/C200.olean" "$root/C200.lean"

checked_endpoint_paths="$scratch/checked_endpoint_paths.txt"
: > "$checked_endpoint_paths"

extract_lean_section() {
    if [ "$2" = '## Component Contract' ] && grep -qx '## Formal Access' "$1"; then
        extract_lean_section "$1" '## Formal Access' "$3.access"
        extract_lean_section "$1" '## Formal Contract' "$3.contract"
        cat "$3.access" "$3.contract" > "$3"
        return
    fi
    awk -v heading="$2" '
        $0 == heading || ("## Formal " substr(heading, 4)) == $0 ||
            (heading == "## Component Contract" && $0 == "## Formal Contract") { in_section = 1; next }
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

for atom_id in AN-S-5837 AN-S-5838 AN-S-5839 AN-S-5840; do
    atom=$(beta_atom "$atom_id")
    name=$(basename "$atom" .md)
    extract_lean_section "$atom" '## Formal Standard' "$scratch/$name.lean"
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/$name.lean"
    set -- "$@" "$scratch/$name.lean"
done

c201_manifest="$(beta_atom AN-S-5308)"
extract_lean_section "$c201_manifest" '## Component Contract' "$scratch/c201_contract.lean"
extract_lean_section "$c201_manifest" '## Formal Solution' "$scratch/c201_solution.lean"
"$lean" --root="$scratch" -o "$scratch/c201_contract.olean" "$scratch/c201_contract.lean"
"$lean" --root="$scratch" -o "$scratch/c201_solution.olean" "$scratch/c201_solution.lean"
set -- "$@" "$scratch/c201_contract.lean" "$scratch/c201_solution.lean"


emit_split_contract() {
    python3 - "$@" <<'PYTHON'
import json
from pathlib import Path
import sys

access, contract = (Path(path).read_text() for path in sys.argv[1:3])
for heading, source, names in (
    ("Formal Access", access, ["access"]),
    ("Formal Contract", contract, sys.argv[3:]),
):
    print(f"run_cmd FormalSpec.check_section_definitions {json.dumps(heading)} "
          f"{json.dumps(source, ensure_ascii=False)} {json.dumps(names)}")
print(f"namespace Contract\n{access}{contract}end Contract")
PYTHON
}

emit_entry_contract() {
    if [ "$1" = entryContract ]; then
        cat "$scratch/entry_contract.lean"
    else
        emit_split_contract "$scratch/entry_access.lean" "$scratch/entry_contract.lean" "$2"
    fi
}

check_entry_manifest() {
    entry_source=$1
    entry_module=$2
    entry_kind=${3:-endpoint}
    signature_binder=
    contract_args=
    solution_type=
    case "$entry_kind" in
        canon_builder)
            signature_binder='(binding : FormalSpec.Api.IpcBinding)'
            contract_args=binding
            solution_type="$6.solution_type"
            ;;
        database_endpoint)
            signature_binder='(binding : Anechoic.LocalDatabase.LocalBinding)'
            contract_args=binding
            solution_type="Anechoic.LocalDatabase.SolutionSignature.$6"
            ;;
        foreground_endpoint|bootstrap_seed)
            signature_binder='(binding : FormalSpec.Api.IpcBinding)'
            contract_args=binding
            solution_type="$6"
            ;;
        gateway_endpoint|lifecycle_endpoint)
            solution_type="$6"
            ;;
        file_endpoint)
            solution_type="Anechoic.LocalFiles.$6"
            ;;
    esac
    extract_lean_section "$entry_source" '## Identity' "$scratch/entry_identity.lean"
    extract_lean_section "$entry_source" '## Contract' "$scratch/entry_contract.lean"
    contract_name=entryContract
    case "$(basename "$entry_source")" in
        *-DECLARED_PACKAGE--*)
            extract_lean_section "$entry_source" '## Formal Access' "$scratch/entry_access.lean"
            contract_name="Contract.$5"
            ;;
    esac
    {
        printf '%s\n' 'import SolutionImports'
        if [ "$entry_kind" = database_endpoint ]; then
            printf '%s\n' 'import DatabaseSolutionSignature'
        fi
        if [ "$entry_kind" = canon_builder ]; then
            printf '%s\n' 'import CanonStageFixtures'
        fi
        cat "$scratch/entry_identity.lean"
        emit_entry_contract "$contract_name" "$5"
        if awk '/^## (Formal )?Solution$/ { found = 1 } END { exit !found }' "$entry_source"; then
            extract_lean_section "$entry_source" '## Solution' "$scratch/entry_solution.lean"
            cat "$scratch/entry_solution.lean"
            if [ -n "$solution_type" ]; then
                cat <<EOF

def entrySolution := @_root_.$5
example : endpoint_identity.key = ⟨.$4, "$5"⟩ := rfl
def expectedSolutionType $signature_binder :=
  $solution_type ($contract_name $contract_args)
EOF
                printf '%s\n' 'run_cmd FormalSpec.check_exact_solution_type `entrySolution `expectedSolutionType'
            fi
            printf '\n%s\n' 'run_cmd FormalSpec.check_endpoint_solutions (some [endpoint_identity.name])'
        else
            if [ -n "$solution_type" ]; then
                printf 'Missing required Solution declaration in %s\n' "$entry_source" >&2
                return 1
            fi
            : > "$scratch/entry_solution.lean"
        fi
    } > "$scratch/$entry_module.lean"
    if [ "$entry_kind" = component_endpoint ] || [ -n "$solution_type" ]; then
        check_component_imports "$scratch/entry_identity.lean" "$scratch/entry_contract.lean" "$scratch/entry_solution.lean"
        if [ "$contract_name" != entryContract ]; then
            check_component_imports "$scratch/entry_access.lean"
        fi
    fi
    if [ "$entry_kind" = canon_builder ]; then
        "$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/$entry_module.olean" "$scratch/$entry_module.lean"
        {
            printf 'import %s\n' "$entry_module"
            awk '/^open / { print }' "$scratch/entry_identity.lean"
            cat "$root/$7.lean"
        } > "$scratch/${entry_module}_checks.lean"
        "$lean" --root="$scratch" -DwarningAsError=true "$scratch/${entry_module}_checks.lean"
    else
        "$lean" --root="$scratch" -DwarningAsError=true "$scratch/$entry_module.lean"
    fi
    if [ "$entry_kind" = lifecycle_endpoint ]; then
        {
            printf '%s\n' 'import SolutionImports'
            cat "$scratch/entry_identity.lean"
            emit_entry_contract "$contract_name" "$5"
            cat <<EOF

@[endpoint]
def $5 : Nat := 42
def entrySolution := @_root_.$5
def expectedSolutionType := $solution_type $contract_name
run_cmd FormalSpec.check_endpoint_solutions (some [endpoint_identity.name])
EOF
            printf '%s\n' 'run_cmd FormalSpec.check_exact_solution_type `entrySolution `expectedSolutionType'
        } > "$scratch/wrong_$entry_module.lean"
        if "$lean" --root="$scratch" -DwarningAsError=true "$scratch/wrong_$entry_module.lean" \
                > "$scratch/wrong_$entry_module.log" 2>&1; then
            printf 'Accepted the wrong Solution type for %s\n' "$entry_source" >&2
            return 1
        fi
        if ! rg -q 'error: Solution has type Nat, expected' "$scratch/wrong_$entry_module.log"; then
            cat "$scratch/wrong_$entry_module.log" >&2
            return 1
        fi
        printf 'PASS %s Contract signature and wrong-type control\n' "$5"
    fi
    if rg -q '^[[:space:]]*@\[[^]]*\bendpoint\b' "$scratch/entry_solution.lean"; then
        printf '%s\n' "$entry_source" >> "$checked_endpoint_paths"
    fi
}

for module in C202 C209 C202C209SidecarChecks; do
    "$lean" -DwarningAsError=true -o "$scratch/$module.olean" "$module.lean"
    set -- "$@" "$module.lean"
done
source_binding_tool="$repo/ENGINE_STUDIO_C200/PROCESSORS_C204/c202_c209_source_extractor.py"
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; raise SystemExit(sys.version_info < (3, 11))'; then
    printf '%s\n' 'C202/C209 source evidence requires Python 3.11+ standard library.' >&2
    exit 1
fi
python3 "$source_binding_tool" extract --repo "$repo" --output "$scratch/c202_c209_source_evidence.json"
python3 "$source_binding_tool" lean-evidence --evidence "$scratch/c202_c209_source_evidence.json" \
    --output "$scratch/C202C209SourceEvidence.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/C202C209SourceEvidence.lean"
set -- "$@" "$scratch/C202C209SourceEvidence.lean"
printf '%s\n' 'PASS exact C202/C209 endpoint source units and canonical sidecars (structural identity only)'
check_entry_manifest "$(beta_atom AN-S-5339)" \
    c202_create_database database_endpoint dbServer create_database server
check_entry_manifest "$(beta_atom AN-S-5340)" \
    c202_open_database database_endpoint dbServer open_database open_connection
check_entry_manifest "$(beta_atom AN-S-5341)" \
    c202_execute_query database_endpoint dbServer execute_query execute_sql
check_entry_manifest "$(beta_atom AN-S-5418)" \
    c202_health database_endpoint dbServer health server
check_entry_manifest "$(beta_atom AN-S-5342)" \
    c209_open_read database_endpoint dbAdapter open_read adapter
check_entry_manifest "$(beta_atom AN-S-5343)" \
    c209_open_write database_endpoint dbAdapter open_write adapter
check_entry_manifest "$(beta_atom AN-S-5344)" \
    c209_read_sql database_endpoint dbAdapter read_sql adapter
check_entry_manifest "$(beta_atom AN-S-5345)" \
    c209_write_sql database_endpoint dbAdapter write_sql adapter
check_entry_manifest "$(beta_atom AN-S-5346)" \
    c209_provision_database database_endpoint dbAdapter provision_database adapter
set -- "$@" "$scratch"/c202_*.lean "$scratch"/c209_*.lean
set -- "$@" "$contract_modules/LocalDatabaseTypes.lean" "$contract_modules/LocalDatabase.lean" \
    "$contract_modules/DbServerContract.lean" \
    "$contract_modules/DbAdapterContract.lean" "$contract_modules/DatabaseSolutionSteps.lean" \
    "$contract_modules/DbServerSolution.lean" "$contract_modules/DbAdapterSolution.lean" \
    "$contract_modules/DatabaseSolutionFixtures.lean" "$contract_modules/DatabaseSolutionReadWriteChecks.lean" \
    "$contract_modules/DatabaseSolutionChecks.lean" "$contract_modules/LocalDatabaseAccessChecks.lean" \
    "$contract_modules/LocalDatabaseContractChecks.lean" \
    "$contract_modules/DatabaseConnectionChecks.lean" "$contract_modules/DatabaseSolutionSignature.lean"
printf '%s\n' 'PASS nine C202 and C209 Endpoint Solutions, signatures and settlement checks'
"$lean" -DwarningAsError=true C202SettlementCases.lean
set -- "$@" C202SettlementCases.lean
if [ -n "$settlement_cases" ]; then
    "$lean" -DwarningAsError=true --run C202SettlementCases.lean "$settlement_cases"
    printf 'Wrote Lean-generated DB settlement cases: %s\n' "$settlement_cases"
fi

c211_entry="$(beta_atom AN-S-5352)"
c217_entry="$(beta_atom AN-S-5364)"
check_entry_manifest "$c211_entry" \
    c211_load foreground_endpoint anechoicLoader load_anechoic Anechoic.AnechoicLoad.solution_type
check_entry_manifest "$c217_entry" \
    c217_projection foreground_endpoint atomProjection publish_atoms_and_relations Anechoic.AtomPublication.Scoped.solution_type
extract_lean_section "$c211_entry" '## Solution' "$scratch/load_solution.lean"
# The older transaction/Runtime fixtures exercise the prior SQL port, not the active C213 validation handoff.
legacy_c217="$project/PROCESSORS_C204/ATOM_AND_RELATION_PROJECTION_C217/09_archived/AN-S-5364@3-SWE-DECLARED_PACKAGE--publish-atoms-and-relations.md"
extract_lean_section "$legacy_c217" '## Solution' "$scratch/projection_solution.lean"
{
    printf '%s\n' 'import SolutionImports' 'import C211' 'import C217' 'import c201_solution' 'import atom_validation_fixtures' \
        'open Anechoic.Foreground Anechoic.AnechoicLoad Anechoic.AtomPublication' \
        'open Anechoic.Programmatic (WatcherAdmission)' 'open Anechoic.LocalDatabase (Connection)'
    cat "$scratch/load_solution.lean" "$scratch/projection_solution.lean" ForegroundPipelineFixtures.lean
} > "$scratch/ForegroundPipelineFixtures.lean"
"$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/ForegroundPipelineFixtures.olean" "$scratch/ForegroundPipelineFixtures.lean"
{
    printf '%s\n' 'import ForegroundPipelineFixtures'
    cat ForegroundPipelineChecks.lean
} > "$scratch/foreground_pipeline.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/foreground_pipeline.lean"
"$lean" -DwarningAsError=true AtomProjectionScopedChecks.lean
set -- "$@" "$scratch/c211_load.lean" "$scratch/c217_projection.lean" \
    "$scratch/ForegroundPipelineFixtures.lean" "$scratch/foreground_pipeline.lean" AtomProjectionScopedChecks.lean
printf '%s\n' 'PASS typed C211 staging, publication transactions, and C217 scoped C213 validation handoff'
for module in C211DatabaseAlignmentFixtures C211LoadCaseFixtures; do
    "$lean" -DwarningAsError=true -o "$scratch/$module.olean" "$module.lean"
    set -- "$@" "$module.lean"
done
"$lean" -DwarningAsError=true C211DatabaseAlignmentChecks.lean
set -- "$@" C211DatabaseAlignmentChecks.lean
printf '%s\n' 'PASS C211 staging against C209/C202 formal admission and settlement'
"$lean" -DwarningAsError=true --run C211LoadCases.lean "$scratch/c211-load-cases.json"
c211_tests="$repo/ENGINE_STUDIO_C200/SOURCE_LOADERS_C203/ANECHOIC_LOADER_C211/ANECHOIC_LOADER_C211__tests"
python3 -B "$c211_tests/c211_generated.py" "$c211_entry" "$scratch/c211-load-cases.json"
python3 -B "$c211_tests/c211_validation_controls.py" "$c211_entry" "$scratch/c211-load-cases.json" \
    --lean "$lean"
if [ -n "$c211_load_cases" ]; then
    cp "$scratch/c211-load-cases.json" "$c211_load_cases"
    printf 'Wrote Lean-generated C211 load cases: %s\n' "$c211_load_cases"
fi
set -- "$@" C211LoadCases.lean

loader_manifest="$(beta_atom AN-S-5310)"
extract_lean_section "$loader_manifest" '## Formal Identity' "$scratch/source_loader_identity.lean"
extract_lean_section "$loader_manifest" '## Formal Access' "$scratch/source_loader_access.lean"
extract_lean_section "$loader_manifest" '## Formal Contract' "$scratch/source_loader_contract.lean"
extract_lean_section "$loader_manifest" '## Formal Solution' "$scratch/source_loader_startup.lean"
{
    printf '%s\n' 'import SolutionEntry' 'import RuntimeChecks' 'import RuntimeWatcher' 'import ForegroundPipelineFixtures'
    awk '/^import /' "$scratch/source_loader_identity.lean" "$scratch/source_loader_startup.lean"
    awk '!/^import /' "$scratch/source_loader_identity.lean"
    emit_split_contract "$scratch/source_loader_access.lean" "$scratch/source_loader_contract.lean" \
        start_loaders stop_loaders
    awk '!/^import /' "$scratch/source_loader_startup.lean"
    cat SourceLoaderStartupChecks.lean
    printf '%s\n' 'run_cmd FormalSpec.check_endpoint_solutions (some (direct_endpoints.map fun endpoint => endpoint.2.name))'
} > "$scratch/checked_source_loader_startup.lean"
check_component_imports "$scratch/source_loader_startup.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/checked_source_loader_startup.lean"
set -- "$@" "$scratch/checked_source_loader_startup.lean"
printf '%s\n' "$loader_manifest" >> "$checked_endpoint_paths"
printf '%s\n' 'PASS C203 Active loader lifecycle Solution'

set -- "$@" ProjectionSqlFixture.lean
"$lean" -DwarningAsError=true --run ProjectionSqlFixture.lean > "${STAGE_ONE_SQL_PROJECTION_RECEIPT:-/dev/null}"
printf '%s\n' 'PASS typed SQL Atom publication, basis guards, and layout plans'

c204_entry="$(beta_atom AN-S-5354)"
check_entry_manifest "$c204_entry" \
    c204_prepare_schema foreground_endpoint processors prepare_schema Anechoic.SchemaInstallation.Owned.solution_type
# The whole-catalog and legacy Bootstrap fixtures are version-pinned regression tests.
legacy_schema="$project/PROCESSORS_C204/09_archived/AN-S-5354@2-SWE-DECLARED_PACKAGE--prepare-schema.md"
extract_lean_section "$legacy_schema" '## Solution' "$scratch/prepare_schema_solution.lean"
if [ -n "${STAGE_ONE_SQL_RECEIPT-}" ]; then
    python3 "$root/stage_one_ddl.py" "$project" --duckdb > "$scratch/owner_ddl.lean"
else
    python3 "$root/stage_one_ddl.py" "$project" > "$scratch/owner_ddl.lean"
fi
{
    printf '%s\n' 'import SolutionEntry' 'import C204' \
        'open Anechoic.Foreground Anechoic.SchemaInstallation'
    cat "$scratch/prepare_schema_solution.lean" "$scratch/owner_ddl.lean" SchemaInstallationChecks.lean
} > "$scratch/schema_installation.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/schema_installation.lean"
set -- "$@" "$scratch/c204_prepare_schema.lean" "$scratch/schema_installation.lean"
if [ -n "${STAGE_ONE_SQL_RECEIPT-}" ]; then
    cp "$scratch/schema_installation.lean" "$scratch/catalog_statements.lean"
    cat >> "$scratch/catalog_statements.lean" <<'EOF'

def main : IO Unit := do
  let .ok checked := (validate_catalog fixture_catalog "trace").result
    | throw (IO.userError "Expected validated Stage 1 catalog")
  IO.println (Lean.toJson ((catalog_statements checked).map (·.sql))).compress
EOF
    "$lean" --root="$scratch" --run "$scratch/catalog_statements.lean" > "$STAGE_ONE_SQL_RECEIPT"
fi
for check in OwnedSchemaAdmissionChecks.lean OwnedSchemaSettlementChecks.lean CanonSchemaAdmissionChecks.lean OwnedCanonViewChecks.lean; do
    "$lean" -DwarningAsError=true "$check"
    set -- "$@" "$check"
done
printf '%s\n' 'PASS owner-scoped C204 setup and C201 receipt checks; legacy catalog regression'

c210_open_ro="$(beta_atom AN-S-5347)"
c210_open_rw="$(beta_atom AN-S-5348)"
c210_find="$(beta_atom AN-S-5349)"
c210_read="$(beta_atom AN-S-5350)"
c210_apply="$(beta_atom AN-S-5351)"
check_entry_manifest "$c210_open_ro" \
    c210_open_read file_endpoint fileAdapter open_file_read open_read_type
check_entry_manifest "$c210_open_rw" \
    c210_open_write file_endpoint fileAdapter open_file_write open_read_type
check_entry_manifest "$c210_find" \
    c210_find file_endpoint fileAdapter find_files open_read_type
check_entry_manifest "$c210_read" \
    c210_read file_endpoint fileAdapter read_file open_read_type
check_entry_manifest "$c210_apply" \
    c210_apply file_endpoint fileAdapter apply_file_effects apply_type
{
    printf '%s\n' 'import SolutionEntry' 'import C210' \
        'open FormalSpec Anechoic.LocalFiles Anechoic.Programmatic'
    for file_entry in "$c210_open_ro" "$c210_open_rw" "$c210_find" "$c210_read" "$c210_apply"; do
        extract_lean_section "$file_entry" '## Solution' "$scratch/file_solution.lean"
        cat "$scratch/file_solution.lean"
    done
    cat FileAdapterSolutionChecks.lean
} > "$scratch/file_adapter_checks.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/file_adapter_checks.lean"
set -- "$@" "$scratch"/c210_*.lean "$scratch/file_adapter_checks.lean"
printf '%s\n' 'PASS typed C210 File Adapter authorization and settlement checks'

for module in CanonAtomInputs CanonBuildRun CanonModelEndpoint; do
    "$lean" -DwarningAsError=true -o "$scratch/$module.olean" "$module.lean"
    set -- "$@" "$module.lean"
done

c213_endpoint="$(beta_atom AN-S-5359)"
check_entry_manifest "$c213_endpoint" c213_endpoint endpoint projectModel build_model
c213_bootstrap="$(beta_atom AN-S-5416)"
check_entry_manifest "$c213_bootstrap" \
    c213_bootstrap bootstrap_seed projectModel bootstrap_model Anechoic.BootstrapModel.solution_type
legacy_runtime="$project/09_archived/AN-S-5308@4-SWE-COMPONENT_MANIFEST--declare-engine-runtime.md"
extract_lean_section "$legacy_runtime" '## Formal Solution' "$scratch/c201_legacy_bootstrap.lean"
"$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/c201_legacy_bootstrap.olean" "$scratch/c201_legacy_bootstrap.lean"
{
    printf '%s\n' 'import SolutionEntry' 'import C201' 'import CanonAttemptFixtures' 'import c201_legacy_bootstrap' \
        'open FormalSpec Anechoic.Programmatic Anechoic.Foreground Anechoic.BootstrapModel Anechoic.SchemaInstallation'
    cat "$scratch/prepare_schema_solution.lean"
    extract_lean_section "$c213_bootstrap" '## Solution' "$scratch/bootstrap_solution.lean"
    cat "$scratch/bootstrap_solution.lean" "$scratch/owner_ddl.lean" SchemaInstallationChecks.lean BootstrapPublicationChecks.lean
} > "$scratch/bootstrap_publication.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/bootstrap_publication.lean"
set -- "$@" "$scratch/bootstrap_publication.lean"
check_entry_manifest "$(beta_atom AN-S-5338)" \
    c201_project_readiness foreground_endpoint engineRuntime project_readiness Anechoic.Programmatic.RuntimeReadiness.solution_type
runtime_admit="$(beta_atom AN-S-5329)"
runtime_start="$(beta_atom AN-S-5330)"
runtime_stop="$(beta_atom AN-S-5331)"
runtime_watcher="$(beta_atom AN-S-5332)"
check_entry_manifest "$runtime_admit" \
    c201_admit_project foreground_endpoint engineRuntime admit_project Anechoic.Programmatic.RuntimeProjectAdmission.solution_type
check_entry_manifest "$runtime_stop" \
    c201_stop_project foreground_endpoint engineRuntime stop_project Anechoic.Programmatic.RuntimeStop.solution_type
check_entry_manifest "$runtime_watcher" \
    c201_attach_watcher foreground_endpoint engineRuntime attach_shared_watcher Anechoic.Programmatic.RuntimeWatcher.solution_type
{
    printf '%s\n' 'import SolutionEntry' 'import C201' 'open FormalSpec Anechoic.Programmatic'
    for atom in "$runtime_admit" "$runtime_stop" "$runtime_watcher"; do
        extract_lean_section "$atom" '## Solution' "$scratch/runtime_solution.lean"
        case "$atom" in
            "$runtime_admit") namespace=RuntimeProjectAdmission ;;
            "$runtime_stop") namespace=RuntimeStop ;;
            "$runtime_watcher") namespace=RuntimeWatcher ;;
        esac
        printf 'open Anechoic.Programmatic.%s in\n' "$namespace"
        cat "$scratch/runtime_solution.lean"
    done
    cat RuntimeEndpointChecks.lean
} > "$scratch/runtime_endpoint_checks.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/runtime_endpoint_checks.lean"
set -- "$@" "$scratch/c201_admit_project.lean" "$scratch/c201_stop_project.lean" \
    "$scratch/c201_attach_watcher.lean" "$scratch/runtime_endpoint_checks.lean"
check_entry_manifest "$runtime_start" \
    c201_start_project foreground_endpoint engineRuntime start_project Anechoic.Programmatic.RuntimeStart.solution_type
{
    printf '%s\n' 'import SolutionEntry' 'import C201' 'open FormalSpec Anechoic.Programmatic' \
        'open Anechoic.Programmatic.RuntimeProjectAdmission (ProjectAdmission)' \
        'open Anechoic.Programmatic.RuntimeProjectAdmission in'
    extract_lean_section "$runtime_admit" '## Solution' "$scratch/runtime_admit_solution.lean"
    cat "$scratch/runtime_admit_solution.lean"
    printf '%s\n' 'open Anechoic.Programmatic.RuntimeStart in'
    extract_lean_section "$runtime_start" '## Solution' "$scratch/runtime_start_solution.lean"
    cat "$scratch/runtime_start_solution.lean" RuntimeStartChecks.lean
} > "$scratch/runtime_start_checks.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/runtime_start_checks.lean"
set -- "$@" "$scratch/c201_start_project.lean" "$scratch/runtime_start_checks.lean"
set -- "$@" CanonOwnedTables.lean
for module in RuntimeHashDiscoveryPerBuilder CanonExecutionMode; do
    "$lean" -DwarningAsError=true -o "$scratch/$module.olean" "$module.lean"
    set -- "$@" "$module.lean"
done
for check in CanonOwnedTablesChecks.lean CanonExecutionModeChecks.lean; do
    "$lean" -DwarningAsError=true "$check"
    set -- "$@" "$check"
done
python3 "$root/canon_ddl_checks.py" "$project" > "$scratch/CanonActiveDdlChecks.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/CanonActiveDdlChecks.lean"
set -- "$@" "$scratch/CanonActiveDdlChecks.lean"
printf '%s\n' 'PASS Canon owner-roster checks against Active DDL (not live builder integration)'
if [ "${ANECHOIC_STUDIO_INCLUDE_DRAFTS:-0}" = 1 ]; then
    check_entry_manifest "$(beta_atom AN-S-5334)" \
        c201_find_pending_work endpoint engineRuntime find_pending_formal_work
    runtime_dispatch="$(beta_atom AN-S-5333)"
    check_entry_manifest "$runtime_dispatch" \
        c201_dispatch_processor foreground_endpoint engineRuntime dispatch_processor Anechoic.Programmatic.RuntimeFormalDispatch.solution_type
    {
        printf '%s\n' 'import SolutionEntry' 'import C201' 'import CanonAttemptFixtures' \
            'open FormalSpec Anechoic.Programmatic' \
            'open Anechoic.Programmatic.RuntimeFormalDispatch in'
        extract_lean_section "$runtime_dispatch" '## Solution' "$scratch/runtime_dispatch_solution.lean"
        cat "$scratch/runtime_dispatch_solution.lean" RuntimeFormalDispatchChecks.lean
    } > "$scratch/runtime_dispatch_checks.lean"
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/runtime_dispatch_checks.lean"
    set -- "$@" "$scratch/c201_find_pending_work.lean" "$scratch/c201_dispatch_processor.lean" "$scratch/runtime_dispatch_checks.lean"
    runtime_reload="$(beta_atom AN-S-5336)"
    check_entry_manifest "$runtime_reload" \
        c201_reload_project_manifest foreground_endpoint engineRuntime reload_project_manifest Anechoic.Programmatic.RuntimeManifestReload.solution_type
    {
        printf '%s\n' 'import SolutionEntry' 'import C201' 'import RuntimeChecks' \
            'open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.RuntimeManifestReload'
        extract_lean_section "$runtime_reload" '## Solution' "$scratch/runtime_reload_solution.lean"
        cat "$scratch/runtime_reload_solution.lean" RuntimeManifestReloadChecks.lean
    } > "$scratch/runtime_reload_checks.lean"
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/runtime_reload_checks.lean"
    set -- "$@" "$scratch/c201_reload_project_manifest.lean" "$scratch/runtime_reload_checks.lean"
fi
printf '%s\n' 'PASS Active Runtime ownership and startup'
set -- "$@" "$scratch/c201_project_readiness.lean"
printf '%s\n' 'PASS legacy bootstrap publication, watcher admission, and readiness regression'

for module in CanonDeclarations CanonBuilder C214 C215 CanonStageFixtures; do
    "$lean" -DwarningAsError=true -o "$scratch/$module.olean" "$module.lean"
    set -- "$@" "$module.lean"
done
check_entry_manifest "$(beta_atom AN-S-5360)" c214_endpoint canon_builder projectStructure compileStructure StructureBuilder StructureBuilderChecks
set -- "$@" "$scratch/c214_endpoint.lean" "$scratch/c214_endpoint_checks.lean"
if [ "${ANECHOIC_STUDIO_INCLUDE_DRAFTS:-0}" = 1 ]; then
    check_entry_manifest "$(beta_atom AN-S-5361)" c215_endpoint canon_builder architecture publishToBeGraph FormalSpecBuilder FormalSpecBuilderChecks
    set -- "$@" "$scratch/c215_endpoint.lean" "$scratch/c215_endpoint_checks.lean"
    {
    printf '%s\n' 'import CanonStageFixtures' 'import RuntimeChecks' 'import CanonModelEndpoint' \
        'import ModelEngineFixtures' 'import AtomProjection' 'import RuntimeFormalDispatch' 'import RuntimeHashDiscovery' \
        'open FormalSpec.Api CanonBuilder' \
        'namespace Stage1StructureSolution' 'open StructureBuilder'
    extract_lean_section "$(beta_atom AN-S-5360)" '## Formal Solution' "$scratch/structure_owner_solution.lean"
    cat "$scratch/structure_owner_solution.lean"
    printf '%s\n' 'end Stage1StructureSolution' 'namespace Stage1ArchitectureSolution' 'open FormalSpecBuilder'
    extract_lean_section "$(beta_atom AN-S-5361)" '## Formal Solution' "$scratch/architecture_owner_solution.lean"
    cat "$scratch/architecture_owner_solution.lean"
    printf '%s\n' 'end Stage1ArchitectureSolution'
    cat CanonOwnerHandoffChecks.lean
    } > "$scratch/checked_canon_owner_handoff.lean"
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/checked_canon_owner_handoff.lean"
    set -- "$@" "$scratch/checked_canon_owner_handoff.lean"
    printf '%s\n' 'PASS Draft Structure and Formal Spec owner handoff checks'
fi
"$lean" -DwarningAsError=true -o "$scratch/RealizationConformance.olean" RealizationConformance.lean
"$lean" -DwarningAsError=true RealizationConformanceChecks.lean
python3 "$repo/ENGINE_STUDIO_C200/PROCESSORS_C204/source_binding_fixture.py" --lean > "$scratch/real_code_bindings.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/real_code_bindings.lean"
set -- "$@" RealizationConformance.lean RealizationConformanceChecks.lean "$scratch/real_code_bindings.lean"
printf '%s\n' 'PASS C214 and C215 acceptance and Spec–Realization source binding checks'

c218_manifest="$(beta_atom AN-S-5325)"
engine="$repo/ENGINE_STUDIO_C200/PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine"
policy="$repo/ENGINE_STUDIO_C200/TOOLS_C205/ATOM_REVISION_LIFECYCLE_TOOLS_C218/CHANGE_ATOM_STATUS/studio_lifecycle_policy.json"
"$lean" --run "$engine/export_lifecycle_policy.lean" --check "$policy"
printf '%s\n' 'PASS Current lifecycle policy matches the compiled C213 Model'
extract_lean_section "$c218_manifest" '## Component Contract' "$scratch/AtomLifecycleContract.lean"
check_component_imports "$scratch/AtomLifecycleContract.lean"
"$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/AtomLifecycleContract.olean" "$scratch/AtomLifecycleContract.lean"
cp "$root/AtomLifecycleSolution.lean" "$scratch/AtomLifecycleSolution.lean"
check_component_imports "$scratch/AtomLifecycleSolution.lean"
"$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/AtomLifecycleSolution.olean" "$scratch/AtomLifecycleSolution.lean"
for module in ReleaseAuthoringPlan ReleaseDerivedAuthoring; do
    "$lean" -DwarningAsError=true -o "$scratch/$module.olean" "$module.lean"
    set -- "$@" "$module.lean"
done
"$lean" --root="$root" -o "$scratch/C218.olean" "$root/C218.lean"
"$lean" -DwarningAsError=true AtomLifecycleContractChecks.lean
for parent_contract in ProcessorsContract ToolsContract; do
    case "$parent_contract" in
        ProcessorsContract) parent_atom=$(beta_atom AN-S-5311) ;;
        ToolsContract) parent_atom=$(beta_atom AN-S-5312) ;;
    esac
    extract_lean_section "$parent_atom" '## Component Contract' "$scratch/$parent_contract.lean"
    "$lean" --root="$scratch" -DwarningAsError=true -o "$scratch/$parent_contract.olean" "$scratch/$parent_contract.lean"
done
extract_lean_section "$(beta_atom AN-S-5311)" '## Formal Solution' "$scratch/processors_build_provenance.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/processors_build_provenance.lean"
set -- "$@" "$scratch/processors_build_provenance.lean"
printf '%s\n' 'PASS Active C204 build attempt provenance contract'
"$lean" -DwarningAsError=true -o "$scratch/PilotParentChildChecks.olean" PilotParentChildChecks.lean
printf '%s\n' 'PASS Pilot Component Access fits the declared parent limits'
"$lean" -DwarningAsError=true PilotPeerChecks.lean
printf '%s\n' 'PASS Pilot peer calls and adapter import admission'
check_entry_manifest "$(beta_atom AN-S-5366)" \
    c218_create_update lifecycle_endpoint atomLifecycle atom_lifecycle_create_update_atom AtomLifecycle.Solution.Release.solutionType
{
    printf '%s\n' 'import atom_validation_fixtures'
    cat "$scratch/c218_create_update.lean" AtomAuthoringCorrelationChecks.lean
} > "$scratch/authoring_correlation_checks.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/authoring_correlation_checks.lean"
set -- "$@" AtomAuthoringCorrelationChecks.lean
check_entry_manifest "$(beta_atom AN-S-5367)" \
    c218_change_status lifecycle_endpoint atomLifecycle atom_lifecycle_change_atom_status AtomLifecycle.Solution.change_status_type
{
    printf '%s\n' 'import atom_validation_fixtures'
    cat "$scratch/c218_change_status.lean" AtomStatusDestinationChecks.lean
} > "$scratch/status_destination_checks.lean"
"$lean" --root="$scratch" -DwarningAsError=true "$scratch/status_destination_checks.lean"
set -- "$@" AtomStatusDestinationChecks.lean
set -- "$@" "$contract_modules/ModelEngineContract.lean" \
    "$scratch/c213_endpoint.lean" "$scratch/c213_bootstrap.lean" \
    "$scratch/AtomLifecycleContract.lean" "$scratch/AtomLifecycleSolution.lean" \
    "$scratch/c218_create_update.lean" "$scratch/c218_change_status.lean" \
    AtomLifecycleContractChecks.lean PilotParentChildChecks.lean PilotPeerChecks.lean \
    "$scratch/ProcessorsContract.lean" "$scratch/ToolsContract.lean" \
    "$root/../policy-library/FormalSpecBackend.lean" "$root/../policy-library/EndpointAccess.lean" \
    "$root/../policy-library/EndpointContracts.lean" \
    "$root/../policy-library/ParentChildContracts.lean" \
    "$root/../policy-library/PeerContracts.lean" "$root/../policy-library/IsolatedContractChecks.lean" \
    "$root/../policy-library/ParentChildContractChecks.lean" "$root/../policy-library/PeerContractChecks.lean" \
    "$root/../policy-library/ReplyTraitChecks.lean" \
    "$root/../policy-library/SolutionEntry.lean" \
    "$root/../policy-library/SolutionEntryChecks.lean" \
    "$root/../policy-library/ModelCompilerSolution.lean" "$root/../policy-library/ModelCompilerRecords.lean" \
    "$root/../policy-library/SpecConsistency.lean" "$root/../policy-library/PilotGuarantees.lean" \
    "$root/../policy-library/ModelEngineFixtures.lean" "$root/../policy-library/ModelEngineChecks.lean"
printf '%s\n' 'PASS C213 and C218 Component Contracts and Endpoint Drafts'

for module in Stage1ToolFrontier Stage1BackendSolution Stage1BackendEndpoints \
    Stage1McpSolution Stage1McpContracts WorkbenchResultState ReleaseQueryHandoff ReleaseCandidateRouting \
    ReleaseBackendContracts C206 ReleaseCandidateGateway ReleaseGatewayContracts C207 \
    ReleaseQueryOwnerSolution C221 ReleaseToolStartup ReleaseToolCoverage ReleaseEffectTrace; do
    "$lean" -DwarningAsError=true -o "$scratch/$module.olean" "$module.lean"
    set -- "$@" "$module.lean"
done
for atom_id in AN-S-5313 AN-S-5314 AN-S-5328; do
    atom=$(beta_atom "$atom_id")
    name=$(basename "$atom" .md)
    extract_lean_section "$atom" '## Component Contract' "$scratch/$name.lean"
    check_component_imports "$scratch/$name.lean"
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/$name.lean"
    set -- "$@" "$scratch/$name.lean"
done
"$lean" -DwarningAsError=true Stage1ToolPeerChecks.lean
"$lean" -DwarningAsError=true ReleaseToolCoverage.lean
"$lean" -DwarningAsError=true ReleaseQueryHandoffChecks.lean
"$lean" -DwarningAsError=true ReleaseCandidateRoutingChecks.lean
"$lean" -DwarningAsError=true ReleaseCandidateGatewayChecks.lean
"$lean" -DwarningAsError=true ReleaseGatewayPeerChecks.lean
"$lean" -DwarningAsError=true ReleaseQueryOwnerChecks.lean
"$lean" -DwarningAsError=true ReleaseToolStartupChecks.lean
"$lean" -DwarningAsError=true ReleaseAuthoringPlanChecks.lean
check_entry_manifest "$(beta_atom AN-S-5382)" c221_query_run gateway_endpoint workbench query_run \
    Anechoic.Programmatic.Endpoint.ReleaseQuery.queryOwnerSolutionType
set -- "$@" "$scratch/c221_query_run.lean" Stage1ToolPeerChecks.lean ReleaseToolCoverage.lean ReleaseQueryHandoffChecks.lean \
    ReleaseCandidateRoutingChecks.lean ReleaseCandidateGatewayChecks.lean ReleaseGatewayPeerChecks.lean \
    ReleaseQueryOwnerChecks.lean ReleaseToolStartupChecks.lean ReleaseAuthoringPlanChecks.lean
check_entry_manifest "$(beta_atom AN-S-5370)" \
    c206_tool_catalog gateway_endpoint apiBackend tool_catalog Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate.catalogSolutionType
check_entry_manifest "$(beta_atom AN-S-5371)" \
    c206_invoke_tool gateway_endpoint apiBackend invoke_tool Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate.invokeSolutionType
check_entry_manifest "$(beta_atom AN-S-5373)" \
    c206_health gateway_endpoint apiBackend health Anechoic.Programmatic.Endpoint.Stage1.backend_health_type
check_entry_manifest "$(beta_atom AN-S-5377)" \
    c207_mcp_list_tools gateway_endpoint mcp mcp_list_tools Anechoic.Programmatic.Endpoint.Stage1.mcp_catalog_type
check_entry_manifest "$(beta_atom AN-S-5378)" \
    c207_mcp_call_tool gateway_endpoint mcp mcp_call_tool Anechoic.Programmatic.Endpoint.Stage1.mcp_invoke_type
check_entry_manifest "$(beta_atom AN-S-5419)" \
    c207_health foreground_endpoint mcp health Anechoic.Programmatic.Endpoint.Stage1.mcp_health_type
set -- "$@" "$scratch"/c206_*.lean "$scratch"/c207_*.lean
printf '%s\n' 'PASS typed Active C206/C207 MVP routes and peer calls'
stage1_effect_cases_output=${stage1_effect_cases:-"$scratch/stage1_mcp_effect_cases.json"}
sh "$root/export_stage1_effect_cases.sh" "$lean" "$scratch" "$stage1_effect_cases_output"

while IFS= read -r atom; do
    [ "$atom" != "$loader_manifest" ] || continue
    name=$(basename "$atom" .md)
    extract_lean_section "$atom" '## Component Contract' "$scratch/$name.lean"
    "$lean" --root="$scratch" -DwarningAsError=true "$scratch/$name.lean"
    set -- "$@" "$scratch/$name.lean"
done < "$scratch/contract-check/component_contract_paths.txt"
printf '%s\n' 'PASS selected Component Contracts'

LC_ALL=C sort "$checked_endpoint_paths" > "$scratch/checked_endpoints.sorted"
LC_ALL=C sort "$scratch/contract-check/marked_endpoint_paths.txt" > "$scratch/marked_endpoints.sorted"
diff -u "$scratch/marked_endpoints.sorted" "$scratch/checked_endpoints.sorted"
printf '%s\n' "PASS every marked Endpoint Solution has its own checked Manifest"

checks='EpicPromotionChecks RebuildRetirementChecks RouteChecks FileChecks DatabaseChecks CatalogBindingChecks PublicAdmissionChecks LoaderChecks AnalysisProjectionChecks WorkbenchBindingChecks WorkbenchReplyChecks WorkbenchReplyBindingChecks StorageSqlChecks PipelineExecutionChecks ComponentWiring EndpointAdmissionChecks InvokeToolBinding Stage1HashRoutingChecks'
for m in $checks; do
    "$lean" "$m.lean"
    set -- "$@" "$m.lean"
done
"$lean" --run ContractChecks.lean
"$lean" --run ErrorPolicyChecks.lean
"$lean" -DwarningAsError=true CanonBuilderChecks.lean
set -- "$@" CanonBuilderChecks.lean
"$lean" --root="$base" --run "$base/StatementLimit.lean" "$@" ContractChecks.lean ErrorPolicyChecks.lean

if [ -n "$contract_comparison" ]; then
    "$lean" -DwarningAsError=true --run CanonComparison.lean "$contract_comparison"
fi
