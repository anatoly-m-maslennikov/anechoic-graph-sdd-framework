





FROM node:22.20.0-bookworm-slim AS workbench_frontend
WORKDIR /frontend
COPY \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/\
FEATURE_IWE_CONSOLE_FRONTEND/package.json \
     LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/\
FEATURE_IWE_CONSOLE_FRONTEND/package-lock.json \
    ./
RUN npm ci
COPY \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/\
FEATURE_IWE_CONSOLE_FRONTEND \
    ./
RUN npm run build

FROM \
    rust:1.100.1-slim-bookworm@sha256:\
e7e97f5b70b6b2ddad4aa07a235d2cf56863618ea254483aebf9e93fbac6f3bc \
    AS rust_build

FROM rust_build AS atom_loader
WORKDIR /atom-loader
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/atom_ingest/Cargo.* ./
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/atom_ingest/src ./src
RUN --mount=type=cache,target=/usr/local/cargo/registry,sharing=locked \
    --mount=type=cache,target=/atom-loader/target \
    cargo build --locked --release --no-default-features --features event-source \
    && install -s target/release/anechoic-atom-ingest /anechoic-atom-ingest

FROM rust_build AS graph_loader
ARG TARGETARCH
WORKDIR /graph-loader
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/source_capture_rust/Cargo.* ./
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/source_capture_rust/src ./src
RUN --mount=type=cache,target=/usr/local/cargo/registry,sharing=locked \
    --mount=type=cache,id=anechoic-c61-target-${TARGETARCH},target=/graph-loader/target \
    DUCKDB_DOWNLOAD_LIB=1 cargo build --locked --release \
    && install -s target/release/anechoic-graph-source-capture /anechoic-graph-source-capture \
    && install -m644 target/duckdb-download/*/v2.0.0/libduckdb.so /libduckdb.so

FROM rust_build AS db_kernel
ARG TARGETARCH
WORKDIR /db-kernel
COPY --from=graph_loader /libduckdb.so /usr/local/lib/libduckdb.so
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/Cargo.toml \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/Cargo.lock \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/rust-toolchain.toml ./
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src ./src
RUN --mount=type=cache,target=/usr/local/cargo/registry,sharing=locked \
    --mount=type=cache,id=anechoic-c115-target-${TARGETARCH},target=/db-kernel/target,sharing=locked \
    DUCKDB_LIB_DIR=/usr/local/lib cargo build --locked --release \
    && install -s target/release/anechoic-db-kernel-beta /anechoic-db-kernel-beta

FROM \
    python:3.14.7-slim@sha256:\
51dafde81dbdb6ebde285137a295cf18a47ca95234fe388a343719cb97305b3d \
    AS runtime_build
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
RUN /opt/venv/bin/python -B -c \
    "import duckdb; \
c=duckdb.connect(':memory:',config={\
'extension_directory':'/home/anechoic/.duckdb/extensions'}); \
c.execute('INSTALL duckpgq FROM community'); c.close()" \
    && chown -R ${RUNTIME_UID}:${RUNTIME_GID} /home/anechoic/.duckdb
RUN rm -rf /usr/local/bin/uv /usr/local/bin/uvx /usr/local/bin/pip* \
    /usr/local/lib/python3.14/site-packages/uv \
    /usr/local/lib/python3.14/site-packages/uv-*.dist-info \
    /usr/local/lib/python3.14/site-packages/pip \
    /usr/local/lib/python3.14/site-packages/pip-*.dist-info \
    /usr/local/lib/python3.14/ensurepip /usr/local/include/python3.14 \
    /usr/bin/perl /usr/bin/perl5.* /usr/lib/*/perl-base \
    && find /opt/venv/lib -type d \( -name test -o -name tests \) -prune \
    -exec rm -rf {} + \
    && ! command -v git && ! command -v perl && ! command -v strip
ENV PYTHONPYCACHEPREFIX=/workspace/.anechoic_tmp/python/bytecode
RUN PYTHONPYCACHEPREFIX=/workspace/.anechoic_tmp/python/bytecode /opt/venv/bin/python -B -m compileall -q --invalidation-mode timestamp \
    /usr/local/lib/python3.14 /opt/venv/lib/python3.14/site-packages \
    && chmod -R a+rX "$PYTHONPYCACHEPREFIX"

