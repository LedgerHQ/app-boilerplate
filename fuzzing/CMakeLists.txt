cmake_minimum_required(VERSION 3.20)

project(BoilerplateAppFuzzer
        VERSION 1.0
        DESCRIPTION "Ledger Boilerplate App Fuzzer"
        LANGUAGES C)

if(NOT BOLOS_SDK)
  message(FATAL_ERROR "BOLOS_SDK must be defined")
endif()

get_filename_component(APP_SOURCE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/.. ABSOLUTE)
set(APP_BUILD_PATH ${APP_SOURCE_DIR})

# Exports the `secure_sdk` target and ledger_harness_add_app().
include(${BOLOS_SDK}/cmake/LedgerHarness.cmake)
ledger_harness_init()

# Whole app and fuzz mocks; app_main.c is replaced by the fuzz entry point.
file(GLOB_RECURSE C_SOURCES CONFIGURE_DEPENDS
    ${APP_SOURCE_DIR}/src/*.c
    ${CMAKE_CURRENT_SOURCE_DIR}/mock/*.c)
list(REMOVE_ITEM C_SOURCES ${APP_SOURCE_DIR}/src/app_main.c)

ledger_harness_collect_include_dirs(APP_INCLUDE_DIRS ${APP_SOURCE_DIR}/src)
list(APPEND APP_INCLUDE_DIRS ${BOLOS_SDK}/lib_tlv/use_cases ${CMAKE_CURRENT_SOURCE_DIR}/mock)

ledger_harness_add_app(
    MANIFEST            ${CMAKE_CURRENT_SOURCE_DIR}/fuzz-manifest.toml
    SOURCES             ${C_SOURCES}
    INCLUDE_DIRECTORIES ${APP_INCLUDE_DIRS}
    COMPILE_DEFINITIONS FUZZING_BUILD_MODE_UNSAFE_FOR_PRODUCTION=1)

if(TARGET fuzz_app)
  find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
  add_test(NAME fuzz_app_session_outcomes
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/check_session_outcomes.py"
            $<TARGET_FILE:fuzz_app> "${CMAKE_CURRENT_BINARY_DIR}/_ledger_harness/fuzz_app/seeds")
endif()
