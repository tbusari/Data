"""Ascon permutation and Ascon-AEAD128 engine in Amaranth HDL.

One permutation round per system-clock cycle; the AEAD engine sequences
initialisation, associated-data absorption, payload encryption and
finalisation for one PCM minor frame at a time.  Byte conventions follow
NIST SP 800-232 (lanes loaded little-endian), matched bit-for-bit to
``pcmsec.ascon`` which is verified against the official KATs.

Word mapping used by the encryptor: a 16-bit PCM word is two big-endian
bytes; payload word m of a 16-byte block (m = 0..7) occupies lane S0 (m < 4)
or S1 (m >= 4) at byte offset 2*(m % 4).  Because the lane is little-endian,
the word's high byte sits in the lower byte position of the lane:

    lane[16*j + 7  : 16*j]      = word_high_byte
    lane[16*j + 15 : 16*j + 8]  = word_low_byte          (j = m % 4)
"""
from amaranth import Module, Signal, Const, Cat, Elaboratable, unsigned
from amaranth.lib import wiring
from amaranth.lib.wiring import In, Out

ROUND_CONSTANTS = [0xF0, 0xE1, 0xD2, 0xC3, 0xB4, 0xA5, 0x96, 0x87, 0x78, 0x69, 0x5A, 0x4B]
AEAD_IV = 0x00001000808C0001   # bytes 01 00 8C 80 00 10 00 00 little-endian as a 64-bit lane


def ascon_round(m, s, r):
    """Return the five next-state expressions for round index r (0..11) applied to lanes s[0..4]."""
    x0, x1, x2, x3, x4 = s
    # constant addition (r is a Signal; select the constant)
    rc = Signal(8)
    with m.Switch(r):
        for i, c in enumerate(ROUND_CONSTANTS):
            with m.Case(i):
                m.d.comb += rc.eq(c)
    x2c = x2 ^ rc
    # substitution layer
    a0 = x0 ^ x4
    a4 = x4 ^ x3
    a2 = x2c ^ x1
    t0 = ~a0 & x1
    t1 = ~x1 & a2
    t2 = ~a2 & x3
    t3 = ~x3 & a4
    t4 = ~a4 & a0
    b0 = a0 ^ t1
    b1 = x1 ^ t2
    b2 = a2 ^ t3
    b3 = x3 ^ t4
    b4 = a4 ^ t0
    c1 = b1 ^ b0
    c0 = b0 ^ b4
    c3 = b3 ^ b2
    c2 = ~b2
    c4 = b4
    # linear diffusion
    d0 = c0 ^ c0.rotate_right(19) ^ c0.rotate_right(28)
    d1 = c1 ^ c1.rotate_right(61) ^ c1.rotate_right(39)
    d2 = c2 ^ c2.rotate_right(1) ^ c2.rotate_right(6)
    d3 = c3 ^ c3.rotate_right(10) ^ c3.rotate_right(17)
    d4 = c4 ^ c4.rotate_right(7) ^ c4.rotate_right(41)
    return d0, d1, d2, d3, d4


