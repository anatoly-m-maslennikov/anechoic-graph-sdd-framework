#!/bin/sh
# Export only from a compiled formal package that contains the checked Active frontier.
set -eu

case "$#" in
    3) ;;
    *) printf '%s\n' 'Usage: sh export_stage1_effect_cases.sh LEAN COMPILED_FORMAL_PACKAGE OUTPUT_JSON' >&2; exit 2 ;;
esac

lean=$1
package=$2
output=$3
case "$output" in
    /*) ;;
    *) printf '%s\n' 'OUTPUT_JSON must be an absolute path.' >&2; exit 2 ;;
esac
package=$(CDPATH='' cd -- "$package" && pwd -P)
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
for artifact in ReleaseToolCoverage.olean ReleaseEffectTrace.olean ActiveEndpointSources.olean; do
    if [ ! -f "$package/$artifact" ]; then
        printf '%s\n' "Compiled formal package is missing $artifact: $package" >&2
        exit 1
    fi
done

tmp=$(mktemp "${TMPDIR:-/tmp}/stage1-effect-cases.XXXXXX")
trap 'rm -f "$tmp" "$tmp.gate"' EXIT
# Do not allow a typecheck-only or manifest-only package to produce an artifact.
# The coverage executable evaluates the Active route, owner handoff, and MCP gate.
# Run the coverage root main, then invoke the named exporter in the compiled package.
# --run would select the imported coverage main instead of the namespaced exporter.
export LEAN_PATH="$package:$root${LEAN_PATH:+:$LEAN_PATH}"
"$lean" --root="$root" --run "$root/ReleaseToolCoverage.lean" >"$tmp.gate"
cat "$tmp.gate"
printf '%s\n' 'import ReleaseEffectTrace' \
    '#eval Anechoic.Programmatic.Endpoint.Stage1.ReleaseEffectTrace.main' | \
    "$lean" --stdin -DwarningAsError=true >"$tmp"
python3 - "$tmp" "$output" <<'PY'
import json
import sys
from pathlib import Path

source, destination = map(Path, sys.argv[1:])
try:
    payload = json.loads(source.read_text(encoding="utf-8"))
except (UnicodeError, json.JSONDecodeError) as error:
    raise SystemExit(f"Expected JSON from the named Stage 1 Spec exporter: {error}") from error
expected_ids = [
    "stage1-query-001",
    "stage1-create-002",
    "stage1-status-003",
    "stage1-revise-004",
    "stage1-copy-005",
]
if payload.get("schema") != "stage1-mcp-effect-cases/v1":
    raise SystemExit("unexpected Stage 1 effect-case schema")
if set(payload) != {"schema", "checked_sources", "cases"} or set(
    payload.get("checked_sources", [])
) != {"ActiveEndpointSources.olean", "ReleaseToolCoverage.olean", "ReleaseEffectTrace.olean"}:
    raise SystemExit("Stage 1 effect cases lack their actual checked formal sources")
cases = payload.get("cases")
if not isinstance(cases, list) or [case.get("case_id") for case in cases] != expected_ids:
    raise SystemExit("Stage 1 effect cases are missing, unordered, or have unstable identifiers")
for case in cases:
    binding = case.get("endpoint_binding")
    if not isinstance(binding, dict) or binding.get("mcp_component") != "C207" or binding.get("backend_component") != "C206":
        raise SystemExit("Stage 1 effect case lacks the checked C207-to-C206 binding")
    provenance = case.get("carrier_provenance")
    if not isinstance(provenance, dict) or set(provenance) != {"mcp", "backend", "provider"}:
        raise SystemExit("Stage 1 effect case lacks exact Active carrier provenance")
    components = {"mcp": binding["mcp_component"], "backend": binding["backend_component"],
                  "provider": binding["provider_component"]}
    identities = []
    for role, component in components.items():
        carrier = provenance[role]
        if not isinstance(carrier, dict) or set(carrier) != {
            "component", "endpoint", "path", "atom_id", "revision", "sha256"
        } or carrier.get("component") != component:
            raise SystemExit("Stage 1 effect case carrier provenance disagrees with its checked route")
        if role != "mcp" and carrier.get("endpoint") != binding[f"{role}_endpoint"]:
            raise SystemExit("Stage 1 effect case carrier endpoint disagrees with its checked route")
        if not all(isinstance(carrier.get(key), str) and carrier[key] for key in
                   ("endpoint", "path", "atom_id", "revision", "sha256")):
            raise SystemExit("Stage 1 effect case carrier provenance is incomplete")
        identities.append((carrier["component"], carrier["endpoint"]))
    if len(identities) != len(set(identities)):
        raise SystemExit("Stage 1 effect case carrier provenance is ambiguous")
    if not all(
        isinstance(case.get(key), list) and all(
            isinstance(value, str) and value for value in case[key]
        )
        for key in ("prior_receipts", "argument_fields")
    ):
        raise SystemExit("Stage 1 effect case lacks generated trace inputs")
with destination.open("x", encoding="utf-8") as result:
    result.write(json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n")
PY
printf '%s\n' "PASS exported checked Stage 1 MCP effect cases: $output"
