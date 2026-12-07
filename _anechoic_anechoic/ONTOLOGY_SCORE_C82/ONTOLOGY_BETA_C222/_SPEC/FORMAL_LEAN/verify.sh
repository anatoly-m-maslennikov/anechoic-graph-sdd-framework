#!/bin/sh
set -eu

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
    printf '%s\n' 'Usage: sh verify.sh /absolute/path/to/lean [/absolute/path/to/tree.json]' >&2
    exit 2
fi

lean=$1
if [ "$#" -eq 2 ]; then
    output=$2
    case "$output" in /*) ;; *) output="$PWD/$output" ;; esac
fi
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
if [ "$#" -eq 2 ]; then
    export ANECHOIC_MODEL_TREE_OUTPUT="$scratch/model-tree.json"
else
    unset ANECHOIC_MODEL_TREE_OUTPUT
fi
export LEAN_PATH="$scratch"
export PATH="$(dirname -- "$lean"):$PATH"
cd "$root"
shasum -a 256 -c SHA256SUMS >/dev/null
"$lean" --version

check_lean() {
    "$lean" -DwarningAsError=true -Dlinter.unusedVariables=true "$@"
}

check_lean -o "$scratch/manifest_source_checks.olean" manifest_source_checks.lean
check_lean -o "$scratch/anechoic_model_base.olean" anechoic_model_base.lean
check_lean -o "$scratch/relation_catalog.olean" relation_catalog.lean
check_lean -o "$scratch/model_manifests.olean" model_manifests.lean
check_lean -o "$scratch/model_tree.olean" model_tree.lean
check_lean -o "$scratch/entity_validation.olean" entity_validation.lean
check_lean -o "$scratch/model_ownership_checks.olean" model_ownership_checks.lean
check_lean entity_validation_checks.lean
if [ "$#" -eq 2 ]; then
    mv -- "$ANECHOIC_MODEL_TREE_OUTPUT" "$output"
fi
printf '%s\n' 'PASS Ontology Beta Lean Model and all 52 Relation Manifests'
