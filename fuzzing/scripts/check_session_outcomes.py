"""Replay the named session fixtures and check each APDU's status word."""

import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

EXPECTED = {
    "basic_queries": [("GET_VERSION", "9000"), ("GET_APP_NAME", "9000"),
                      ("GET_PUBLIC_KEY", "9000"), ("GET_PUBLIC_KEY", "9000")],
    "sign_tx_approved": [("SIGN_TX", "9000")],
    "sign_tx_chunked_blind_sign": [("SIGN_TX", "9000"), ("SIGN_TX", "9000")],
    "sign_tx_rejected": [("SIGN_TX", "6985")],
    "sign_token_tx_hardcoded": [("SIGN_TOKEN_TX", "9000")],
    "provide_token_info_and_sign": [("PROVIDE_TOKEN_INFO", "9000"), ("SIGN_TOKEN_TX", "9000")],
}
TRACE = re.compile(r"^\[fuzz\] step=\d+ cmd=(\S+) apdu=\S+ len=\d+ sw=(\w+)$", re.MULTILINE)


def check(fuzzer, seed_dir):
    env = dict(os.environ, FUZZ_TRACE="1", DEBUGINFOD_URLS="", LLVM_PROFILE_FILE=os.devnull)
    for name, expected in EXPECTED.items():
        replay = subprocess.run(
            [fuzzer, str(seed_dir / name)],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False,
        )
        actual = TRACE.findall(replay.stdout)
        if replay.returncode != 0 or actual != expected:
            raise SystemExit(
                f"{name}: expected {expected}, got {actual} (exit {replay.returncode})\n"
                f"{replay.stdout}"
            )
    print(f"Checked APDU outcomes for {len(EXPECTED)} sessions")


if __name__ == "__main__":
    fuzzer, seeds = sys.argv[1:]
    seeds = Path(seeds)
    if seeds.is_dir():
        check(fuzzer, seeds)
    else:
        # CI checks the actual corpus shipped to ClusterFuzzLite.
        with ZipFile(seeds) as archive, TemporaryDirectory() as work:
            for name in EXPECTED:
                (Path(work) / name).write_bytes(archive.read(name))
            check(fuzzer, Path(work))
