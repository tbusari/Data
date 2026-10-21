"""Simulate the Amaranth AEAD engine against pcmsec.ascon (KAT-verified) for the
encryptor's message shapes: 6-byte AD block, payload of N 16-bit words."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from amaranth.sim import Simulator
from pcmsec import ascon
from ascon_core import AsconAEAD


def pad_block(b: bytes) -> int:
    p = b + b"\x01" + b"\x00" * (16 - len(b) - 1)
    return int.from_bytes(p, "little")


def run_case(key, nonce, ad, words):
    dut = AsconAEAD()
    out = {}

    async def tb(ctx):
        ctx.set(dut.key, int.from_bytes(key, "little"))
        ctx.set(dut.nonce, int.from_bytes(nonce, "little"))
        ctx.set(dut.start, 1); await ctx.tick(); ctx.set(dut.start, 0)
        while not ctx.get(dut.ready):
            await ctx.tick()
        ctx.set(dut.ad_block, pad_block(ad)); ctx.set(dut.ad_valid, 1); await ctx.tick(); ctx.set(dut.ad_valid, 0)
        ct = []
        for i, w in enumerate(words):
            while not ctx.get(dut.ready):
                await ctx.tick()
            ctx.set(dut.pt_word, w); ctx.set(dut.pt_pos, i % 8); ctx.set(dut.pt_valid, 1)
            ctx.set(dut.pt_final, 1 if i == len(words) - 1 else 0)
            await ctx.tick()
            ctx.set(dut.pt_valid, 0); ctx.set(dut.pt_final, 0)
            assert ctx.get(dut.ct_valid)
            ct.append(ctx.get(dut.ct_word))
        for _ in range(40):
            await ctx.tick()
            if ctx.get(dut.tag_valid):
                out["tag"] = ctx.get(dut.tag).to_bytes(16, "little")
                break
        out["ct"] = ct

    sim = Simulator(dut)
    sim.add_clock(1e-8)
    sim.add_testbench(tb)
    sim.run()
    pt = b"".join(w.to_bytes(2, "big") for w in words)
    ct_ref, tag_ref = ascon.aead_encrypt(key, nonce, ad, pt)
    ct_rtl = b"".join(w.to_bytes(2, "big") for w in out["ct"])
    return ct_rtl == ct_ref, out.get("tag") == tag_ref


if __name__ == "__main__":
    rnd = random.Random(5)
    ok = 0; n = 0
    for nwords in (1, 3, 7, 8, 9, 16, 91, 93, 95):
        key = rnd.randbytes(16); nonce = rnd.randbytes(16); ad = rnd.randbytes(6)
        words = [rnd.getrandbits(16) for _ in range(nwords)]
        c, t = run_case(key, nonce, ad, words)
        n += 1; ok += (c and t)
        print(f"words={nwords:3d} ciphertext {'OK' if c else 'FAIL'} tag {'OK' if t else 'FAIL'}")
    print(f"{ok}/{n} cases match pcmsec.ascon")
    sys.exit(0 if ok == n else 1)
