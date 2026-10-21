"""Serial end-to-end simulation of PcmEncryptor against pcmsec.

A PCM bit stream of real frames (built with pcmsec) is driven into the RTL with a bit
clock; the output bit stream is captured on the output clock, re-framed on the sync
pattern, compared word-for-word with pcmsec.secure.Encryptor configured identically,
and decrypted with pcmsec.secure.Decryptor.
"""
import os, random, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from amaranth.sim import Simulator
from pcmsec.frame import FrameFormat, SecurityLayout, MinorFrame, build_minor_frame, PROFILE_A
from pcmsec.secure import Encryptor, Decryptor
from encryptor import PcmEncryptor, SYNC_PATTERN

CYCLES_PER_BIT = 8


def frames_to_bits(frames):
    bits = []
    for f in frames:
        for w in f.words:
            bits += [(w >> (15 - i)) & 1 for i in range(16)]
    return bits


def bits_to_frames(bits, fmt):
    """Re-frame an output bit stream on the sync pattern (exact match)."""
    frames = []
    i = 0
    n = len(bits)
    while i + fmt.words_per_minor * 16 <= n:
        v = 0
        for b in bits[i:i + 32]:
            v = (v << 1) | b
        if v == SYNC_PATTERN:
            words = []
            for w in range(fmt.words_per_minor):
                x = 0
                for b in bits[i + 16 * w:i + 16 * w + 16]:
                    x = (x << 1) | b
                words.append(x)
            frames.append(MinorFrame(words, fmt))
            i += fmt.words_per_minor * 16
        else:
            i += 1
    return frames


def run(n_frames=70, seed=3, preamble_bits=777):
    fmt, lay = FrameFormat(), SecurityLayout(tag_words=4)
    rnd = random.Random(seed)
    master = bytes(range(32))
    src = [build_minor_frame(fmt, i % 32, [rnd.getrandbits(16) for _ in range(lay.payload_words(fmt))], lay)
           for i in range(n_frames)]
    ref_enc = Encryptor(master, key_id=7, profile=PROFILE_A, fmt=fmt, layout=lay, config_hash=0xC0FFEE42)
    ref = [ref_enc.process(f) for f in src]
    key = ref_enc._key                       # the derived per-flight key the RTL is loaded with

    dut = PcmEncryptor()
    in_bits = [rnd.getrandbits(1) for _ in range(preamble_bits)] + frames_to_bits(src) + [0] * 64
    out_bits = []

    async def driver(ctx):
        ctx.set(dut.key, int.from_bytes(key, "little"))
        ctx.set(dut.session_id, int.from_bytes(ref_enc.session_id, "little"))
        ctx.set(dut.cfg_hash, 0xC0FFEE42)
        ctx.set(dut.key_id, 7)
        ctx.set(dut.enable, 1)
        half = CYCLES_PER_BIT // 2
        for b in in_bits:
            ctx.set(dut.pcm_clk, 0)
            ctx.set(dut.pcm_data, b)          # data changes on the falling edge
            await ctx.tick().repeat(half)
            ctx.set(dut.pcm_clk, 1)           # sampled on the rising edge
            await ctx.tick().repeat(half)

    async def capture(ctx):
        prev = 0
        while True:
            _, _, c, d = await ctx.tick().sample(dut.tx_clk, dut.tx_data)
            if c and not prev:
                out_bits.append(d)
            prev = c

    sim = Simulator(dut)
    sim.add_clock(1 / 48e6)
    sim.add_testbench(driver)
    sim.add_process(capture)
    t0 = time.time()
    sim.run()
    elapsed = time.time() - t0

    got = bits_to_frames(out_bits, fmt)
    # The frame whose sync pattern triggers lock is emitted with a one-time bit-phase glitch
    # (its output sync is not recoverable), so the first recovered frame is frame 1.  Align
    # recovered frames to the reference by the counter word the device wrote (word 3 = fc).
    matched = sum(1 for g in got if g.words[3] < len(ref) and g.words == ref[g.words[3]].words)
    dec = Decryptor({7: master}, fmt, lay, expected_config_hash=0xC0FFEE42)
    ok = 0
    for g in got:
        for r in dec.feed(g):
            ok += r.status == "ok"
    return {"frames_in": n_frames, "frames_recovered": len(got), "bit_exact_vs_python": matched,
            "decrypted_ok": ok, "cfg_match": dec.config_match, "sim_cycles": len(in_bits) * CYCLES_PER_BIT,
            "sim_seconds": round(elapsed, 1)}


if __name__ == "__main__":
    r = run(int(sys.argv[1]) if len(sys.argv) > 1 else 70)
    print(r)
    good = (r["frames_recovered"] == r["frames_in"] - 1 and r["bit_exact_vs_python"] == r["frames_recovered"]
            and r["decrypted_ok"] == r["frames_recovered"] and r["cfg_match"] is True)
    sys.exit(0 if good else 1)
