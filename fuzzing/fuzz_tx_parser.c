#include <stddef.h>
#include <stdint.h>

#include "deserialize.h"
#include "format.h"
#include "utils.h"

int fuzz_entry(const uint8_t *data, size_t size) {
    // Keep the parser on the input span, separate from APDU reassembly.
    // buffer_t uses a mutable pointer, but parsing only reads the bytes.
    buffer_t buf = {.ptr = (uint8_t *) data, .size = size};
    transaction_t tx = {0};
    if (transaction_deserialize(&buf, &tx, false) == PARSING_OK) {
        char nonce[21];
        char address[2 * ADDRESS_LEN + 1];
        char amount[50];
        char memo[MAX_MEMO_LEN + 1];

        format_u64(nonce, sizeof(nonce), tx.nonce);
        format_hex(tx.to, ADDRESS_LEN, address, sizeof(address));
        format_fpu64(amount, sizeof(amount), tx.value, EXPONENT_SMALLEST_UNIT);
        transaction_utils_format_memo(tx.memo, tx.memo_len, memo, sizeof(memo));
    }
    return 0;
}
