#pragma once

#include "os.h"

/**
 * Handler for GET_APP_NAME command. Send APDU response with ASCII
 * encoded name of the application.
 *
 * @see APPNAME, the ledger_app() NAME in CMakeLists.txt.
 *
 * @return zero or positive integer if success, negative integer otherwise.
 *
 */
int handler_get_app_name(void);
