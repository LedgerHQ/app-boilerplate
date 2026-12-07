#pragma once

#include <stdint.h>   // uint*_t
#include <stdbool.h>  // bool

#include "buffer.h"

/**
 * Handler for SIGN_TX command. If successfully parse BIP32 path
 * and transaction, sign transaction and send APDU response.
 *
 * @see G_context.bip32_path, G_context.tx_info.signature and G_context.tx_info.v.
 *
 * @param[in,out] cdata
 *   BIP32 path then serialized transaction, all chunks reassembled.
 * @param[in]   is_token_tx
 *  Whether the transaction to sign is a token transaction or not.
 *
 * @return zero or positive integer if success, negative integer otherwise.
 *
 */
int handler_sign_tx(buffer_t *cdata, bool is_token_tx);
