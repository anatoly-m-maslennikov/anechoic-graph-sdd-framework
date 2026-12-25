FROM \
    rust:1.100.1-slim-bookworm@sha256:\
e7e97f5b70b6b2ddad4aa07a235d2cf56863618ea254483aebf9e93fbac6f3bc \
    AS rust_build

FROM rust_build AS studio_db_kernel
ARG TARGETARCH
WORKDIR /db-kernel
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates g++ \
    && rm -rf /var/lib/apt/lists/*
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_C115/Cargo.toml \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_C115/Cargo.lock \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_C115/rust-toolchain.toml \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_C115/build.rs ./
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_C115/src ./src
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_C115/native/c202_existing_open ./native/c202_existing_open
RUN --mount=type=cache,target=/usr/local/cargo/registry,sharing=locked \
    --mount=type=cache,id=anechoic-c202-target-${TARGETARCH},target=/db-kernel/target,sharing=locked \
    cargo fetch --locked \
    && set -- /usr/local/cargo/registry/src/*/libduckdb-sys-1.20000.2 \
    && test "$#" -eq 1 \
    && grep -Fxq 'DUCKDB_RELEASE_VERSION=v2.0.0' "$1/.duckdb-release" \
    && grep -Eq '^DUCKDB_RELEASE_URL=https://[^[:space:]]+$' "$1/.duckdb-release" \
    && C202_DUCKDB_SOURCE_PACKAGE="$1" DUCKDB_DOWNLOAD_LIB=1 \
    cargo build --locked --offline --release --features c202-native-open,duckdb-download \
    && install -s target/release/anechoic-db-kernel /anechoic-db-kernel \
    && install -m644 "target/duckdb-download/$(rustc --print host-tuple)/v2.0.0/libduckdb.so" \
    /usr/local/lib/libduckdb.so

FROM \
    python:3.14.7-slim@sha256:\
51dafde81dbdb6ebde285137a295cf18a47ca95234fe388a343719cb97305b3d \
    AS runtime_dependencies
ARG RUNTIME_UID=1000
ARG RUNTIME_GID=1000
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates binutils \
    && rm -rf /var/lib/apt/lists/* \
    && (getent group ${RUNTIME_GID} || groupadd -g ${RUNTIME_GID} anechoic) \
    && useradd -u ${RUNTIME_UID} -g ${RUNTIME_GID} -m -d /home/anechoic \
    anechoic
RUN python -B -m pip install --no-cache-dir --no-compile uv==0.12.18
WORKDIR /workspace
COPY LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/pyproject.toml \
    LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/uv.lock \
    ./LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/
ENV UV_PROJECT_ENVIRONMENT=/opt/venv UV_CACHE_DIR=/tmp/uv-cache
RUN --mount=type=cache,id=anechoic-uv,target=/tmp/uv-cache uv sync --project \
    LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine --locked \
    --no-compile-bytecode --no-default-groups --group runtime
RUN strip --strip-unneeded -o /tmp/cryptography-rust.so \
    /opt/venv/lib/python3.14/site-packages/cryptography/hazmat/bindings/\
_rust.abi3.so \
    && mv /tmp/cryptography-rust.so \
    /opt/venv/lib/python3.14/site-packages/cryptography/hazmat/bindings/\
_rust.abi3.so \
    && apt-get purge -y --auto-remove binutils

FROM runtime_dependencies AS packaged
ARG RUNTIME_UID=1000
ARG RUNTIME_GID=1000
WORKDIR /workspace
RUN --mount=type=cache,id=anechoic-uv,target=/tmp/uv-cache uv sync --project \
    LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine --locked --inexact \
    --no-compile-bytecode --no-default-groups --group runtime --group studio-runtime
LABEL org.anechoic.runtime.stack=studio
ENV PYTHONDONTWRITEBYTECODE=1 \
    PATH=/opt/venv/bin:/usr/local/bin:/usr/bin:/bin \
    PYTHONPATH=/workspace:/workspace/LAYER_4_ENGINE_STUDIO_C14:/workspace/ENGINE_STUDIO_C200/PROCESSORS_C204
COPY --from=studio_canon / /opt/anechoic/
COPY --from=studio_db_kernel /anechoic-db-kernel /opt/anechoic/bin/anechoic-db-kernel
COPY --from=studio_db_kernel /usr/local/lib/libduckdb.so /usr/local/lib/libduckdb.so
COPY ENGINE_STUDIO_C200 ./ENGINE_STUDIO_C200
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS \
    ./LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_ADAPTER \
    ./LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_ADAPTER
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30 \
    ./LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30
COPY LAYER_4_ENGINE_STUDIO_C14/runtime_settings_CS7 ./LAYER_4_ENGINE_STUDIO_C14/runtime_settings_CS7
COPY LICENSE LICENSE.TLDR.md version.toml ./
RUN chmod -R a+rX /opt/anechoic \
    && /sbin/ldconfig \
    && install -d -m 0700 -o ${RUNTIME_UID} -g ${RUNTIME_GID} /var/lib/anechoic
USER anechoic
RUN cd /opt/anechoic && sha256sum -c SHA256SUMS >/dev/null && lean/bin/lean --version
RUN /opt/venv/bin/python -B -m ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.container_start --help
EXPOSE 8000
ENTRYPOINT ["/opt/venv/bin/python", "-B", "-m", "ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.container_start"]
