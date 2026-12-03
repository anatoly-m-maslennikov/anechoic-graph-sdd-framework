#!/bin/sh
set -eu
cd "$(dirname "$0")"
repo=$(git rev-parse --show-toplevel 2>/dev/null || :)
if [ -n "$repo" ]; then
    export CARGO_HOME="${CARGO_HOME:-$repo/.anechoic_build/rust/cargo}"
fi

cargo fmt --check
CARGO_BUILD_WARNINGS=deny cargo clippy --locked --release --all-targets
cargo test --locked --release --all-targets
