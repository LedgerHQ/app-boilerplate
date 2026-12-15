# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.6.1] - 2026-12-09

### Changed

- The author and the copyright holder are set by the `ledger_app()` `AUTHOR` and `COPYRIGHT` arguments, instead of the `ledger_app.toml` `[metadata]` section. The copyright year is the build year

## [2.6.0] - 2026-12-07

### Changed

- Split reception (APDUs chunked with P1 index and P2 more flag) is handled by the dispatcher, which calls the handler once with the whole data
- The `SIGN BOILERPLATE TRANSACTION` and `SIGN BOILERPLATE TOKEN TRANSACTION` input data can be split at any byte, the BIP32 path no longer has to fit in the first chunk

## [2.5.0] - 2026-11-27

### Added

- CMake build system: `CMakeLists.txt` and `CMakePresets.json`, built on the SDK `ledger_app()` CMake module
- `[metadata]` section in `ledger_app.toml`, the single source of truth of the application metadata
- Copyright line in the settings info list

### Changed

- The settings "Developer" line comes from the `ledger_app.toml` `[metadata]` `author`
- CI builds and unit tests use the CMake build system
- README build and load instructions use the CMake presets
- Functional tests read the app version from the `CMakeLists.txt` `project()` `VERSION`

### Removed

- Legacy `Makefile`, replaced by the CMake build system

## [2.4.0] - 2026-11-09

### Added

- Transaction review displays the memo and the token contract address
- Swap coin configuration can end with the token contract address, checked against the signed transaction

### Changed

- A memo must be printable ASCII, checked with the SDK `is_printable_string()`
- In swap mode, the transaction memo must match the destination extra id
- Claude workflow restricted to repository owners, members and collaborators

### Fixed

- Out-of-bounds read when checking the blind-sign memo
- Sanitizer flags applied to the fuzzed transaction parser
- Swap helper tool runs its commands without a shell
- Standalone test instructions no longer use TestPyPI nor `--privileged` to compile

## [2.1.0] - 2023-10-06

### Changed

- Improving the settings use case in order to be able to use app settings parameters stored in NVM
- add a NBGL use case choice when a setting switch is toggled

## [2.0.0] - 2023-07-10

### Added

- Stax porting
- Extensive CI, including mandatory `guidelines_enforcer.yml`
- Extensive `README.md` to modify/compile/test the application on most OS (Linux, MacOS, Windows)
- Extensive `Ragger` tests

### Changed

- Simplified `Makefile` (complexity delegated to the SDK's `Makefile.standard_app`)
- Simplified overall code (moved into the SDK)
- Improving several UI flows to fit Ledger UI guidelines
- Removing `TRY`/`CATCH` usage (using `_no_throw` SDK functions)
- Cleaning unnecessary resources (moved into the SDK)

### Fixed

- Multiple minor lint, prototype or misspell fixes

## [1.0.1] - 2021-01-11

### Fix

- Missing header includes

## [1.0.0] - 2020-11-19

### Added

- Initial commit with the brand new Boilerplate application
