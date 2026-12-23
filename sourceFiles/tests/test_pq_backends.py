"""
Linux only (owner decision D3): ML-KEM-768 / ML-DSA-65 come from
``cryptography`` when it has them, else from the bundled pure-Python
fallback (pq_fallback.py: kyber-py + dilithium-py). Both are held to the
vectors the Windows app made (tests/fixtures/pq-vectors.json), and what one
makes the other must open and verify -- one account may have a device with
each.

The deb CI job runs this on Ubuntu's own python3-cryptography (3.4 / 41),
where only the fallback is there; the pytest job and a PC with cryptography
49+ run both.
"""

import base64
import hashlib
import json
import os

import pytest

import account_crypto as ac
import account_sync
import changelog
from account_crypto import CryptoError

VECTORS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures",
                       "pq-vectors.json")

HAS_NATIVE = None not in (ac._native_pq() or (None,))
HAS_FALLBACK = ac._fallback_pq() is not None
BACKENDS = [pytest.param(ac.PQ_NATIVE, marks=pytest.mark.skipif(
                not HAS_NATIVE, reason="this cryptography has no ML-KEM / ML-DSA")),
            pytest.param(ac.PQ_FALLBACK, marks=pytest.mark.skipif(
                not HAS_FALLBACK, reason="kyber-py / dilithium-py not installed"))]
both = pytest.mark.skipif(not (HAS_NATIVE and HAS_FALLBACK),
                          reason="needs cryptography 49+ and the fallback")


def unb64(text):
    return base64.b64decode(text)


