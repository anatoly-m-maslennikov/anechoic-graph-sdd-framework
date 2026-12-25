#!/bin/sh
# From the repo root, exercise two disposable Projects on the exact local image.
set -eu
case "$#:${4-}" in
    3:|4:--require-tools) ;;
    *) echo 'Usage: sh run_orbstack_smoke.sh IMAGE EVIDENCE_DIRECTORY HOST_PORT [--require-tools]' >&2; exit 2 ;;
esac
image=$1
out=$2
port=$3
shift 3
if [ "$#" -eq 1 ] && ! printf '%s\n' "$image" | grep -Eq '^sha256:[0-9a-f]{64}$'; then
    echo 'Tool-effect smoke requires the full image ID from the candidate build' >&2
    exit 2
fi
name="anechoic-beta-smoke-$$"
studio=LAYER_4_ENGINE_STUDIO_C14
mkdir "$out"
out=$(cd "$out" && pwd -P)
engine_python=${ENGINE_PYTHON:-"$studio/.venv-dev/bin/python"}
fixture="$out/project"
peer="$out/peer"
for root in "$fixture" "$peer"; do
    mkdir -p "$root/_anechoic_anechoic"
    cp AN-S-3037-SWE-PROJECT_DECLARATION--declare-anechoic.md "$root/"
    cp "_anechoic_anechoic/01_TIER_1_ARCHITECTURE/AN-S-3039-SWE-COMPONENT_DECLARATION--declare-engine-studio.md" \
        "$root/_anechoic_anechoic/"
    chmod a+rx "$root" "$root/_anechoic_anechoic"
    chmod a+r "$root/"*.md "$root/_anechoic_anechoic/"*.md
done
printf '%s\n' 'enabled_projects = ["/project", "/peer"]' > "$out/settings.toml"
chmod a+rx "$out"
chmod a+r "$out/settings.toml"
write_mode=,readonly
if [ "$#" -eq 1 ]; then
    chmod a+w "$fixture" "$fixture/_anechoic_anechoic"
    write_mode=
fi
orb() { docker --context orbstack "$@"; }
image_id=$(orb image inspect "$image" --format '{{.Id}}')
[ "$#" -eq 0 ] || [ "$image" = "$image_id" ]
[ "$(orb image inspect "$image_id" --format '{{index .Config.Labels "org.anechoic.runtime.stack"}}')" = beta ]
printf '%s\n' "$image_id" > "$out/image.id"
orb run -d --name "$name" -p "127.0.0.1:$port:8000" \
    --mount "type=bind,source=$fixture,target=/project$write_mode" \
    --mount "type=bind,source=$peer,target=/peer,readonly" \
    --mount "type=bind,source=$out/settings.toml,target=/etc/anechoic/settings.toml,readonly" \
    "$image_id" --settings /etc/anechoic/settings.toml --listen 0.0.0.0 > "$out/container.id"
cleanup() {
    status=0
    if [ "$(orb inspect "$name" --format '{{.State.Running}}')" = true ]; then
        orb stop --time 20 "$name" >/dev/null || status=1
    fi
    orb logs "$name" > "$out/container.log" 2>&1 || status=1
    orb inspect "$name" --format '{{.State.ExitCode}}' > "$out/container.exit" || status=1
    orb rm "$name" > "$out/container.removed" || status=1
    return "$status"
}
trap cleanup EXIT
[ "$(orb inspect "$name" --format '{{.Image}}')" = "$image_id" ]
[ "$(orb port "$name")" = "8000/tcp -> 127.0.0.1:$port" ]
remaining=180
until orb exec "$name" test -s /var/lib/anechoic/session.json; do
    [ "$remaining" -gt 0 ] && [ "$(orb inspect "$name" --format '{{.State.Running}}')" = true ] || exit 1
    sleep 1
    remaining=$((remaining - 1))
done
orb exec "$name" sh -ec '
    test ! -e /workspace/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21
    test ! -e /workspace/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43
    test "$(stat -c %a /var/lib/anechoic/session.json)" = 600
'
"$engine_python" -B -m "ENGINE_STUDIO_BETA_C200.ENGINE_RUNTIME_C201.tests.orbstack_mcp_smoke" \
    "$name" "http://127.0.0.1:$port" --fixture "$fixture" "$@" > "$out/smoke.log" 2>&1
trap - EXIT
cleanup
[ "$(head -1 "$out/container.exit")" = 0 ]
[ "$(grep -c ' C201 INFO start_project done ' "$out/container.log")" -eq 2 ]
grep ' C201 INFO start_shared_services done ' "$out/container.log" >/dev/null
[ "$(grep -c 'Application shutdown complete' "$out/container.log")" -eq 2 ]
cat "$out/smoke.log"
printf '%s\n' 'PASS exact Beta image, one published MCP port, private session, and clean OrbStack shutdown'
