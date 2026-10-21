"""Top level for the carrier board: PcmEncryptor plus a serial key-fill port and zeroize.

Key fill (3-wire, SPI-like, from the USB-UART bridge or a programmer):
    KF_CS_N low  -> shift 240 bits MSB first on KF_SCK rising edges, KF_MOSI:
                    key[128] || session_id[64] || cfg_hash[32] || key_id[16]
    KF_CS_N high -> the shifted value is latched into volatile registers, key_loaded=1
ZEROIZE_N low (or power loss) clears the registers and key_loaded; the device then passes
the stream through unmodified until a new key is loaded.
"""
from amaranth import Module, Signal, Cat
from amaranth.lib import wiring
from amaranth.lib.wiring import In, Out

from encryptor import PcmEncryptor

KF_BITS = 128 + 64 + 32 + 16


class EncryptorTop(wiring.Component):
    pcm_clk: In(1)
    pcm_data: In(1)
    tx_clk: Out(1)
    tx_data: Out(1)
    kf_sck: In(1)
    kf_mosi: In(1)
    kf_cs_n: In(1)
    zeroize_n: In(1)
    led_lock: Out(1)
    led_started: Out(1)
    led_key: Out(1)

    def elaborate(self, platform):
        m = Module()
        m.submodules.enc = enc = PcmEncryptor()
        key = Signal(128)
        sid = Signal(64)
        cfg = Signal(32)
        kid = Signal(16)
        key_loaded = Signal()
        shreg = Signal(KF_BITS)

        sck_s = Signal(3); mosi_s = Signal(2); cs_s = Signal(3); zz_s = Signal(2)
        m.d.sync += [sck_s.eq(Cat(self.kf_sck, sck_s[:2])), mosi_s.eq(Cat(self.kf_mosi, mosi_s[:1])),
                     cs_s.eq(Cat(self.kf_cs_n, cs_s[:2])), zz_s.eq(Cat(self.zeroize_n, zz_s[:1]))]
        sck_rise = sck_s[1] & ~sck_s[2]
        cs_rise = cs_s[1] & ~cs_s[2]
        with m.If(~zz_s[1]):
            m.d.sync += [key.eq(0), sid.eq(0), cfg.eq(0), kid.eq(0), key_loaded.eq(0), shreg.eq(0)]
        with m.Elif(~cs_s[1] & sck_rise):
            m.d.sync += shreg.eq(Cat(mosi_s[1], shreg[:KF_BITS - 1]))
        with m.Elif(cs_rise):
            m.d.sync += [kid.eq(shreg[0:16]), cfg.eq(shreg[16:48]), sid.eq(shreg[48:112]),
                         key.eq(shreg[112:240]), key_loaded.eq(1), shreg.eq(0)]

        m.d.comb += [enc.key.eq(key), enc.session_id.eq(sid), enc.cfg_hash.eq(cfg), enc.key_id.eq(kid),
                     enc.enable.eq(key_loaded),
                     enc.pcm_clk.eq(self.pcm_clk), enc.pcm_data.eq(self.pcm_data),
                     self.tx_clk.eq(enc.tx_clk), self.led_lock.eq(enc.locked),
                     self.led_started.eq(enc.started & key_loaded), self.led_key.eq(key_loaded)]
        m.d.comb += self.tx_data.eq(enc.tx_data)
        return m
