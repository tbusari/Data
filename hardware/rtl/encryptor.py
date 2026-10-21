"""Bump-in-the-wire PCM encryptor (profile A) in Amaranth HDL.

    BCU/101 ──clk/data──► PcmEncryptor ──clk/data──► nanoTX

Structure
---------
EncryptorCore  word-level: for each received 16-bit word at frame index idx (0..99) it
               produces the transmitted word: sync/SFID pass through, word 3 = frame
               counter low 16 bits, word 4 = security-channel word, words 5..95 =
               Ascon-AEAD128 ciphertext, words 96..99 = 64-bit tag.  Mirrors
               pcmsec.secure.Encryptor exactly (same nonce, AD, SEC record, fc rules).
PcmEncryptor   serial: samples the incoming bit clock/data on the system clock, finds the
               32-bit sync pattern, assembles words, drives the core, and re-serialises
               the processed words with a fixed latency of 32 bit periods (9.8 us at
               3.2768 Mb/s).  Output data changes on the opposite clock edge to the one
               it samples on.  Before lock, bits pass through with the same latency.

Keys and identity are plain input ports here (key, session_id, cfg_hash, key_id); a
key-fill interface writes them into volatile registers in the top-level wrapper.
"""
from amaranth import Module, Signal, Const, Cat, Mux, Array, unsigned
from amaranth.lib import wiring
from amaranth.lib.wiring import In, Out

from ascon_core import AsconAEAD

SYNC_PATTERN = 0xFE6B2840
WORDS_PER_MINOR = 100
PAYLOAD_START = 5
TAG_START = 96
PROFILE_A = 0xA
SEC_VERSION = 1


def swap16(w):
    """PCM word (big-endian bytes) -> little-endian lane order, and back."""
    return Cat(w[8:16], w[0:8])


