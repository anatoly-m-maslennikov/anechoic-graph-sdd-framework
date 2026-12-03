#!/bin/sh
set -eu

version=v0.23.0
system=$(uname -s)
case "$system/$(uname -m)" in
    Darwin/arm64)
        target=aarch64-apple-darwin
        digest=84101204e5b8013c9a8d7251766aebdef3e7fa1a3ef040cde44d65b48b8c4056
        ;;
    Darwin/x86_64)
        target=x86_64-apple-darwin
        digest=845ec02452dd233c292be887700ac99a38a697299423081ee0d8ea1a0c961464
        ;;
    Linux/aarch64)
        target=aarch64-unknown-linux-gnu
        digest=00eff3158429b9629abe8748e971f29f99ee53d4cff54a25072cbb15167bdda8
        ;;
    Linux/x86_64)
        target=x86_64-unknown-linux-gnu
        digest=b77993532b253fcbf550996d7716465ec3d734d4e74e7f87bfb65a19add0fb59
        ;;
    *)
        echo "cargo audit requires a Linux or macOS arm64/x86_64 host" >&2
        exit 1
        ;;
esac

repo=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null || :)
if [ -n "$repo" ]; then
    temp_base="$repo/.anechoic_tmp/rust"
    mkdir -p "$temp_base"
else
    temp_base="${TMPDIR:-/tmp}"
fi
dir=$(mktemp -d "$temp_base/anechoic-audit.XXXXXXXX")
trap 'rm -rf "$dir"' EXIT
cd "$dir"
cat > Cargo.lock
test -s Cargo.lock

package="cargo-audit-$target-$version"
release="https://github.com/RustSec/rustsec/releases/download"
curl -fsSL --retry 3 -o "$package.tgz" \
    "$release/cargo-audit%2F$version/$package.tgz"
if [ "$system" = Linux ]; then
    printf '%s  %s\n' "$digest" "$package.tgz" | sha256sum -c
else
    printf '%s  %s\n' "$digest" "$package.tgz" | shasum -a 256 -c
fi
tar -xzf "$package.tgz" "$package/cargo-audit"
# The advisory scan works on hosts without Cargo or its crates.io index.
CARGO_HOME="$dir/cargo" "./$package/cargo-audit" audit --file Cargo.lock \
    --no-yanked
