"""
ML-KEM-768 (FIPS 203) and ML-DSA-65 (FIPS 204) in pure Python, for a system
whose ``cryptography`` has neither (Ubuntu 24.04 ships 41; ML-KEM came in 48,
ML-DSA in 49). DESIGN-PQC.md, owner decision D3. Linux only.

The maths is kyber-py and dilithium-py (Giacomo Pope; MIT OR Apache-2.0 and
MIT), bundled into the .deb pinned by hash (deb/vendor.txt) like the other
pure-Python libraries. This module only dresses them in the few calls of
``cryptography``'s own ML-KEM / ML-DSA classes that account_crypto uses, so
account_crypto reads the same with either:

    mlkem.MLKEM768PrivateKey.from_seed_bytes(64 bytes d || z)
        .public_key().public_bytes_raw() / .decapsulate(ciphertext)
    mlkem.MLKEM768PublicKey.from_public_bytes(b).encapsulate() -> (secret, ct)
    mldsa.MLDSA65PrivateKey.from_seed_bytes(32 bytes xi)
        .public_key().public_bytes_raw() / .sign(data)
    mldsa.MLDSA65PublicKey.from_public_bytes(b).verify(signature, data)

Keys from a seed are the same bytes as ``cryptography``'s (the tests hold
both to tests/fixtures/pq-vectors.json); so are a decapsulated secret and a
verdict on a signature. A signature itself is hedged (randomised, empty
context), as ``cryptography``'s is, so it differs each time but verifies
with either. It is slower (tens of milliseconds) and NOT constant-time: how
long it takes depends on the secret keys it works with (SEC-54). So it is
used only for what ``cryptography`` cannot do here, the app says when it is,
and the README says which steps use a secret key ("Post-quantum on Ubuntu's
cryptography"). X25519 and Ed25519 beside it are always native.

Importing this raises ImportError when the libraries are missing.
"""

import types

from cryptography.exceptions import InvalidSignature
from dilithium_py.ml_dsa import ML_DSA_65
from kyber_py.ml_kem import ML_KEM_768

MLKEM768_SEED_LEN = 64
MLKEM768_PUBLIC_LEN = 1184
MLKEM768_CT_LEN = 1088
MLDSA65_SEED_LEN = 32
MLDSA65_PUBLIC_LEN = 1952
MLDSA65_SIG_LEN = 3309


def _exact(data, length, what):
    if not isinstance(data, (bytes, bytearray)) or len(data) != length:
        raise ValueError(f"{what} must be {length} bytes")
    return bytes(data)


# ---------------------------------------------------------------------------
# ML-KEM-768
# ---------------------------------------------------------------------------
class MLKEM768PublicKey:
    def __init__(self, ek: bytes):
        self._ek = ek

    @classmethod
    def from_public_bytes(cls, data: bytes) -> "MLKEM768PublicKey":
        return cls(_exact(data, MLKEM768_PUBLIC_LEN, "An ML-KEM-768 public key"))

    def public_bytes_raw(self) -> bytes:
        return self._ek

    def encapsulate(self):
        """(shared secret, ciphertext), as ``cryptography`` gives them. The
        FIPS 203 modulus check on the key is kyber-py's (ValueError)."""
        secret, ct = ML_KEM_768.encaps(self._ek)
        return secret, ct


class MLKEM768PrivateKey:
    def __init__(self, ek: bytes, dk: bytes):
        self._ek, self._dk = ek, dk

    @classmethod
    def from_seed_bytes(cls, seed: bytes) -> "MLKEM768PrivateKey":
        """FIPS 203 ML-KEM.KeyGen_internal(d, z) from the 64-byte d || z."""
        ek, dk = ML_KEM_768.key_derive(_exact(seed, MLKEM768_SEED_LEN,
                                              "An ML-KEM-768 seed"))
        return cls(ek, dk)

    def public_key(self) -> MLKEM768PublicKey:
        return MLKEM768PublicKey(self._ek)

    def decapsulate(self, ciphertext: bytes) -> bytes:
        """The shared secret; a changed ciphertext gives another secret
        (implicit rejection), a wrong-length one ValueError."""
        return ML_KEM_768.decaps(self._dk, _exact(ciphertext, MLKEM768_CT_LEN,
                                                  "An ML-KEM-768 ciphertext"))


# ---------------------------------------------------------------------------
# ML-DSA-65
# ---------------------------------------------------------------------------
class MLDSA65PublicKey:
    def __init__(self, pk: bytes):
        self._pk = pk

    @classmethod
    def from_public_bytes(cls, data: bytes) -> "MLDSA65PublicKey":
        return cls(_exact(data, MLDSA65_PUBLIC_LEN, "An ML-DSA-65 public key"))

    def public_bytes_raw(self) -> bytes:
        return self._pk

    def verify(self, signature: bytes, data: bytes) -> None:
        """Returns, or raises InvalidSignature (as ``cryptography`` does)."""
        if not isinstance(signature, (bytes, bytearray)) \
                or len(signature) != MLDSA65_SIG_LEN:
            raise InvalidSignature()
        try:
            good = ML_DSA_65.verify(self._pk, bytes(data), bytes(signature))
        except Exception:
            good = False
        if good is not True:
            raise InvalidSignature()


class MLDSA65PrivateKey:
    def __init__(self, pk: bytes, sk: bytes):
        self._pk, self._sk = pk, sk

    @classmethod
    def from_seed_bytes(cls, seed: bytes) -> "MLDSA65PrivateKey":
        """FIPS 204 ML-DSA.KeyGen_internal(xi) from the 32-byte xi."""
        pk, sk = ML_DSA_65.key_derive(_exact(seed, MLDSA65_SEED_LEN,
                                             "An ML-DSA-65 seed"))
        return cls(pk, sk)

    def public_key(self) -> MLDSA65PublicKey:
        return MLDSA65PublicKey(self._pk)

    def sign(self, data: bytes) -> bytes:
        """Hedged ML-DSA (FIPS 204 Algorithm 2) with an empty context."""
        return ML_DSA_65.sign(self._sk, bytes(data))


#: Stand-ins for ``cryptography.hazmat.primitives.asymmetric.mlkem`` / ``mldsa``.
mlkem = types.SimpleNamespace(MLKEM768PrivateKey=MLKEM768PrivateKey,
                              MLKEM768PublicKey=MLKEM768PublicKey)
mldsa = types.SimpleNamespace(MLDSA65PrivateKey=MLDSA65PrivateKey,
                              MLDSA65PublicKey=MLDSA65PublicKey)
