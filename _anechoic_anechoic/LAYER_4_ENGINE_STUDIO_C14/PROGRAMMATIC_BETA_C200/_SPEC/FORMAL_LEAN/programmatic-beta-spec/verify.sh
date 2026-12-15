#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
    printf '%s\n' 'Usage: sh verify.sh /absolute/path/to/lean' >&2
    exit 2
fi

lean=$1
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
mkdir "$scratch/project"
export LEAN_PATH="$scratch"
export PATH="$(dirname -- "$lean"):$PATH"
cd "$root"
"$lean" --version

foundation='anechoic_model_types compiled_atom_model compiled_model_checks anechoic_model project.compiled_model project.anechoic_model project.anechoic_structure project.anechoic_boundaries project.anechoic_contract project.anechoic_solution'
previous=Lean
for module in $foundation; do
    source=$(printf '%s' "$module" | tr . /)
    imports=$(awk '$1 == "import" { print }' "$source.lean")
    expected="import $previous"
    if [ "$module" = project.anechoic_model ]; then
        expected=$(printf '%s\n' 'import anechoic_model' 'import project.compiled_model')
    fi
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
