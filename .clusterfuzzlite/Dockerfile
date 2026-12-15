ARG LEDGER_SDK_IMAGE=ghcr.io/ledgerhq/ledger-app-builder/ledger-app-dev-tools:latest
FROM ${LEDGER_SDK_IMAGE} AS app-builder

# Base image with clang toolchain
FROM gcr.io/oss-fuzz-base/base-builder:v1

# Install additional package dependencies.
RUN pip3 install --break-system-packages --no-cache-dir 'pillow>=3.4.0'
RUN apt-get update && apt-get install -y ninja-build libbsd-dev pkg-config

COPY --from=app-builder /opt/ledger-secure-sdk /ledger-secure-sdk

# Copy the project's source code.
COPY . /app

# Working directory for build.sh
WORKDIR /app
COPY ./.clusterfuzzlite/build.sh $SRC/