class EncryptorCore(wiring.Component):
    key: In(128)
    session_id: In(64)
    cfg_hash: In(32)
    key_id: In(16)
    word_in: In(16)
    word_strobe: In(1)
    word_idx: In(7)             # 0..99, valid with word_strobe
    frame_valid: In(1)          # the frame synchroniser is locked (else pass through)
    word_out: Out(16)
    out_valid: Out(1)
    fc: Out(48)
    started: Out(1)

    def elaborate(self, platform):
        m = Module()
        m.submodules.aead = aead = AsconAEAD()

        fc = Signal(48)
        started = Signal()
        sfid = Signal(16)
        counter_hi = Signal(32)
        sec_word = Signal(16)
        m.d.comb += [self.fc.eq(fc), self.started.eq(started), aead.key.eq(self.key)]

        # ---- security-channel record (64 bytes), word i = bytes[2i]<<8 | bytes[2i+1] ----
        # struct ">8sIIBBH8s36s": sid | counter_hi | cfg_hash | ver/prof | tag_words | key_id | dtag | rsv
        rec_bytes = [Signal(8, name=f"rec{i}") for i in range(28)]
        sid_bytes = [self.session_id[8 * i:8 * i + 8] for i in range(8)]          # bytes as stored
        m.d.comb += [rec_bytes[i].eq(sid_bytes[i]) for i in range(8)]
        m.d.comb += [rec_bytes[8 + i].eq(counter_hi[8 * (3 - i):8 * (3 - i) + 8]) for i in range(4)]   # big-endian
        m.d.comb += [rec_bytes[12 + i].eq(self.cfg_hash[8 * (3 - i):8 * (3 - i) + 8]) for i in range(4)]
        m.d.comb += [rec_bytes[16].eq((SEC_VERSION << 4) | PROFILE_A), rec_bytes[17].eq(4),
                     rec_bytes[18].eq(self.key_id[8:16]), rec_bytes[19].eq(self.key_id[0:8])]
        m.d.comb += [rec_bytes[20 + i].eq(0) for i in range(8)]                     # deferred tag (profile B only)
        rec_words = Array([Cat(rec_bytes[2 * i + 1], rec_bytes[2 * i]) for i in range(14)])
        sec_sel = Signal(16)
        with m.If(sfid < 14):
            m.d.comb += sec_sel.eq(rec_words[sfid[:4]])
        with m.Else():
            m.d.comb += sec_sel.eq(0)

        # ---- nonce = session_id || fc (6 bytes big-endian) || profile || 0 ----
        fc_be = Cat(*[fc[8 * (5 - i):8 * (5 - i) + 8] for i in range(6)])
        m.d.comb += aead.nonce.eq(Cat(self.session_id, fc_be, Const(PROFILE_A, 8), Const(0, 8)))

        # ---- per-word processing ----
        pend = Signal(16)
        pend_idx = Signal(7)
        fc_lo = Signal(16)
        ad_block = Signal(128)
        m.d.comb += ad_block.eq(Cat(swap16(sfid), swap16(fc_lo), swap16(sec_word), Const(0x01, 8), Const(0, 72)))
        tag_words = Array([Cat(aead.tag[8 * (2 * i + 1):8 * (2 * i + 1) + 8], aead.tag[16 * i:16 * i + 8])
                           for i in range(4)])

        m.d.sync += [self.out_valid.eq(0), aead.start.eq(0), aead.ad_valid.eq(0), aead.pt_valid.eq(0),
                     aead.pt_final.eq(0)]

        def emit(value):
            m.d.sync += [self.word_out.eq(value), self.out_valid.eq(1)]

        with m.FSM():
            with m.State("IDLE"):
                with m.If(self.word_strobe):
                    m.d.sync += [pend.eq(self.word_in), pend_idx.eq(self.word_idx)]
                    with m.If(~self.frame_valid):
                        emit(self.word_in)
                    with m.Else():
                        with m.Switch(self.word_idx):
                            with m.Case(0, 1):
                                emit(self.word_in)
                            with m.Case(2):
                                emit(self.word_in)
                                m.d.sync += sfid.eq(self.word_in)
                                m.next = "SFID"
                            with m.Case(3):
                                with m.If(started):
                                    emit(fc[:16])
                                    m.d.sync += fc_lo.eq(fc[:16])
                                with m.Else():
                                    emit(self.word_in)
                            with m.Case(4):
                                with m.If(started):
                                    emit(sec_sel)
                                    m.d.sync += sec_word.eq(sec_sel)
                                    m.next = "AD"
                                with m.Else():
                                    emit(self.word_in)
                            with m.Default():
                                with m.If(~started):
                                    emit(self.word_in)
                                with m.Elif(self.word_idx < TAG_START):
                                    m.next = "PT"
                                with m.Else():
                                    m.next = "TAG"
            with m.State("SFID"):
                # alignment: fc & 31 must equal SFID; never move backwards (no nonce reuse)
                sfid5 = sfid[:5]
                with m.If(~started):
                    with m.If(sfid == 0):
                        m.d.sync += [started.eq(1), fc.eq(0), counter_hi.eq(0), aead.start.eq(1)]
                    m.next = "IDLE"
                with m.Else():
                    fc_al = Signal(48)
                    with m.If(fc[:5] != sfid5):
                        m.d.comb += fc_al.eq(Cat(sfid5, (fc >> 5) + 1))
                    with m.Else():
                        m.d.comb += fc_al.eq(fc)
                    m.d.sync += fc.eq(fc_al)
                    with m.If(sfid5 == 0):
                        m.d.sync += counter_hi.eq(fc_al[16:48])
                    m.d.sync += aead.start.eq(1)
                    m.next = "IDLE"
            with m.State("AD"):
                # sec_word is now registered, so ad_block (combinational from sfid, fc_lo,
                # sec_word) is current; hand it to the engine once initialisation is done
                with m.If(aead.ready):
                    m.d.sync += [aead.ad_block.eq(ad_block), aead.ad_valid.eq(1)]
                    m.next = "IDLE"
            with m.State("PT"):
                with m.If(aead.ready):
                    pos = Signal(3)
                    m.d.comb += pos.eq((pend_idx - PAYLOAD_START)[:3])
                    m.d.sync += [aead.pt_word.eq(pend), aead.pt_pos.eq(pos), aead.pt_valid.eq(1),
                                 aead.pt_final.eq(pend_idx == TAG_START - 1)]
                    m.next = "PT_WAIT"
            with m.State("PT_WAIT"):
                with m.If(aead.ct_valid):
                    emit(aead.ct_word)
                    m.next = "IDLE"
            with m.State("TAG"):
                tag_ready = Signal()
                with m.If(aead.tag_valid):
                    m.d.sync += tag_ready.eq(1)
                with m.If(aead.ready | tag_ready | aead.tag_valid):
                    # the engine returns to IDLE (ready) after raising tag_valid; the tag
                    # register holds its value until the next start
                    emit(tag_words[(pend_idx - TAG_START)[:2]])
                    with m.If(pend_idx == WORDS_PER_MINOR - 1):
                        m.d.sync += fc.eq(fc + 1)
                        m.d.sync += tag_ready.eq(0)
                    m.next = "IDLE"
        return m


