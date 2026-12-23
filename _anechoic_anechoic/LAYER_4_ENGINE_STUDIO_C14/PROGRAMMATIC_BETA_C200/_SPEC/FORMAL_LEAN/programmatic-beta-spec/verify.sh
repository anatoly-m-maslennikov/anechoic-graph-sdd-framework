#!/bin/sh
set -eu

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
    printf '%s\n' 'Usage: sh verify.sh LEAN [VERIFIED_C213_PACKAGE]' >&2
    exit 2
fi

lean=$1
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
repo=$(git -C "$root" rev-parse --show-toplevel)
c213_package=${2:-"$repo/LAYER_1_META_ONTOLOGY_C9/.lean-build"}
if [ ! -f "$c213_package/C213.olean" ]; then
    printf '%s\n' "Build the C9 Lean package before verification: $c213_package" >&2
    exit 1
fi
c213_package=$(CDPATH='' cd -- "$c213_package" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
mkdir "$scratch/project"
export LEAN_PATH="$scratch:$c213_package"
lean_dir=$(dirname -- "$lean")
export PATH="$lean_dir:$PATH"
cd "$root"
"$lean" --version

foundation='anechoic_model_types compiled_atom_model compiled_model_checks anechoic_model project.compiled_model project.anechoic_model project.anechoic_structure project.anechoic_boundaries project.anechoic_contract project.anechoic_solution'
previous=Lean
for module in $foundation; do
    source=$(printf '%s' "$module" | tr . /)
    imports=$(awk '$1 == "import" { print }' "$source.lean")
    expected="import $previous"
    case "$module" in
        anechoic_model_types)
            expected=$(printf '%s\n' 'import Lean' \
                'import LAYER_1_LEAN_EDSL_C224.model_declaration_anechoic_lean_edsl_declaration')
            ;;
        compiled_atom_model)
            expected=$(printf '%s\n' "$expected" \
                'import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format' \
                'import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_declaration' \
                'import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_version_declaration' \
                'import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations')
            ;;
        project.anechoic_model)
            expected=$(printf '%s\n' 'import anechoic_model' 'import project.compiled_model' \
                'import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_status_instance_constraint_declaration')
            ;;
    esac
    if [ "$module" = project.anechoic_contract ]; then
        expected=$(printf '%s\n' "import $previous" 'import DatabaseFailure')
    fi
    if [ "$imports" != "$expected" ]; then
        printf '%s must use these imports:\n%s\n' "$module" "$expected" >&2
        exit 1
    fi
    previous=$module
done
printf '%s\n' 'PASS exact foundation import chain'

modules="DatabaseFailure $foundation EnabledProjects DatabaseAuthority DataRoles FormalActivationInputs RuntimeReceipts Runtime Resources Processing FormalWorkHashes Intake FormalAttemptHistory FormalProcessorReceipts Services FileAuthority Manifest MethodStandards HashChecks RuntimeChecks"
checks='AtomModelChecks FormalQueueChronologyChecks FormalActivationChecks ResourceSettingsChecks ServingOwnership TopologyChecks BoundaryChecks IntakeChecks RuntimeChildChecks FormalProcessorChecks ProcessingChecks PipelineRootChecks ServiceChecks'
for module in $modules; do
    source=$(printf '%s' "$module" | tr . /)
    "$lean" -o "$scratch/$source.olean" "$source.lean"
done
for module in $checks; do
    "$lean" "$module.lean"
done

set --
for module in $modules $checks StatementLimit; do
    source=$(printf '%s' "$module" | tr . /)
    set -- "$@" "$source.lean"
done
for module in ModelCompilerManifest ModelCompilerSolution ModelCompilerRecords SpecConsistency PilotGuarantees ModelEngineChecks; do
    set -- "$@" "../policy-library/$module.lean"
done
"$lean" --run StatementLimit.lean "$@"

awk 'BEGIN { for (i = 1; i <= 25; ++i) print "def cap" i " := " i }' > "$scratch/cap.lean"
"$lean" --run StatementLimit.lean "$scratch/cap.lean"
printf '%s\n' 'def cap26 := 26' >> "$scratch/cap.lean"
if "$lean" --run StatementLimit.lean "$scratch/cap.lean" > "$scratch/refusal.log" 2>&1; then
    printf '%s\n' 'Expected refusal for 26 statements' >&2
    exit 1
fi
rg -q '26 authored statements exceed cap 25' "$scratch/refusal.log"

printf '%s\n' 'All modules and controls passed. Statement cap verified at 25 and 26.'
