"""RTL simulations (Amaranth pysim) against the pcmsec reference. Skipped if amaranth is absent."""
import os, sys
import pytest

amaranth = pytest.importorskip("amaranth")
RTL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hardware", "rtl")
sys.path.insert(0, RTL)


def test_aead_engine_matches_python():
    import random
    from test_ascon_core import run_case
    rnd = random.Random(11)
    for nwords in (3, 8, 91):
        key, nonce, ad = rnd.randbytes(16), rnd.randbytes(16), rnd.randbytes(6)
        words = [rnd.getrandbits(16) for _ in range(nwords)]
        assert run_case(key, nonce, ad, words) == (True, True)


def test_serial_encryptor_matches_python_and_decrypts():
    from test_encryptor import run
    r = run(n_frames=46, seed=2, preamble_bits=301)       # ~45 s; 46 frames give the ground a full security-channel header
    assert r["frames_recovered"] == 45
    assert r["bit_exact_vs_python"] == 45
    assert r["decrypted_ok"] == 45
    assert r["cfg_match"] is True