class PcmEncryptor(wiring.Component):
    """Serial wrapper: PCM clock/data in, PCM clock/data out, fixed 32-bit latency."""
    key: In(128)
    session_id: In(64)
    cfg_hash: In(32)
    key_id: In(16)
    enable: In(1)               # 0: pass the stream through unmodified (no key loaded)
    pcm_clk: In(1)
    pcm_data: In(1)
    tx_clk: Out(1)
    tx_data: Out(1)
    locked: Out(1)
    started: Out(1)

    def __init__(self, sample_on_rising=True, sync_tolerance=2):
        super().__init__()
        self.sample_on_rising = sample_on_rising
        self.sync_tolerance = sync_tolerance

    def elaborate(self, platform):
        m = Module()
        m.submodules.core = core = EncryptorCore()
        m.d.comb += [core.key.eq(self.key), core.session_id.eq(self.session_id),
                     core.cfg_hash.eq(self.cfg_hash), core.key_id.eq(self.key_id),
                     self.started.eq(core.started)]

        # ---- input synchronisers and edge detection ----
        clk_s = Signal(3)
        dat_s = Signal(2)
        m.d.sync += [clk_s.eq(Cat(self.pcm_clk, clk_s[:2])), dat_s.eq(Cat(self.pcm_data, dat_s[:1]))]
        rising = clk_s[1] & ~clk_s[2]
        falling = ~clk_s[1] & clk_s[2]
        sample_edge = rising if self.sample_on_rising else falling
        drive_edge = falling if self.sample_on_rising else rising
        m.d.comb += self.tx_clk.eq(clk_s[1])

        # ---- deserialiser, frame sync ----
        shreg = Signal(32)
        bitcnt = Signal(4)
        word_idx = Signal(7)
        locked = Signal()
        misses = Signal(2)
        word_strobe = Signal()
        word_val = Signal(16)
        m.d.comb += self.locked.eq(locked)
        m.d.sync += word_strobe.eq(0)

        shreg_next = Cat(dat_s[1], shreg[:31])
        sync_err = Signal(6)
        diff = shreg_next ^ Const(SYNC_PATTERN, 32)
        m.d.comb += sync_err.eq(sum(diff[i] for i in range(32)))
        sync_hit = sync_err == 0
        sync_near = sync_err <= self.sync_tolerance

        with m.If(sample_edge):
            m.d.sync += shreg.eq(shreg_next)
            with m.If(~locked & sync_hit):
                # the 32 bits just completed are words 0-1 of a frame
                m.d.sync += [locked.eq(1), misses.eq(0), bitcnt.eq(0), word_idx.eq(2),
                             word_strobe.eq(1), word_val.eq(shreg_next[:16])]   # deliver word 1
            with m.Elif(bitcnt == 15):
                m.d.sync += [bitcnt.eq(0), word_strobe.eq(1), word_val.eq(shreg_next[:16])]
                with m.If(locked):
                    with m.If(word_idx == 1):
                        with m.If(sync_near):
                            m.d.sync += [misses.eq(0), word_idx.eq(2)]
                        with m.Elif(misses == 1):
                            m.d.sync += [locked.eq(0), misses.eq(0)]
                        with m.Else():
                            m.d.sync += [misses.eq(misses + 1), word_idx.eq(2)]
                    with m.Elif(word_idx == WORDS_PER_MINOR - 1):
                        m.d.sync += word_idx.eq(0)
                    with m.Else():
                        m.d.sync += word_idx.eq(word_idx + 1)
            with m.Else():
                m.d.sync += bitcnt.eq(bitcnt + 1)

        # word delivered to the core: index of the word just completed
        idx_done = Signal(7)
        with m.If(word_idx == 0):
            m.d.comb += idx_done.eq(WORDS_PER_MINOR - 1)
        with m.Else():
            m.d.comb += idx_done.eq(word_idx - 1)
        m.d.comb += [core.word_in.eq(word_val), core.word_strobe.eq(word_strobe),
                     core.word_idx.eq(idx_done), core.frame_valid.eq(locked & self.enable)]

        # ---- two-stage word pipeline and serialiser (latency 32 bits) ----
        stage = Signal(16)
        tx_word = Signal(16)
        obit = Signal(4)
        with m.If(core.out_valid):
            m.d.sync += stage.eq(core.word_out)
        with m.If(word_strobe):
            m.d.sync += [tx_word.eq(stage), obit.eq(0)]
        with m.If(drive_edge):
            m.d.sync += [self.tx_data.eq(tx_word.bit_select(~obit, 1)), obit.eq(obit + 1)]   # bit 15 - obit
        return m
