#!/bin/sh
set -eu
cd "$(dirname "$0")"

cargo fmt --check
CARGO_BUILD_WARNINGS=deny cargo clippy --locked --release --all-targets
cargo test --locked --release --all-targets
