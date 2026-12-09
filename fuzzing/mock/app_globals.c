/* App globals that the fuzz build owns instead of `src/app_main.c`. */

#include "globals.h"

global_ctx_t G_context;

/* Initialised, as app_main() leaves it after its first boot. */
const internal_storage_t N_storage_real = {
    .initialized = 0x01,
    .dummy1_allowed = 0x00,
    .dummy2_allowed = 0x00,
};
