import re
from pathlib import Path

from Crypto.Hash import keccak
from ecdsa.curves import SECP256k1
from ecdsa.keys import VerifyingKey
from ecdsa.util import sigdecode_der


# Check if a signature of a given message is valid
def check_signature_validity(public_key: bytes, signature: bytes, message: bytes) -> bool:
    pk: VerifyingKey = VerifyingKey.from_string(public_key, curve=SECP256k1, hashfunc=None)
    # Compute message hash (keccak_256)
    k = keccak.new(digest_bits=256)
    k.update(message)
    message_hash = k.digest()

    return pk.verify_digest(signature=signature, digest=message_hash, sigdecode=sigdecode_der)


def verify_name(name: str) -> None:
    """Verify the app name, based on the ledger_app() NAME in CMakeLists.txt

    Args:
        name (str): Name to be checked
    """

    info = re.search(r'^\s*NAME\s+"(?P<val>[^"]+)"', _read_cmakelists(), re.M)
    assert info, "NAME not found in CMakeLists.txt"
    name_str = info.group("val")
    assert name_str == name, f"Expected name {name_str!r}, got {name!r}"


def verify_version(version: str) -> None:
    """Verify the app version, based on the project() VERSION in CMakeLists.txt

    Args:
        Version (str): Version to be checked
    """

    info = re.search(r"^project\(\S+\s+VERSION\s+(?P<val>\d+\.\d+\.\d+)", _read_cmakelists(), re.M)
    assert info, "project() VERSION not found in CMakeLists.txt"
    vers_str = info.group("val")
    assert version == vers_str, f"Expected version {vers_str!r}, got {version!r}"


def _read_cmakelists() -> str:
    """Read the root CMakeLists.txt"""

    root = Path(__file__).parent.parent.parent.resolve()
    return (root / "CMakeLists.txt").read_text(encoding="utf-8")
