# Boilerplate Fuzzing

`fuzz_app` fuzzes the whole app on the SDK fuzzing framework (`LedgerHarness`,
see `$BOLOS_SDK/fuzzing/doc/`). One input is a session of APDUs run through the
production `apdu_dispatcher()`:

```text
[ Absolution prefix ][ env 4 B ][ step ][ step ] ...   (at most 32 steps)
step = [command][P1 index][P2 index][length][body]
```

`fuzz_tx_parser` still passes the input span directly to the transaction parser
and exercises formatting on success. It does not go through the dispatcher's
larger reassembly buffer.

**This folder is the reference template for C apps.** Copy `fuzzing/` into your
app and adapt the files below:

| File | Purpose |
| ---- | ------- |
| `fuzz-manifest.toml` | commands, TLV grammars, target, seeds, dictionary |
| `CMakeLists.txt` / `CMakePresets.json` | build through `ledger_harness_add_app()` |
| `harness/fuzz_app.c` | `app_handle()` and `fuzz_app_reset()` |
| `fuzz_tx_parser.c` | standalone parser and formatting target |
| `mock/app_globals.c` | `G_context` and `N_storage_real`, owned by `src/app_main.c` on device |
| `invariants/zero-symbols.txt` | app state held at zero so every input starts from boot |
| `macros/add_macros.txt` / `exclude_macros.txt` | app defines for CMake-only apps without a root `Makefile` |

## Build and self-test

```bash
export BOLOS_SDK=/path/to/ledger-secure-sdk
cd fuzzing
cmake --preset fuzz &&
cmake --build --preset fuzz &&
UBSAN_OPTIONS=halt_on_error=1 ctest --preset fuzz --output-on-failure
```

The SDK generates command seeds and replays the deterministic sessions in
`[[targets.seeds.inputs]]`. The self-test verifies dispatch and coverage of the
`must_reach` functions. `check_session_outcomes.py` also checks the APDU status
words for the named sessions, including rejection and signing after dynamic
token registration (with the SDK's host PKI mock). ClusterFuzzLite checks
those same outcomes from its packaged seed corpus.

Use an SDK containing the CMake-only macro fallback. The SDK reference
profile is used instead of configuring the firmware build. Keep the app's
macro override lists aligned with its root CMake configuration and metadata.
For local Docker builds, `LEDGER_SDK_IMAGE` can select an app-builder image
that contains the required Flex SDK.

See `$BOLOS_SDK/fuzzing/doc/` for running campaigns and ClusterFuzzLite CI.
Do not use `--privileged` containers for host-side fuzzing.
