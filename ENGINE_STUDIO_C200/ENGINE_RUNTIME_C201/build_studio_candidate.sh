#!/bin/sh
# Run from the repo root. Static and the host tool/effect gate precede Docker.
set -eu
unset ANECHOIC_STUDIO_INCLUDE_DRAFTS
[ "$#" -eq 4 ] || { echo 'Usage: sh build_studio_candidate.sh HOST_PACKAGE LINUX_CANON_CONTEXT IMAGE EVIDENCE_DIRECTORY' >&2; exit 2; }
studio=LAYER_4_ENGINE_STUDIO_C14
runtime=ENGINE_STUDIO_C200
root=$(pwd -P)
[ "$(git rev-parse --show-toplevel)" = "$root" ] || { echo 'Run from the source checkout root' >&2; exit 2; }
revision=$(git rev-parse --verify HEAD)
changes=$(git status --porcelain --untracked-files=normal)
[ -z "$changes" ] || { echo 'Use a clean committed checkout for the Studio release candidate' >&2; exit 2; }
engine_python=$(command -v "${ENGINE_PYTHON:-"$root/$studio/.venv-dev/bin/python"}")
case "$engine_python" in /*) ;; *) engine_python="$root/$engine_python" ;; esac
host_package=$(cd "$1" && pwd -P)
context=$(cd "$2" && pwd -P)
mkdir "$4"
evidence=$(cd "$4" && pwd -P)
printf '%s\n' "$revision" > "$evidence/source.revision"
git archive --format=tar.gz --output="$evidence/source.tar.gz" "$revision"
# Populate Git metadata only. Static inventory and prose checks need the
# pinned index and history; the worktree comes from the actual build archive.
git clone -q --shared --no-checkout --no-tags "$root" "$evidence/source"
git -C "$evidence/source" update-ref --no-deref HEAD "$revision"
git -C "$evidence/source" read-tree "$revision"
tar -xzf "$evidence/source.tar.gz" -C "$evidence/source"
cd "$evidence/source"
verify_source_tree() {
    actual_revision=$(git rev-parse --verify HEAD) || exit 2
    actual_changes=$(git status --porcelain --untracked-files=normal) || exit 2
    if [ "$actual_revision" != "$revision" ] || [ -n "$actual_changes" ]; then
        echo 'Frozen Studio candidate differs from its pinned source revision' >&2
        exit 2
    fi
}
monotonic_ms() {
    "$engine_python" -B -c 'from time import monotonic_ns; print(monotonic_ns() // 1_000_000)'
}
record_elapsed() {
    finished=$(monotonic_ms)
    printf '%s\n' "$((finished - $2))" > "$evidence/$1.elapsed-ms"
}
verify_source_tree
rc=0
static_started=$(monotonic_ms)
PYTHONPATH="$PWD/LAYER_5_QUALITY_ASSURANCE_C223" \
    "$engine_python" -B -m LAYER_1_TEST_GATES_C96.language_checks.studio_resource_caps \
    > "$evidence/static-resource-caps.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/static-resource-caps.exit"
if [ "$rc" -ne 0 ]; then
    printf '%s\n' "Studio resource cap Static gate failed; image build not started. See $evidence/static-resource-caps.log" >&2
    exit "$rc"
fi
frontend="$studio/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_FRONTEND"
if [ -f "$frontend/package-lock.json" ]; then
    npm --prefix "$frontend" ci --no-audit --no-fund > "$evidence/static-node.log" 2>&1 || rc=$?
    printf '%s\n' "$rc" > "$evidence/static-node.exit"
    if [ "$rc" -ne 0 ]; then
        printf '%s\n' "Static parser dependencies could not be installed; see $evidence/static-node.log" >&2
        exit "$rc"
    fi
    verify_source_tree
fi
PYTHONPATH="$PWD:$PWD/$studio:$PWD/LAYER_5_QUALITY_ASSURANCE_C223:$PWD/LAYER_6_RELEASE_C27" \
    C46_FORMAL_PYTHON="$engine_python" \
    "$engine_python" -B -m LAYER_1_TEST_GATES_C96.test_suite__pub --phase static --studio-source-scope \
    > "$evidence/static.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/static.exit"
record_elapsed static "$static_started"
if [ "$rc" -ne 0 ]; then
    printf '%s\n' "Studio Static gate failed; image build not started. See $evidence/static.log" >&2
    exit "$rc"
fi
formal_endpoints="$PWD/_anechoic_anechoic/$runtime/_SPEC/FORMAL_LEAN/programmatic-endpoints"
effect_cases="$evidence/stage1-effect-cases.json"
spec_started=$(monotonic_ms)
PATH="$(dirname "$engine_python"):$PATH" \
    PYTHONPATH="$PWD:$PWD/$studio:$PWD/$runtime/PROCESSORS_C204" \
    ANECHOIC_STUDIO_RELEASE_SPEC=1 ANECHOIC_STAGE1_EFFECT_CASES="$effect_cases" \
    sh "$formal_endpoints/verify.sh" "$host_package/lean/bin/lean" "" \
    "$host_package/model-package" > "$evidence/release-spec.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/release-spec.exit"
record_elapsed release-spec "$spec_started"
if [ "$rc" -ne 0 ] || [ ! -s "$effect_cases" ]; then
    printf '%s\n' "Studio release Spec did not produce passing effect cases; see $evidence/release-spec.log" >&2
    [ "$rc" -eq 0 ] || exit "$rc"
    exit 2
fi
verify_source_tree
native_cases="$evidence/stage1-native-startup-cases.json"
PYTHONPATH="$PWD" \
    "$engine_python" -B -m "$runtime.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.startup_release_cases" \
    --project-root "$PWD" --output "$native_cases" > "$evidence/native-case-generation.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/native-case-generation.exit"
if [ "$rc" -ne 0 ] || [ ! -s "$native_cases" ]; then
    printf '%s\n' "Studio native case generation failed; see $evidence/native-case-generation.log" >&2
    [ "$rc" -eq 0 ] || exit "$rc"
    exit 2
fi
PYTHONPATH="$PWD:$PWD/LAYER_5_QUALITY_ASSURANCE_C223" \
    "$engine_python" -B - "$effect_cases" "$native_cases" \
    > "$evidence/case-source-bindings.log" 2>&1 <<'PY' || rc=$?
import sys
from pathlib import Path

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.stage1_effect_cases import Stage1EffectCases
from LAYER_1_TEST_GATES_C96.functional_process_suite import generated_cases

try:
    root = Path.cwd()
    effect = Stage1EffectCases.load(Path(sys.argv[1]))
    carriers = effect.verify_current_carriers(root / "_anechoic_anechoic/ENGINE_STUDIO_C200")
    native = generated_cases(root, Path(sys.argv[2]))
except (OSError, ValueError) as error:
    sys.exit(f"Invalid Active Spec case sources: {error}")
print(f"PASS {len(effect.cases)} MCP cases bound to {carriers} Active carriers; {len(native)} current native cases")
PY
printf '%s\n' "$rc" > "$evidence/case-source-bindings.exit"
if [ "$rc" -ne 0 ]; then
    echo "Studio case source binding failed; see $evidence/case-source-bindings.log" >&2
    exit "$rc"
fi
host_started=$(monotonic_ms)
PYTHONPATH="$PWD:$PWD/$runtime/PROCESSORS_C204" \
    DYLD_LIBRARY_PATH="${STUDIO_HOST_DYLD_LIBRARY_PATH:-${DYLD_LIBRARY_PATH-}}" \
    "$engine_python" -B -m "$runtime.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.local_mcp_tool_gate" \
    "$host_package" "$evidence/local-tools" --effect-cases "$effect_cases" \
    > "$evidence/local-tools.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/local-tools.exit"
record_elapsed local-tools "$host_started"
if [ "$rc" -ne 0 ] || [ ! -s "$evidence/local-tools/verified-effect-cases.json" ]; then
    printf '%s\n' "Studio pre-build tool gate failed or lacks verified cases; image build not started. See $evidence/local-tools.log" >&2
    [ "$rc" -eq 0 ] || exit "$rc"
    exit 2
fi
if ! "$engine_python" -B - "$effect_cases" "$evidence/local-tools/verified-effect-cases.json" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

try:
    raw = Path(sys.argv[1]).read_bytes()
    plan = json.loads(raw)
    receipt = json.loads(Path(sys.argv[2]).read_bytes())
    expected = {
        "schema": plan["schema"],
        "plan_sha256": hashlib.sha256(raw).hexdigest(),
        "verified_case_ids": [case["case_id"] for case in plan["cases"]],
    }
    if receipt != expected:
        raise ValueError("receipt does not match the generated plan")
except (OSError, ValueError, KeyError, TypeError) as error:
    sys.exit(f"Invalid Studio tool/effect receipt: {error}")
PY
then
    exit 2
fi
verify_source_tree
test -f "$context/SHA256SUMS"
parallel_started=$(monotonic_ms)
PYTHONPATH="$PWD:$PWD/LAYER_5_QUALITY_ASSURANCE_C223:$PWD/$runtime/PROCESSORS_C204" \
    DYLD_LIBRARY_PATH="${STUDIO_HOST_DYLD_LIBRARY_PATH:-${DYLD_LIBRARY_PATH-}}" \
    "$engine_python" -B -m LAYER_1_TEST_GATES_C96.functional_process__pub \
    --project-root "$PWD" --c202-binary "$host_package/bin/anechoic-db-kernel" \
    --studio-atoms "$PWD/_anechoic_anechoic/$runtime" --generated-cases "$native_cases" \
    --report "$evidence/functional-process.json" > "$evidence/functional-process.log" 2>&1 &
functional_pid=$!
rc=0
docker --context orbstack build --platform linux/arm64 --progress=plain --target packaged \
    --build-context "studio_canon=$context" --iidfile "$evidence/build.iid" -t "$3" \
    -f "$runtime/ENGINE_RUNTIME_C201/docker/Dockerfile" . \
    > "$evidence/build.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/build.exit"
functional_rc=0
wait "$functional_pid" || functional_rc=$?
printf '%s\n' "$functional_rc" > "$evidence/functional-process.exit"
record_elapsed functional-and-build "$parallel_started"
if [ "$functional_rc" -ne 0 ]; then
    printf '%s\n' "Studio remaining functional gate failed; candidate not accepted. See $evidence/functional-process.log" >&2
    exit "$functional_rc"
fi
[ "$rc" -eq 0 ] || exit "$rc"
if ! PYTHONPATH="$PWD:$PWD/LAYER_5_QUALITY_ASSURANCE_C223" \
    "$engine_python" -B - "$evidence/functional-process.json" "$native_cases" <<'PY'
import json
import sys
from pathlib import Path

from LAYER_1_TEST_GATES_C96.functional_process_suite import checked_manifest

try:
    report = json.loads(Path(sys.argv[1]).read_bytes())
    manifest = checked_manifest(Path.cwd(), Path(sys.argv[2]))
    commands = report["commands"]
    if (
        report["phase"] != "functional-process"
        or report["status"] != "passed"
        or report["exit_code"] != 0
        or not manifest
        or report["checked_manifest"] != manifest
        or [command["name"] for command in commands] != [case["name"] for case in manifest]
        or any(command["status"] != "passed" or command["exit_code"] != 0 for command in commands)
    ):
        raise ValueError("receipt does not verify the registered cases for this checkout")
except (OSError, ValueError, KeyError, TypeError) as error:
    sys.exit(f"Invalid Studio functional-process receipt: {error}")
PY
then
    exit 2
fi
verify_source_tree
built=$(head -1 "$evidence/build.iid")
printf '%s\n' "$built" | grep -Eq '^sha256:[0-9a-f]{64}$'
image_info=$(docker --context orbstack image inspect "$built" \
    --format '{{.Id}} {{.Os}}/{{.Architecture}} {{index .Config.Labels "org.anechoic.runtime.stack"}}')
if [ "$image_info" != "$built linux/arm64 studio" ]; then
    printf '%s\n' 'Built image identity, platform, or Studio label did not match the candidate' >&2
    exit 2
fi
printf '%s\n' "$built" > "$evidence/image.id"