FROM scratch AS current
ARG ANECHOIC_RUNTIME_PROFILE=container-prod
ENV ANECHOIC_RUNTIME_PROFILE=${ANECHOIC_RUNTIME_PROFILE}
ENV ANECHOIC_RUNTIME_STACK=current
LABEL org.anechoic.runtime.stack=current
COPY --from=runtime_build / /
COPY --from=atom_loader /anechoic-atom-ingest /usr/local/bin/anechoic-atom-ingest
COPY --from=graph_loader /anechoic-graph-source-capture /usr/local/bin/anechoic-graph-source-capture
COPY --from=graph_loader /libduckdb.so /usr/local/lib/libduckdb.so
COPY --from=db_kernel /anechoic-db-kernel-beta /usr/local/bin/anechoic-db-kernel-beta
ENV ANECHOIC_ATOM_INGEST=/usr/local/bin/anechoic-atom-ingest \
    ANECHOIC_C61_CAPTURE_BIN=/usr/local/bin/anechoic-graph-source-capture \
    ANECHOIC_C115_BINARY=/usr/local/bin/anechoic-db-kernel-beta \
    ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY=/home/anechoic/.duckdb/extensions
ARG RUNTIME_UID=1000
ARG RUNTIME_GID=1000
WORKDIR /workspace
COPY LICENSE LICENSE.TLDR.md ./
COPY LAYER_1_META_ONTOLOGY_C9 ./LAYER_1_META_ONTOLOGY_C9
COPY LAYER_2_META_METHODOLOGY_C58 ./LAYER_2_META_METHODOLOGY_C58

COPY \
LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/resources/DuckPGQ.LICENSE \
    /usr/local/share/licenses/duckpgq/LICENSE
# Keep Beta source out of the runtime layers, including C115 build inputs.
RUN --mount=type=bind,source=LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC,target=/programmatic \
    mkdir -p LAYER_4_ENGINE_STUDIO_C14 \
    && cp -a --no-preserve=ownership /programmatic LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC \
    && rm -rf LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/*_beta_C*
COPY LAYER_4_ENGINE_STUDIO_C14/runtime_settings_CS7 \
    ./LAYER_4_ENGINE_STUDIO_C14/runtime_settings_CS7
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_AGENTIC/FEATURE_SKILLS/ane \
     ./LAYER_4_ENGINE_STUDIO_C14/FEATURE_AGENTIC/FEATURE_SKILLS/ane
COPY --from=workbench_frontend /frontend/dist \
     ./LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/\
FEATURE_IWE_CONSOLE_FRONTEND/dist
RUN /sbin/ldconfig && mkdir -p /var/lib/anechoic /workspace/.anechoic_install \
    /workspace/.anechoic_tmp /workspace/tmp /workspace/.anechoic_anechoic \
    && chmod -R a+rX /workspace/LAYER_1_META_ONTOLOGY_C9 \
    /workspace/LAYER_2_META_METHODOLOGY_C58 \
    /workspace/LAYER_4_ENGINE_STUDIO_C14 \
    && chown -R ${RUNTIME_UID}:${RUNTIME_GID} /home/anechoic /var/lib/anechoic
ENV PATH=/opt/venv/bin:/usr/local/bin:/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPYCACHEPREFIX=/workspace/.anechoic_tmp/python/bytecode
RUN PYTHONPYCACHEPREFIX=/workspace/.anechoic_tmp/python/bytecode /opt/venv/bin/python -B -m compileall -q --invalidation-mode timestamp \
    /workspace/LAYER_4_ENGINE_STUDIO_C14 \
    && chmod -R a+rX "$PYTHONPYCACHEPREFIX"
COPY version.toml ./
HEALTHCHECK --interval=2s --timeout=5s --start-period=420s --retries=25 \
    CMD ["/usr/bin/env", "PYTHONPATH=/workspace/LAYER_4_ENGINE_STUDIO_C14", \
    "/opt/venv/bin/python", "-B", \
"LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/healthcheck.py"]
ENTRYPOINT ["/opt/venv/bin/python", "-B", \
"LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/entrypoint.py"]
USER anechoic


FROM current AS openapi_build
USER root
COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_BACKEND_C116/__init__.py \
    LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_BACKEND_C116/openapi.py \
    ./LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_BACKEND_C116/
RUN mkdir -p /usr/local/share/anechoic \
    && PYTHONPATH=/workspace/LAYER_4_ENGINE_STUDIO_C14 \
    /opt/venv/bin/python -B -m FEATURE_PROGRAMMATIC.API_BACKEND_C116.openapi \
    --registry LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/\
FEATURE_IWE_CONSOLE_BACKEND/tool_registry.json \
    --version-file version.toml > /usr/local/share/anechoic/openapi.json

FROM current AS packaged
COPY --from=openapi_build /usr/local/share/anechoic/openapi.json \
    /usr/local/share/anechoic/openapi.json
