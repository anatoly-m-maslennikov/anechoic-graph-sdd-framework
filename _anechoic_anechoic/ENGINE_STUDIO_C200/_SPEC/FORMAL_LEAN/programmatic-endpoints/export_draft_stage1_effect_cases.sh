#!/bin/sh
# Draft-only pre-promotion evidence. This never feeds the Stage 1 release gate.
set -eu

case "$#" in
    8) ;;
    *) printf '%s\n' 'Usage: sh export_draft_stage1_effect_cases.sh LEAN COMPILED_FORMAL_PACKAGE STUDIO_ATOMS OUTPUT_JSON C207_DRAFT C206_DRAFT C221_DRAFT C210_DRAFT' >&2; exit 2 ;;
esac

lean=$1
package=$2
studio=$3
output=$4
c207=$5
c206=$6
c221=$7
c210=$8
case "$output" in
    /*) ;;
    *) printf '%s\n' 'OUTPUT_JSON must be an absolute path.' >&2; exit 2 ;;
esac
package=$(CDPATH='' cd -- "$package" && pwd -P)
studio=$(CDPATH='' cd -- "$studio" && pwd -P)
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
for artifact in ReleaseToolCoverage.olean ReleaseEffectTrace.olean ActiveEndpointSources.olean; do
    if [ ! -f "$package/$artifact" ]; then
        printf '%s\n' "Compiled formal package is missing $artifact: $package" >&2
        exit 1
    fi
done

scratch=$(mktemp -d "${TMPDIR:-/tmp}/draft-stage1-effect-cases.XXXXXX")
trap 'rm -rf "$scratch"' EXIT
# These Draft-only checks establish the 4096-byte branch and the typed C221
# owner composition. They do not promote a Draft route or run a release gate.
export LEAN_PATH="$package:$root${LEAN_PATH:+:$LEAN_PATH}"
for module in DraftQueryRunResultDelivery DraftQueryRunResultDeliveryChecks \
    DraftQueryRunOwnerSolution DraftQueryRunOwnerSolutionChecks DraftMcpCallToolResultDelivery \
    DraftC206SplitDeliveryIntegration; do
    "$lean" -DwarningAsError=true "$root/$module.lean"
done
# The base remains the checked Active five-case export; Python adds precisely
# one Draft branch only after exact Draft carrier bytes pass validation.
sh "$root/export_stage1_effect_cases.sh" "$lean" "$package" "$scratch/active.json"
python3 "$root/draft_stage1_effect_cases.py" \
    --studio-root "$studio" --base "$scratch/active.json" --output "$output" \
    --draft-source "mcp=$c207" \
    --draft-source "backend=$c206" \
    --draft-source "provider=$c221" \
    --draft-source "file_adapter=$c210"
