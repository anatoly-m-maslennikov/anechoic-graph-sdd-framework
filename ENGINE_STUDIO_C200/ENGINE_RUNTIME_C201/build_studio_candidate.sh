#!/bin/sh
# Run from the repo root. Static and the host tool/effect gate precede Docker.
set -eu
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
verify_source_tree
rc=0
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
if [ "$rc" -ne 0 ]; then
    printf '%s\n' "Studio Static gate failed; image build not started. See $evidence/static.log" >&2
    exit "$rc"
fi
PYTHONPATH="$PWD:$PWD/$studio:$PWD/$runtime/PROCESSORS_C204" \
    DYLD_LIBRARY_PATH="${STUDIO_HOST_DYLD_LIBRARY_PATH:-${DYLD_LIBRARY_PATH-}}" \
    "$engine_python" -B -m "$runtime.ENGINE_RUNTIME_C201.tests.local_mcp_tool_gate" \
    "$host_package" "$evidence/local-tools" > "$evidence/local-tools.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/local-tools.exit"
if [ "$rc" -ne 0 ]; then
    printf '%s\n' "Studio pre-build tool gate failed; image build not started. See $evidence/local-tools.log" >&2
    exit "$rc"
fi
verify_source_tree
test -f "$context/SHA256SUMS"
rc=0
docker --context orbstack build --platform linux/arm64 --progress=plain --target packaged \
    --build-context "studio_canon=$context" --iidfile "$evidence/build.iid" -t "$3" \
    -f "$runtime/ENGINE_RUNTIME_C201/docker/Dockerfile" . \
    > "$evidence/build.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/build.exit"
[ "$rc" -eq 0 ] || exit "$rc"
built=$(head -1 "$evidence/build.iid")
printf '%s\n' "$built" | grep -Eq '^sha256:[0-9a-f]{64}$'
image_id=$(docker --context orbstack image inspect "$built" --format '{{.Id}}')
printf '%s\n' "$image_id" | grep -Eq '^sha256:[0-9a-f]{64}$'
printf '%s\n' "$image_id" > "$evidence/image.id"
