#!/bin/bash -eu
# ClusterFuzzLite build: delegate to the shared SDK script.
export BOLOS_SDK=/ledger-secure-sdk
export APP_DIR=/app
"${BOLOS_SDK}/fuzzing/scripts/cfl-build.sh"
python3 "${APP_DIR}/fuzzing/scripts/check_session_outcomes.py" \
    "${OUT}/fuzz_app" "${OUT}/fuzz_app_seed_corpus.zip"