@pytest.fixture(scope="module")
def vectors():
    with open(VECTORS, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(params=BACKENDS)
def backend(request, monkeypatch):
    monkeypatch.setenv(ac.PQ_BACKEND_ENV, request.param)
    assert ac.pq_backend() == request.param
    return request.param


def using(monkeypatch, name):
    monkeypatch.setenv(ac.PQ_BACKEND_ENV, name)
    assert ac.pq_backend() == name


# ===========================================================================
# A. Which one is used
# ===========================================================================
def test_cryptography_is_used_when_it_has_pq(monkeypatch):
    monkeypatch.delenv(ac.PQ_BACKEND_ENV, raising=False)
    assert ac.pq_backend() == (ac.PQ_NATIVE if HAS_NATIVE else
                               ac.PQ_FALLBACK if HAS_FALLBACK else "")
    if HAS_NATIVE:
        from cryptography.hazmat.primitives.asymmetric import mlkem
        assert ac._pq()[0] is mlkem


def test_the_fallback_only_when_cryptography_lacks_it(monkeypatch):
    monkeypatch.delenv(ac.PQ_BACKEND_ENV, raising=False)
    monkeypatch.setattr(ac, "_native_pq", lambda: None)    # e.g. Ubuntu's 41
    if HAS_FALLBACK:
        import pq_fallback
        assert ac.pq_backend() == ac.PQ_FALLBACK and ac.pq_available()
        assert ac._pq() == (pq_fallback.mlkem, pq_fallback.mldsa)
    monkeypatch.setattr(ac, "_fallback_pq", lambda: None)  # neither
    assert ac.pq_backend() == "" and not ac.pq_available()
    with pytest.raises(CryptoError, match="cryptography 49"):
        ac._pq()
    with pytest.raises(CryptoError):
        ac.mlkem_public_of(ac.new_keyset())


def test_each_algorithm_is_native_where_it_can_be(monkeypatch):
    """cryptography 48: ML-KEM, no ML-DSA. The fallback only fills the gap."""
    if not HAS_FALLBACK:
        pytest.skip("kyber-py / dilithium-py not installed")
    import pq_fallback
    monkeypatch.delenv(ac.PQ_BACKEND_ENV, raising=False)
    mine = object()
    monkeypatch.setattr(ac, "_native_pq", lambda: (mine, None))
    assert ac._pq() == (mine, pq_fallback.mldsa)
    assert ac.pq_backend() == ac.PQ_MIXED and ac.pq_available()
    assert ac.pq_in_use() == ("the system's cryptography library; for "
                              "ML-DSA, bundled Python code, not constant-time")
    monkeypatch.setattr(ac, "_native_pq", lambda: (None, mine))
    assert ac._pq() == (pq_fallback.mlkem, mine)
    assert "for ML-KEM, bundled" in ac.pq_in_use()
    # Without the fallback half is not enough.
    monkeypatch.setattr(ac, "_fallback_pq", lambda: None)
    assert ac.pq_backend() == "" and ac.pq_in_use() == "none"
    with pytest.raises(CryptoError):
        ac._pq()


def test_the_fallback_is_not_even_loaded_when_it_is_not_needed(monkeypatch):
    monkeypatch.delenv(ac.PQ_BACKEND_ENV, raising=False)
    monkeypatch.setattr(ac, "_native_pq", lambda: ("kem", "dsa"))
    monkeypatch.setattr(ac, "_fallback_pq", lambda: 1 / 0)
    assert ac._pq() == ("kem", "dsa") and ac.pq_backend() == ac.PQ_NATIVE
    assert ac.pq_in_use() == "the system's cryptography library"


def test_a_native_module_that_does_not_work_is_not_used(monkeypatch):
    """The module can be there while its OpenSSL lacks the algorithm."""
    class Key:
        @staticmethod
        def from_seed_bytes(seed):
            raise UnsupportedAlgorithm("no ML-KEM in this OpenSSL")
    from cryptography.exceptions import UnsupportedAlgorithm
    module = type("M", (), {"MLKEM768PrivateKey": Key})
    monkeypatch.setattr(ac.importlib, "import_module", lambda name: module)
    look = ac._native_module.__wrapped__
    assert look("mlkem", "MLKEM768PrivateKey", 64) is None

    def missing(name):
        raise ImportError(name)
    monkeypatch.setattr(ac.importlib, "import_module", missing)
    assert look("mldsa", "MLDSA65PrivateKey", 32) is None


def test_settings_and_the_command_line_say_which_one(monkeypatch, tmp_path):
    import accounts
    import cli
    import dialogs
    monkeypatch.setattr(ac, "ARGON2_PASSES", 1)
    monkeypatch.setattr(ac, "ARGON2_MEMORY_KIB", 1024)
    account = accounts.prepare_account("alice", "a password").save()
    out = []
    term = type("T", (), {"out": staticmethod(out.append)})
    args = type("A", (), {"account": None})
    for has, text in ((HAS_NATIVE, "the system's cryptography library"),
                      (HAS_FALLBACK, "bundled Python code, not constant-time")):
        if not has:
            continue
        using(monkeypatch, ac.PQ_NATIVE if "system" in text else ac.PQ_FALLBACK)
        hint = dialogs.pq_hint(account)
        assert hint.startswith("Always on.") and hint.endswith(
            f"In use: {text}.")
        cli.cmd_status(term, args)
        assert out[-2:] == ["alice: locked", f"Post-quantum: {text}"]
    assert out


def test_naming_a_backend_that_is_missing_gives_none(monkeypatch):
    monkeypatch.setattr(ac, "_native_pq", lambda: None)
    monkeypatch.setenv(ac.PQ_BACKEND_ENV, ac.PQ_NATIVE)
    assert ac.pq_backend() == ""
    monkeypatch.setattr(ac, "_fallback_pq", lambda: None)
    monkeypatch.setenv(ac.PQ_BACKEND_ENV, ac.PQ_FALLBACK)
    assert ac.pq_backend() == ""


def test_without_either_nothing_is_wrapped_and_settings_says_so(monkeypatch):
    """5.0 has no switch and no classic wraps: without either backend no
    vault key is wrapped (a clear error), no keys are published, and
    Settings says post-quantum is unavailable."""
    monkeypatch.setattr(ac, "_native_pq", lambda: None)
    monkeypatch.setattr(ac, "_fallback_pq", lambda: None)
    with pytest.raises(account_sync.SyncError, match="post-quantum"):
        account_sync._wrap(object(), object(), ac.new_vault_key(),
                           ac.new_vault_id(), ac.NOW, "alex")

    class Server:
        def has_pq(self):
            return True

        def me(self):
            raise AssertionError("nothing is asked of the server")
    assert account_sync.publish_pq_keys(object(), Server()) is False
    import dialogs
    assert "no post-quantum" in dialogs.pq_hint(object())
    # The account's own fingerprint is then the 4.x one (no PQ keys here).
    ks = ac.new_keyset()
    assert ac.own_fingerprint(ks) == ac.fingerprint(
        ac.public_key_of(ks) + ac.signing_key_of(ks))


# ===========================================================================
# B. Each backend on its own: the Windows app's vectors
# ===========================================================================
def test_the_deterministic_vectors_with_each_backend(vectors, backend):
    for v in vectors["pq_keys"]:
        ks = v["keyset"]
        fields = ac.sign_pq_keys(ks, v["username"])
        assert fields["mlkem_public"] == v["mlkem_public"]
        assert fields["mldsa_public"] == v["mldsa_public"]
        assert fields["pq_sig"] == v["pq_sig"]
        # The Windows app's own ML-DSA signature verifies here ...
        assert ac.verify_pq_keys(unb64(v["signing_key"]), v["username"], v) == (
            unb64(v["mlkem_public"]), unb64(v["mldsa_public"]))
        # ... and so does this backend's (a new one each time: hedged).
        again = ac.sign_pq_keys(ks, v["username"])
        assert again["pq_sig_mldsa"] != fields["pq_sig_mldsa"]
        ac.verify_pq_keys(unb64(v["signing_key"]), v["username"], fields)


def test_every_vector_wrap_opens_with_each_backend(vectors, backend):
    for v in vectors["pq_wraps"]:
        assert ac.unwrap_key(v["keyset"], v["wrapped"], unb64(v["vault_id"]),
                             v["member"]) == unb64(v["vault_key"])
    for v in vectors["pq_wrap_errors"]:
        with pytest.raises(CryptoError):
            ac.unwrap_key(v["keyset"], v["wrapped"], unb64(v["vault_id"]),
                          v["member"])
    for v in vectors["pq_keys_bad"]:
        with pytest.raises(CryptoError):
            ac.verify_pq_keys(unb64(v["signing_key"]), v["username"], v["fields"])


def test_the_key_sig_vectors_with_each_backend(vectors, backend):
    """Step 2a: the Windows app's key_sig_pq vectors -- the good ones verify,
    the bad ones are no (and never raise) -- with this backend."""
    cases = vectors["pq_key_sigs"]
    assert sum(c["valid"] for c in cases) >= 3
    assert sum(not c["valid"] for c in cases) >= 5
    for c in cases:
        if c["valid"]:
            message = account_sync.key_message(c["vault_hex"], c["generation"],
                                               c["member"], c["wrapped"],
                                               c["signer"])
            assert base64.b64encode(message).decode() == c["message"]
        assert ac.verify_pq(unb64(c["mldsa_public"]), unb64(c["message"]),
                            c["key_sig_pq"]) is c["valid"], c["why"]


def test_the_change_seal_vectors_with_each_backend(vectors, backend,
                                                    monkeypatch):
    """Step 2b: the Windows app's change-log seals -- ids, messages, which
    verify and which lines each one checks -- with this backend. The
    verify cache is emptied so this backend does every check itself."""
    monkeypatch.setattr(changelog, "_CHECKED", {})
    group = vectors["pq_change_seals"]
    vault_hex = group["vault_hex"]
    authors = {who: {k: unb64(v) for k, v in keys.items()}
               for who, keys in group["authors"].items()}
    lines = group["lines"]
    cases = group["seals"]
    assert sum(c["sig_valid"] for c in cases) >= 3
    assert sum(not c["sig_valid"] for c in cases) >= 3
    for c in cases:
        seal = c["seal"]
        assert (seal["id"] == hashlib.sha256(unb64(seal["sig_pq"]))
                .hexdigest()[:16]) is c["id_valid"], c["why"]
        message = base64.b64encode(changelog.seal_message(vault_hex, seal))
        assert message.decode() == c["message"], c["why"]
        if c["id_valid"]:       # then the signature alone decides
            assert ac.verify_pq(authors[seal["by"]]["mldsa_public"],
                                unb64(c["message"]), seal["sig_pq"]) \
                is c["sig_valid"], c["why"]
        assert changelog.seal_valid(seal, vault_hex, authors[seal["by"]][
            "mldsa_public"]) is c["sig_valid"], c["why"]
        checks = [l["id"] for l in lines if changelog.pq_checked(
            l, [seal], vault_hex, authors[l["by"]]["mldsa_public"])]
        assert checks == c["checks"], c["why"]


def test_the_fingerprint_v2_vectors_with_each_backend(vectors, backend):
    """5.0 (DESIGN-PQC.md §14 item 6): the Windows app's fingerprint v2
    vectors. The PQ public keys this backend derives from the keyset are
    the vector's, so the hashed bytes, the SHA-256 and the digits all
    match, through fingerprint_v2, account_fingerprint and own_fingerprint
    alike; without the PQ keys it is still the 4.x number."""
    cases = vectors["fingerprint_v2"]
    assert len(cases) >= 3
    for v in cases:
        ks = v["keyset"]
        x, ed = unb64(v["public_key"]), unb64(v["signing_key"])
        kem, dsa = ac.mlkem_public_of(ks), ac.mldsa_public_of(ks)
        assert (ac.public_key_of(ks), ac.signing_key_of(ks)) == (x, ed)
        assert kem == unb64(v["mlkem_public"]), v["username"]
        assert dsa == unb64(v["mldsa_public"]), v["username"]
        hashed = ac.NOW.label("fingerprint v2") + x + ed + kem + dsa
        assert v["label"].encode("ascii") == ac.NOW.label("fingerprint v2")
        assert hashed == unb64(v["hashed"])
        assert hashlib.sha256(hashed).hexdigest() == v["sha256"]
        assert ac.fingerprint_v2(x, ed, kem, dsa) == v["fingerprint_v2"]
        assert ac.account_fingerprint(x, ed, kem, dsa) == v["fingerprint_v2"]
        assert ac.own_fingerprint(ks) == v["fingerprint_v2"]
        assert ac.account_fingerprint(x, ed) == v["fingerprint_v1"]
        assert v["fingerprint_v1"] != v["fingerprint_v2"]


def test_a_seal_round_trips_with_each_backend(vectors, backend, monkeypatch):
    """A seal this backend makes over the vector lines checks them, and only
    them, with the author's vector key."""
    monkeypatch.setattr(changelog, "_CHECKED", {})
    group = vectors["pq_change_seals"]
    vault_hex, lines = group["vault_hex"], group["lines"]
    alex = vectors["pq_keys"][0]
    assert alex["username"] == "alex"
    seal = changelog.make_seal(alex["keyset"], vault_hex, "alex", lines)
    mine = [l["id"] for l in lines if l["by"] == "alex"]
    assert [p[0] for p in seal["covers"]] == mine
    assert seal["id"] == hashlib.sha256(unb64(seal["sig_pq"])).hexdigest()[:16]
    public = unb64(alex["mldsa_public"])
    assert changelog.seal_valid(seal, vault_hex, public)
    assert [l["id"] for l in lines if changelog.pq_checked(
        l, [seal], vault_hex, public)] == mine
    assert changelog.make_seal(alex["keyset"], vault_hex, "alex", lines,
                               [seal]) is None        # all covered now
    other = unb64(vectors["pq_keys"][1]["mldsa_public"])
    assert not changelog.seal_valid(seal, vault_hex, other)


def test_sign_pq_round_trips_with_each_backend(vectors, backend):
    owner = vectors["pq_keys"][0]
    ks, public = owner["keyset"], unb64(owner["mldsa_public"])
    message = unb64(vectors["pq_key_sigs"][0]["message"])
    sig = ac.sign_pq(ks, message)
    assert len(unb64(sig)) == ac.MLDSA_SIG_LEN
    assert ac.sign_pq(ks, message) != sig            # hedged: new each time
    assert ac.verify_pq(public, message, sig)
    assert not ac.verify_pq(public, message + b"x", sig)
    assert not ac.verify_pq(public[:-1], message, sig)
    assert not ac.verify_pq(unb64(vectors["pq_keys"][1]["mldsa_public"]),
                            message, sig)


def test_a_wrap_round_trips_with_each_backend(backend):
    ks = ac.new_keyset()
    vault_id, key = ac.new_vault_id(), ac.new_vault_key()
    wrapped = ac.wrap_key_pq(ac.public_key_of(ks), ac.mlkem_public_of(ks), key,
                             vault_id, "alex")
    assert len(unb64(wrapped)) == ac.WRAPPED_PQ_LEN
    assert ac.unwrap_key(ks, wrapped, vault_id, "alex") == key
    with pytest.raises(CryptoError):
        ac.unwrap_key(ks, wrapped, vault_id, "alexa")


def test_a_key_that_fails_the_modulus_check_is_refused(backend):
    """FIPS 203 input check: an ML-KEM key with a coefficient >= q."""
    ks = ac.new_keyset()
    bad = bytearray(ac.mlkem_public_of(ks))
    bad[0], bad[1] = 0xFF, bad[1] | 0x0F          # the first 12 bits = 4095
    with pytest.raises(Exception):
        ac.wrap_key_pq(ac.public_key_of(ks), bytes(bad), ac.new_vault_key(),
                       ac.new_vault_id(), "alex")


# ===========================================================================
# C. Across backends: one account, a device with each
# ===========================================================================
@both
def test_wraps_open_across_backends(monkeypatch):
    ks = ac.new_keyset()
    for maker, opener in ((ac.PQ_FALLBACK, ac.PQ_NATIVE),
                          (ac.PQ_NATIVE, ac.PQ_FALLBACK)):
        using(monkeypatch, maker)
        vault_id, key = ac.new_vault_id(), ac.new_vault_key()
        wrapped = ac.wrap_key_pq(ac.public_key_of(ks), ac.mlkem_public_of(ks),
                                 key, vault_id, "Mária")
        using(monkeypatch, opener)
        assert ac.unwrap_key(ks, wrapped, vault_id, "Mária") == key


@both
def test_keys_and_signatures_agree_across_backends(monkeypatch):
    ks = ac.new_keyset()
    made = {}
    for name in (ac.PQ_NATIVE, ac.PQ_FALLBACK):
        using(monkeypatch, name)
        made[name] = (ac.mlkem_public_of(ks), ac.mldsa_public_of(ks),
                      ac.sign_pq_keys(ks, "alex"))
    assert made[ac.PQ_NATIVE][:2] == made[ac.PQ_FALLBACK][:2]
    signing = ac.signing_key_of(ks)
    for signer, checker in ((ac.PQ_FALLBACK, ac.PQ_NATIVE),
                            (ac.PQ_NATIVE, ac.PQ_FALLBACK)):
        using(monkeypatch, checker)
        ac.verify_pq_keys(signing, "alex", made[signer][2])
        forged = bytearray(unb64(made[signer][2]["pq_sig_mldsa"]))
        forged[100] ^= 1
        with pytest.raises(CryptoError):
            ac.verify_pq_keys(signing, "alex", dict(
                made[signer][2],
                pq_sig_mldsa=base64.b64encode(bytes(forged)).decode()))


@both
def test_key_sigs_verify_across_backends(monkeypatch):
    ks = ac.new_keyset()
    message = b"a key message"
    sigs = {}
    for name in (ac.PQ_NATIVE, ac.PQ_FALLBACK):
        using(monkeypatch, name)
        sigs[name] = (ac.mldsa_public_of(ks), ac.sign_pq(ks, message))
    assert sigs[ac.PQ_NATIVE][0] == sigs[ac.PQ_FALLBACK][0]
    public = sigs[ac.PQ_NATIVE][0]
    for signer, checker in ((ac.PQ_FALLBACK, ac.PQ_NATIVE),
                            (ac.PQ_NATIVE, ac.PQ_FALLBACK)):
        using(monkeypatch, checker)
        assert ac.verify_pq(public, message, sigs[signer][1])
        forged = bytearray(unb64(sigs[signer][1]))
        forged[100] ^= 1
        assert not ac.verify_pq(public, message,
                                base64.b64encode(bytes(forged)).decode())


@both
def test_change_seals_verify_across_backends(vectors, monkeypatch):
    """A seal made with one backend checks with the other: one account may
    have a device with each."""
    group = vectors["pq_change_seals"]
    vault_hex, lines = group["vault_hex"], group["lines"]
    alex = vectors["pq_keys"][0]
    public = unb64(alex["mldsa_public"])
    mine = [l["id"] for l in lines if l["by"] == "alex"]
    for maker, checker in ((ac.PQ_FALLBACK, ac.PQ_NATIVE),
                           (ac.PQ_NATIVE, ac.PQ_FALLBACK)):
        using(monkeypatch, maker)
        seal = changelog.make_seal(alex["keyset"], vault_hex, "alex", lines)
        using(monkeypatch, checker)
        monkeypatch.setattr(changelog, "_CHECKED", {})
        assert changelog.seal_valid(seal, vault_hex, public)
        assert [l["id"] for l in lines if changelog.pq_checked(
            l, [seal], vault_hex, public)] == mine
        forged = bytearray(unb64(seal["sig_pq"]))
        forged[100] ^= 1
        sig = base64.b64encode(bytes(forged)).decode()
        bad = dict(seal, sig_pq=sig, id=changelog.seal_id_of(sig))
        assert not changelog.seal_valid(bad, vault_hex, public)


@both
def test_the_fallback_matches_cryptography_call_for_call():
    import pq_fallback as fb
    from cryptography.hazmat.primitives.asymmetric import mldsa, mlkem
    for i in range(3):
        seed64, seed32 = os.urandom(64), os.urandom(32)
        native = mlkem.MLKEM768PrivateKey.from_seed_bytes(seed64)
        ours = fb.MLKEM768PrivateKey.from_seed_bytes(seed64)
        public = native.public_key().public_bytes_raw()
        assert ours.public_key().public_bytes_raw() == public
        secret, ct = fb.MLKEM768PublicKey.from_public_bytes(public).encapsulate()
        assert native.decapsulate(ct) == secret == ours.decapsulate(ct)
        secret, ct = native.public_key().encapsulate()
        assert ours.decapsulate(ct) == secret
        # implicit rejection: a changed ciphertext gives the same other secret
        bad = bytes([ct[0] ^ 1]) + ct[1:]
        assert ours.decapsulate(bad) == native.decapsulate(bad) != secret
        signer_n = mldsa.MLDSA65PrivateKey.from_seed_bytes(seed32)
        signer_f = fb.MLDSA65PrivateKey.from_seed_bytes(seed32)
        assert signer_f.public_key().public_bytes_raw() == \
            signer_n.public_key().public_bytes_raw()
        signer_n.public_key().verify(signer_f.sign(b"m"), b"m")
        signer_f.public_key().verify(signer_n.sign(b"m"), b"m")


# ===========================================================================
# D. The fallback's own refusals
# ===========================================================================
@pytest.mark.skipif(not HAS_FALLBACK, reason="kyber-py / dilithium-py not installed")
def test_the_fallback_refuses_wrong_lengths_and_bad_signatures():
    import pq_fallback as fb
    from cryptography.exceptions import InvalidSignature
    for call in (lambda: fb.MLKEM768PrivateKey.from_seed_bytes(b"x" * 63),
                 lambda: fb.MLKEM768PublicKey.from_public_bytes(b"x" * 1183),
                 lambda: fb.MLDSA65PrivateKey.from_seed_bytes(b"x" * 33),
                 lambda: fb.MLDSA65PublicKey.from_public_bytes(b"x" * 1953)):
        with pytest.raises(ValueError):
            call()
    kem = fb.MLKEM768PrivateKey.from_seed_bytes(bytes(64))
    with pytest.raises(ValueError):
        kem.decapsulate(bytes(1087))
    dsa = fb.MLDSA65PrivateKey.from_seed_bytes(bytes(32))
    sig = dsa.sign(b"message")
    public = dsa.public_key()
    public.verify(sig, b"message")
    for bad_sig, data in ((sig, b"messagE"), (sig[:-1], b"message"),
                          (bytes([sig[0] ^ 1]) + sig[1:], b"message"),
                          (bytes(len(sig)), b"message")):
        with pytest.raises(InvalidSignature):
            public.verify(bad_sig, data)
    other = fb.MLDSA65PrivateKey.from_seed_bytes(bytes([1]) * 32).public_key()
    with pytest.raises(InvalidSignature):
        other.verify(sig, b"message")
