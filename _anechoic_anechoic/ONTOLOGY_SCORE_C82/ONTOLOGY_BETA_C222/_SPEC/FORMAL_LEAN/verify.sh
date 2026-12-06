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
export LEAN_PATH="$scratch"
export PATH="$(dirname -- "$lean"):$PATH"
cd "$root"
shasum -a 256 -c SHA256SUMS >/dev/null
"$lean" --version
"$lean" -o "$scratch/relation_catalog.olean" relation_catalog.lean
"$lean" model_manifests.lean
printf '%s\n' 'PASS Ontology Beta Lean Model and all 52 Relation Manifests'