class AsconAEAD(wiring.Component):
    """Streaming Ascon-AEAD128 for one message per `start`.

    Protocol (all on the system clock):
      start=1 with key/nonce valid        -> initialisation (12 rounds)
      ad_valid=1 with ad_block (128 bits) -> absorb one padded AD block (exactly one block is
                                              used by the encryptor; ad_last marks it)
      pt_valid=1 with pt_word (16 bits)   -> returns ct_word next cycle; words are absorbed
                                              into the lane at word position `pt_pos` (0..7);
                                              after pt_pos==7 the engine runs 8 rounds; the
                                              caller must not present the next word until
                                              `ready` is high again
      pt_final=1 with pt_valid            -> this is the last word; `final_bytes` (2 or 1 or 0
                                              within the word is not needed: the encryptor
                                              always ends on a full 16-bit word boundary)
      after the last word the engine pads, finalises (12 rounds) and raises tag_valid with
      the 128-bit tag.
    """
    key: In(128)
    nonce: In(128)
    start: In(1)
    ad_valid: In(1)
    ad_block: In(128)
    pt_valid: In(1)
    pt_word: In(16)
    pt_pos: In(3)
    pt_final: In(1)
    ct_word: Out(16)
    ct_valid: Out(1)
    ready: Out(1)
    tag: Out(128)
    tag_valid: Out(1)

    def elaborate(self, platform):
        m = Module()
        s = [Signal(64, name=f"s{i}") for i in range(5)]
        rnd = Signal(4)          # current round index into ROUND_CONSTANTS
        rounds_left = Signal(4)
        nxt = ascon_round(m, s, rnd)

        k0 = self.key[:64]
        k1 = self.key[64:]
        n0 = self.nonce[:64]
        n1 = self.nonce[64:]

        last_pos = Signal(3)     # word position of the final payload word, for padding

        m.d.comb += self.ready.eq(0)
        m.d.sync += [self.ct_valid.eq(0), self.tag_valid.eq(0)]

        def do_rounds(n, next_state):
            m.d.sync += [rounds_left.eq(n), rnd.eq(12 - n)]
            m.next = next_state

        with m.FSM() as fsm:
            with m.State("IDLE"):
                m.d.comb += self.ready.eq(1)
                with m.If(self.start):
                    m.d.sync += [s[0].eq(AEAD_IV), s[1].eq(k0), s[2].eq(k1), s[3].eq(n0), s[4].eq(n1)]
                    do_rounds(12, "INIT_P")
            with m.State("INIT_P"):
                self._permute(m, s, nxt, rnd, rounds_left, "INIT_DONE")
            with m.State("INIT_DONE"):
                m.d.sync += [s[3].eq(s[3] ^ k0), s[4].eq(s[4] ^ k1)]
                m.next = "AD"
            with m.State("AD"):
                m.d.comb += self.ready.eq(1)
                with m.If(self.ad_valid):
                    m.d.sync += [s[0].eq(s[0] ^ self.ad_block[:64]), s[1].eq(s[1] ^ self.ad_block[64:])]
                    do_rounds(8, "AD_P")
            with m.State("AD_P"):
                self._permute(m, s, nxt, rnd, rounds_left, "AD_DONE")
            with m.State("AD_DONE"):
                m.d.sync += s[4].eq(s[4] ^ Const(1 << 63, 64))
                m.next = "PT"
            with m.State("PT"):
                m.d.comb += self.ready.eq(1)
                with m.If(self.pt_valid):
                    # keystream word = bytes at the word position, byte-swapped to PCM order
                    lane = Signal(64)
                    with m.If(self.pt_pos[2]):
                        m.d.comb += lane.eq(s[1])
                    with m.Else():
                        m.d.comb += lane.eq(s[0])
                    ks = Signal(16)
                    j = self.pt_pos[:2]
                    m.d.comb += ks.eq(lane.word_select(j, 16))
                    pt_le = Cat(self.pt_word[8:], self.pt_word[:8])      # lane byte order
                    ct_le = Signal(16)
                    m.d.comb += ct_le.eq(ks ^ pt_le)
                    m.d.sync += [self.ct_word.eq(Cat(ct_le[8:], ct_le[:8])), self.ct_valid.eq(1)]
                    # absorb: lane bytes become the ciphertext bytes (S ^= P)
                    new_lane = Signal(64)
                    m.d.comb += new_lane.eq(lane)
                    with m.Switch(j):
                        for jj in range(4):
                            with m.Case(jj):
                                m.d.comb += new_lane[16 * jj:16 * jj + 16].eq(ct_le)
                    with m.If(self.pt_pos[2]):
                        m.d.sync += s[1].eq(new_lane)
                    with m.Else():
                        m.d.sync += s[0].eq(new_lane)
                    with m.If(self.pt_final):
                        m.d.sync += last_pos.eq(self.pt_pos)
                        with m.If(self.pt_pos == 7):
                            do_rounds(8, "PT_P_LAST")     # full final block: pad into a fresh block
                        with m.Else():
                            m.next = "PAD"
                    with m.Elif(self.pt_pos == 7):
                        do_rounds(8, "PT_P")
            with m.State("PT_P"):
                self._permute(m, s, nxt, rnd, rounds_left, "PT")
            with m.State("PT_P_LAST"):
                self._permute(m, s, nxt, rnd, rounds_left, "PAD_FRESH")
            with m.State("PAD_FRESH"):
                m.d.sync += s[0].eq(s[0] ^ Const(1, 64))
                m.next = "FINAL_K"
            with m.State("PAD"):
                # final word was at position p (0..6); 0x01 goes at byte offset 2*(p+1) of the
                # block, i.e. lane (p+1)//4, lane bit 16*((p+1)%4)
                p1 = Signal(3)
                m.d.comb += p1.eq(last_pos + 1)
                with m.If(p1[2]):
                    m.d.sync += s[1].eq(s[1] ^ (Const(1, 64) << (16 * p1[:2])))
                with m.Else():
                    m.d.sync += s[0].eq(s[0] ^ (Const(1, 64) << (16 * p1[:2])))
                m.next = "FINAL_K"
            with m.State("FINAL_K"):
                m.d.sync += [s[2].eq(s[2] ^ k0), s[3].eq(s[3] ^ k1)]
                do_rounds(12, "FINAL_P")
            with m.State("FINAL_P"):
                self._permute(m, s, nxt, rnd, rounds_left, "TAG")
            with m.State("TAG"):
                m.d.sync += [self.tag.eq(Cat(s[3] ^ k0, s[4] ^ k1)), self.tag_valid.eq(1)]
                m.next = "IDLE"
        return m

    @staticmethod
    def _permute(m, s, nxt, rnd, rounds_left, done_state):
        for i in range(5):
            m.d.sync += s[i].eq(nxt[i])
        m.d.sync += [rnd.eq(rnd + 1), rounds_left.eq(rounds_left - 1)]
        with m.If(rounds_left == 1):
            m.next = done_state
