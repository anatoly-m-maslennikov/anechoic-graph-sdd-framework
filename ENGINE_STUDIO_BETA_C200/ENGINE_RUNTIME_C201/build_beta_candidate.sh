#!/bin/sh
# Run from the repo root. Static and the host tool/effect gate precede Docker.
set -eu
[ "$#" -eq 4 ] || { echo 'Usage: sh build_beta_candidate.sh HOST_PACKAGE LINUX_CANON_CONTEXT IMAGE EVIDENCE_DIRECTORY' >&2; exit 2; }
studio=LAYER_4_ENGINE_STUDIO_C14
beta="ENGINE_STUDIO_BETA_C200"
root=$(pwd -P)
[ "$(git rev-parse --show-toplevel)" = "$root" ] || { echo 'Run from the source checkout root' >&2; exit 2; }
revision=$(git rev-parse --verify HEAD)
changes=$(git status --porcelain --untracked-files=normal)
[ -z "$changes" ] || { echo 'Use a clean committed checkout for the Beta release candidate' >&2; exit 2; }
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
        echo 'Frozen Beta candidate differs from its pinned source revision' >&2
        exit 2
    fi
}
verify_source_tree
rc=0
PYTHONPATH="$PWD/LAYER_5_QUALITY_ASSURANCE_C223" \
    "$engine_python" -B -m LAYER_1_TEST_GATES_C96.language_checks.beta_resource_caps \
    > "$evidence/static-resource-caps.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/static-resource-caps.exit"
if [ "$rc" -ne 0 ]; then
    printf '%s\n' "Beta resource cap Static gate failed; image build not started. See $evidence/static-resource-caps.log" >&2
    exit "$rc"
fi
PYTHONPATH="$PWD:$PWD/$studio:$PWD/LAYER_5_QUALITY_ASSURANCE_C223:$PWD/LAYER_6_RELEASE_C27" \
    "$engine_python" -B -m LAYER_1_TEST_GATES_C96.test_suite__pub --phase static --beta-source-scope \
    > "$evidence/static.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/static.exit"
if [ "$rc" -ne 0 ]; then
    printf '%s\n' "Beta Static gate failed; image build not started. See $evidence/static.log" >&2
    exit "$rc"
fi
PYTHONPATH="$PWD:$PWD/$studio:$PWD/$beta/PROCESSORS_C204" \
    DYLD_LIBRARY_PATH="${BETA_HOST_DYLD_LIBRARY_PATH:-${DYLD_LIBRARY_PATH-}}" \
    "$engine_python" -B -m "$beta.ENGINE_RUNTIME_C201.tests.local_mcp_tool_gate" \
    "$host_package" "$evidence/local-tools" > "$evidence/local-tools.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/local-tools.exit"
if [ "$rc" -ne 0 ]; then
    printf '%s\n' "Beta pre-build tool gate failed; image build not started. See $evidence/local-tools.log" >&2
    exit "$rc"
fi
verify_source_tree
test -f "$context/SHA256SUMS"
rc=0
docker --context orbstack build --platform linux/arm64 --progress=plain --target beta \
    --build-context "beta_canon=$context" --iidfile "$evidence/build.iid" -t "$3" \
    -f "$studio/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/Dockerfile" . \
    > "$evidence/build.log" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$evidence/build.exit"
[ "$rc" -eq 0 ] || exit "$rc"
built=$(head -1 "$evidence/build.iid")
printf '%s\n' "$built" | grep -Eq '^sha256:[0-9a-f]{64}$'
image_id=$(docker --context orbstack image inspect "$built" --format '{{.Id}}')
printf '%s\n' "$image_id" | grep -Eq '^sha256:[0-9a-f]{64}$'
printf '%s\n' "$image_id" > "$evidence/image.id"
