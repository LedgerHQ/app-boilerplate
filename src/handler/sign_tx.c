/*****************************************************************************
 *   Ledger App Boilerplate.
 *   (c) 2020 Ledger SAS.
 *
 *  Licensed under the Apache License, Version 2.0 (the "License");
 *  you may not use this file except in compliance with the License.
 *  You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 *  Unless required by applicable law or agreed to in writing, software
 *  distributed under the License is distributed on an "AS IS" BASIS,
 *  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 *  See the License for the specific language governing permissions and
 *  limitations under the License.
 *****************************************************************************/

#include <stdint.h>   // uint*_t
#include <stdbool.h>  // bool
#include <stddef.h>   // size_t
#include <string.h>   // memset, explicit_bzero

#include "os.h"
#include "cx.h"
#include "buffer.h"
#include "swap.h"

#include "sign_tx.h"
#include "sw.h"
#include "globals.h"
#include "display.h"
#include "tx_types.h"
#include "deserialize.h"
#include "handle_swap.h"
#include "validate.h"
#include "token_db.h"
#include "swap_error_code_helpers.h"
#include "dynamic_token_info.h"

// This is a smart documentation inclusion. The full documentation is available at
// https://ledgerhq.github.io/app-exchange/
// --8<-- [start:ui_bypass]
#ifdef HAVE_SWAP
static int check_and_sign_swap_tx(transaction_ctx_t *tx_ctx) {
    if (G_swap_response_ready) {
        // Safety against trying to make the app sign multiple TX
        // This code should never be triggered as the app is supposed to exit after
        // sending the signed transaction
        PRINTF("Safety against double signing triggered\n");
        os_sched_exit(-1);
    } else {
        // We will quit the app after this transaction, whether it succeeds or fails
        PRINTF("Swap response is ready, the app will quit after the next send\n");
        // This boolean will make the io_send_sw family instant reply + return to exchange
        G_swap_response_ready = true;
    }
    if (swap_check_validity(tx_ctx->transaction.value,
                            tx_ctx->transaction.fee,
                            tx_ctx->transaction.to,
                            &tx_ctx->token_info)) {
        PRINTF("Swap response validated, sign the transaction\n");
        validate_transaction(true);
    }
    // Unreachable because swap_check_validity() returns an error to exchange app OR
    // validate_transaction() returns a success to exchange
    os_sched_exit(0);
    return 0;
}
#endif  // HAVE_SWAP
// --8<-- [end:ui_bypass]

static uint16_t process_transaction(buffer_t *cdata, bool is_token_tx) {
    explicit_bzero(&G_context, sizeof(G_context));
    G_context.req_type = is_token_tx ? CONFIRM_TOKEN_TRANSACTION : CONFIRM_TRANSACTION;
    G_context.state = STATE_NONE;

    if (!buffer_read_u8(cdata, &G_context.bip32_path_len) ||
        !buffer_read_bip32_path(cdata, G_context.bip32_path, (size_t) G_context.bip32_path_len)) {
        return SWO_WRONG_DATA_LENGTH;
    }

    const uint8_t *raw_tx = cdata->ptr + cdata->offset;
    size_t raw_tx_len = cdata->size - cdata->offset;

    G_context.tx_info.is_token_tx = is_token_tx;
    parser_status_e status =
        transaction_deserialize(cdata, &G_context.tx_info.transaction, is_token_tx);
    PRINTF("Parsing status: %d.\n", status);
    if (status != PARSING_OK) {
        return SWO_INCORRECT_DATA;
    }

    if (is_token_tx) {
        // Look up token information from database
        if (!get_token_info(G_context.tx_info.transaction.token_address,
                            &G_context.tx_info.token_info)) {
            PRINTF("Token not found in database\n");
            return SWO_INCORRECT_DATA;
        }

        PRINTF("Token found: %s (decimals: %d)\n",
               G_context.tx_info.token_info.ticker,
               G_context.tx_info.token_info.decimals);
    }

    G_context.state = STATE_PARSED;

    if (cx_keccak_256_hash(raw_tx, raw_tx_len, G_context.tx_info.m_hash) != CX_OK) {
        return SWO_INCORRECT_DATA;
    }
    PRINTF("Hash: %.*H\n", sizeof(G_context.tx_info.m_hash), G_context.tx_info.m_hash);
    return SWO_SUCCESS;
}

/**
 * Check whether the memo is exactly the example blind-sign trigger.
 *
 * @param[in] tx Parsed transaction, whose memo is not NUL-terminated
 * @return true if the memo matches BLIND_SIGN_MEMO
 */
static bool is_blind_sign_memo(const transaction_t *tx) {
    static const char BLIND_SIGN_MEMO[] = "Blind-sign";

    return (tx->memo_len == sizeof(BLIND_SIGN_MEMO) - 1) &&
           (memcmp(tx->memo, BLIND_SIGN_MEMO, sizeof(BLIND_SIGN_MEMO) - 1) == 0);
}

int handler_sign_tx(buffer_t *cdata, bool is_token_tx) {
    uint16_t err = process_transaction(cdata, is_token_tx);
    if (err != SWO_SUCCESS) {
#ifdef HAVE_SWAP
        if (G_called_from_swap) {
            PRINTF("Error during transaction processing in swap context: %u\n", err);
            // Suspicious error, Return to Exchange instead of simply return an error APDU
            send_swap_error_simple(SW_SWAP_FAIL, SWAP_EC_ERROR_GENERIC, SWAP_ERROR_CODE);
        }
#endif
        return io_send_sw(err);
    }

#ifdef HAVE_SWAP
    // If we are in swap context, do not redisplay the message data
    // Instead, ensure they are identical with what was previously displayed
    if (G_called_from_swap) {
        check_and_sign_swap_tx(&G_context.tx_info);
        // Unreachable
        return 0;
    }
#endif  // HAVE_SWAP

    // Example to trig a blind-sign flow
    if (is_blind_sign_memo(&G_context.tx_info.transaction)) {
        return ui_display_blind_signed_transaction();
    } else if (is_token_tx) {
        return ui_display_token_transaction();
    } else {
        return ui_display_transaction();
    }
}
