"""Seed the direct parser with a valid native transaction, without APDU framing."""

import os
from pathlib import Path
import sys

sys.path.insert(0, os.environ["LEDGER_FUZZ_SCRIPTS"])
from fuzz_seed_utils import resolve_prefix_size, resolve_seed_prefix


if __name__ == "__main__":
    prefix = resolve_seed_prefix(resolve_prefix_size())
    # Nonce, recipient, amount, and a short printable memo.
    transaction = bytes(8 + 20 + 8) + b"\x05hello"
    (Path(sys.argv[1]) / "native_transaction").write_bytes(prefix + transaction)
