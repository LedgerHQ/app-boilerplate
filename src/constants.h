#pragma once

/**
 * Instruction class of the Boilerplate application.
 */
#define CLA 0xE0

/**
 * Length of APPNAME, the ledger_app() NAME in CMakeLists.txt.
 */
#define APPNAME_LEN (sizeof(APPNAME) - 1)

/**
 * Maximum length of MAJOR_VERSION || MINOR_VERSION || PATCH_VERSION.
 */
#define APPVERSION_LEN 3

/**
 * Maximum length of application name.
 */
#define MAX_APPNAME_LEN 64

/**
 * Maximum transaction length (bytes).
 */
#define MAX_TRANSACTION_LEN 510

/**
 * Maximum signature length (bytes).
 */
#define MAX_DER_SIG_LEN 72

/**
 * Exponent used to convert mBOL to BOL unit (N BOL = N * 10^3 mBOL).
 */
#define EXPONENT_SMALLEST_UNIT 3

/**
 * Boilerplate SLIP-44 coin type (TEST coin - 0x8001).
 * Production apps must use their assigned SLIP-44 coin type.
 * @see https://github.com/satoshilabs/slips/blob/master/slip-0044.md
 */
#define BOILERPLATE_SLIP44_COIN_TYPE 0x8001

/**
 * Boilerplate SLIP-44 coin type with hardened bit (0x80008001).
 */
#define BOILERPLATE_SLIP44_COIN_TYPE_HARDENED (0x80000000 | BOILERPLATE_SLIP44_COIN_TYPE)
