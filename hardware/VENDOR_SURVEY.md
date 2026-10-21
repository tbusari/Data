# Vendor Survey: Hardware for the Bump-in-the-Wire PCM Encryptor

Scope: what can be bought to encrypt the Chapter 4 PCM stream between the KAM-500
BCU/101 and the Quasonix nanoTX, and what has to be built. Search date: October 2026.
Vendor sites (curtisswrightds.com, quasonix.com, lumi-star.com, telemetry.org) were
blocked by this environment's network policy, so entries rest on search-engine summaries
of those pages and on secondary sources; every figure is marked for verification.

## 1. Commercial encryptors (buy)

| Product | What it is | Fit | Status |
|---|---|---|---|
| **Curtiss-Wright MESP-100-2** | Two-channel encrypt/decrypt module stack for ARTM telemetry, AES-256, built around a NIST/FIPS 140-2 certified crypto module from a third-party vendor. Five connectors per stack: J4 plaintext in (and decrypted plaintext out, TTL), J1 plaintext/encrypted out to transmitter, J5 ciphertext in for decryption, J3 key fill, J2 power. Successor of the MESP-100-1 described in Cook's ITC 2021 paper. | Exactly the function the paper proposes, as a product. Likely the right answer for a range customer; for a student program the open questions are price, lead time, export classification, whether the ground side needs a second unit or software, and whether it preserves the Chapter 4 frame structure (sync/SFID in the clear) or re-frames the stream. | **Verify**: datasheet, max bit rate (3.2768 Mb/s needed), clock/data levels (TTL vs RS-422), weight/power, FIPS certificate number on the NIST CMVP list. |
| **Tualcom telemetry transmitters** | IRIG-106 SDR-based transmitters with optional AES-256 data encryption, FEC and randomizer; data interfaces Ethernet, TTL, RS-422/485/232. | Encryption inside the transmitter, so it replaces the nanoTX rather than adding to it; receiver side must match. Not a drop-in. | **Verify** availability to a US university and ground-side decryption path. |
| L3Harris KGV-72 and other Type 1 devices | Government crypto for classified telemetry. | Not applicable to an unclassified student program. | n/a |

Conclusion: a COTS device exists (MESP-100-2). It should be priced before any build.
What does **not** exist as a product is a small open device whose frame layout, nonce
construction and configuration-hash channel are the ones this paper defines; that is the
build below, and it is also what makes the research contribution reproducible.

## 2. Interfaces on either side of the device (what the build must match)

| Side | Fact | Source / status |
|---|---|---|
| KAD/BCU/101 encoder output | Differential RS-422 outputs for clock and data, plus buffered TTL outputs for NRZ-L data and bit/word/minor-frame/major-frame pulses. Up to 20 Mb/s, any sync word and sub-frame strategy. | Curtiss-Wright product page summary. **Verify** pin assignments in the KAM-500 databook / BCU/101 manual, and whether the minor-frame pulse output is wired out (it would simplify frame sync, but the RTL below does not depend on it). |
| nanoTX baseband input | Ordered by interface code: TTL (10 kOhm to ground), LVDS, or RS-422 (120 Ohm differential); some builds switch TTL/RS-422 by serial command (BT). Connector: 16-pin Samtec nano; TTL pigtail option on 15-pin Nano-D. Clock-free option exists (internal bit sync). | nanoTX manual summaries. **Verify** which interface code the loaned unit carries; the device must drive that level. |
| Clock/data timing | NRZ-L data with a bit clock; which clock edge the BCU/101 changes data on and which edge the nanoTX samples on must be read from both manuals. The RTL has a polarity parameter for each side. | **Verify**. |

## 3. FPGA options (build)

No off-the-shelf FPGA module with RS-422 I/O in a small form factor was found; every
option needs a carrier board with RS-422 transceivers, power and connectors, so the
carrier is designed in `hardware/pcb/` regardless of which FPGA is chosen.

