/*
 * fuzz_app: the Boilerplate side of the SDK harness (fuzz_sequence.h).
 *
 * The SDK runs the session: one input is an env, then a sequence of APDUs
 * built from the [[commands]] table in fuzz-manifest.toml. This file resets
 * the app per input and hands each APDU to the production dispatcher.
 */
#include <string.h>

#include "fuzz_sequence.h"
#include "dispatcher.h"
#include "dynamic_token_info.h"
#include "globals.h"

void fuzz_app_reset(void) {
    memset(&G_context, 0, sizeof(G_context));
    init_dynamic_token_storage();
}

uint16_t app_handle(const fuzz_step_t *step) {
    (void) apdu_dispatcher(&step->cmd);
    return fuzz_io_last_sw();
}