| Option | Device | Notes | Fit |
|---|---|---|---|
| **Lattice iCE40UP5K** (bare chip, QFN-48) | 5280 LUT4, 120 kbit BRAM, 1 Mbit SPRAM, 3.3 V I/O, industrial grade available, fully open toolchain (yosys/nextpnr, used here). | The encryptor synthesises to well under the device (see `hardware/rtl/synth_report.md`). Cheapest, smallest, no proprietary tools. Industrial temperature variant needed for the airframe. | **Baseline choice** for the carrier design. |
| Lattice ECP5-25F | 24 k LUT, open toolchain. OrangeCrab module is discontinued per vendor page; bare chip in BGA. | Headroom for profile B, Chapter 7 packetiser or a soft CPU later. BGA raises assembly cost. | Alternative. |
| Digilent Cmod A7-35T | Artix-7 on a 48-pin DIP module, 20 k LUT, 44 I/O, 3.3-5.5 V supply, 4 MB QSPI flash. | Fast path to a prototype: a DIP socket on the carrier, no BGA work. Commercial temperature grade (verify). Needs Vivado. | **Prototype choice** if the team wants a working unit before the custom board is assembled; the carrier has a footprint option for it. |
| Trenz TE0710, Alchitry Au V2 | Artix-7 modules. | No specifications surfaced in the search; check vendor pages for temperature grade and I/O voltage. | Alternatives. |
| Microchip IGLOO2 / SmartFusion2 | Flash-based FPGA, industrial junction range, LVDS I/O, instant-on, immune to configuration upsets. | The most radiation/upset-tolerant choice for flight; proprietary tools; higher cost. | Later flight-grade revision. |
| Industrial XMC/PCIe RS-422 FPGA cards (TEWS TXMC633, ALPHI PCIe-Mini-DIO) | Rugged form factors with RS-422 I/O. TXMC633 is discontinued (last-time buy March 2026). | Wrong form factor and host requirement for a rocket; listed for completeness. | No. |

## 4. RS-422 transceivers and supporting parts

| Function | Part | Key figures | Note |
|---|---|---|---|
| RS-422 receiver (from BCU/101) | TI AM26LV32 (quad), 3.3 V | Pin-compatible family with AM26LV31; industrial -40 to +85 C | Verify receiver speed grade; 3.2768 Mb/s is far below the family's 32 Mb/s driver rating. |
| RS-422 driver (to nanoTX) | TI AM26LV31 (quad), 3.3 V, 32 Mb/s, -45 to +85 C; AM26LV31E-EP for -55 to +105 C and 8 kV ESD | Active part; DS26LV31T is discontinued and TI points to AM26LV31E as pin-compatible | Enhanced-product variant for the flight unit. |
| TTL option | 74LVC-class buffers with 5 V-tolerant inputs | For units ordered with TTL baseband | Populate one of the two output paths. |
| Power | 28 V (vehicle bus) to 5 V buck, then 3.3 V / 1.2 V LDOs for the FPGA | iCE40UP5K core 1.2 V, I/O 3.3 V | Reverse-polarity and transient protection on the bus input. |
| Configuration | SPI NOR flash (e.g., 4 Mbit) | iCE40 loads from SPI flash at power-up | Bitstream is unencrypted on iCE40: keys must never live in the bitstream (they are loaded at run time through the key-fill port into volatile registers). |
| Key fill | USB-UART (FT230X-class) or SPI header, plus ZEROIZE pushbutton | Volatile key store, cleared on power loss and on zeroize | Matches the MESP-100 concept of a separate key-fill connector. |
| Oscillator | 48 MHz, 3.3 V | System clock; 14.6 cycles per PCM bit at 3.2768 Mb/s | Any 24-100 MHz source works; 48 MHz suits a future USB soft core. |

## 5. Open-source Ascon hardware for comparison

Published FPGA figures for Ascon-128 class cores: about 580 LUT / 420 FF for a serialized
iCE40HX1K design; 944 LUT / 734 FF at 181 MHz (Kintex-7, encryption with tag); 1.2-3.7 k LUT
for high-throughput Artix-7 variants; CAST ASCON-F commercial core 1.2 k LUT at 475 MHz on
Kintex-7. The core in `hardware/rtl/` is a one-round-per-cycle design, which is the
appropriate point for a 3.3 Mb/s link: the cipher needs about 150 cycles per 100-word
frame against the 22,000 system-clock cycles the frame occupies at 48 MHz.

## 6. Sources

- Curtiss-Wright MESP-100-2 demonstration video page and "Securing Telemetry Data with
  Commercial Encryption Standards" white paper (curtisswrightds.com, via search summary);
  Cook, "Commercial Encryption to Secure Your Telemetry Data", ITC 2021.
- Curtiss-Wright KAD/BCU/101 and KAD/ENC/005 product pages (RS-422 and TTL outputs).
- Quasonix nanoTX Installation and Operation Manual (interface codes, connectors), via
  manualslib summary.
- Tualcom telemetry transmitters product page (AES-256 option).
- TI AM26LV31 / AM26LV32 / DS26LV31T product pages.
- Digilent Cmod A7 reference page; Lattice OrangeCrab page (discontinued); 1BitSquared.
- Ascon hardware: AhmetMALAL/ascon-vhdl (GitHub), NIST LWC Workshop 2023 "Hardware
  Implementation of ASCON", CAST ASCON-F product page, 2026 serialized-ASCON study
  (Scientific Reports).
