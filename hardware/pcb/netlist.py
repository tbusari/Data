#!/usr/bin/env python3
"""Schematic-as-code for the PCM encryptor carrier board.

Defines parts, pins and nets in Python and writes a KiCad netlist
(`pcm_encryptor.net`, the S-expression format pcbnew imports via
File > Import > Netlist) plus a human-readable connectivity table and a BOM.

Pin numbers for the FPGA and transceivers are taken from the package pinouts
named in the comments; every pin number marked TBD must be confirmed against
the datasheet before the netlist is imported.  The board is deliberately
simple: one FPGA, RS-422 in and out with a TTL alternative, power, SPI
configuration flash, a key-fill UART, a zeroize input and status LEDs.

    python3 netlist.py            # writes pcm_encryptor.net, connectivity.md, bom.csv
"""
from __future__ import annotations
from dataclasses import dataclass, field
import csv, datetime, os

HERE = os.path.dirname(os.path.abspath(__file__))


@dataclass
class Part:
    ref: str
    value: str
    footprint: str
    description: str = ""
    mpn: str = ""
    pins: dict[str, str] = field(default_factory=dict)   # pin number -> pin name

    def pin(self, number: str) -> "PinRef":
        if number not in self.pins:
            raise KeyError(f"{self.ref} has no pin {number}")
        return PinRef(self, number)


@dataclass(frozen=True)
class PinRef:
    part: Part
    number: str


class Netlist:
    def __init__(self):
        self.parts: list[Part] = []
        self.nets: dict[str, list[PinRef]] = {}

    def add(self, part: Part) -> Part:
        self.parts.append(part)
        return part

    def net(self, name: str, *pins: PinRef) -> None:
        self.nets.setdefault(name, []).extend(pins)

    # ---- outputs ------------------------------------------------------------
    def kicad(self) -> str:
        q = lambda s: '"' + str(s).replace('"', '\\"') + '"'
        out = ['(export (version "E")',
               f'  (design (source {q("netlist.py")}) (date {q(datetime.date.today().isoformat())}) (tool {q("pcmsec netlist.py")}))',
               '  (components']
        for p in self.parts:
            out.append(f'    (comp (ref {q(p.ref)}) (value {q(p.value)}) (footprint {q(p.footprint)}) '
                       f'(fields (field (name "MPN") {q(p.mpn)}) (field (name "Description") {q(p.description)})))')
        out.append('  )')
        out.append('  (nets')
        for i, (name, pins) in enumerate(sorted(self.nets.items()), start=1):
            out.append(f'    (net (code {q(i)}) (name {q(name)})')
            for pr in pins:
                out.append(f'      (node (ref {q(pr.part.ref)}) (pin {q(pr.number)}) (pinfunction {q(pr.part.pins[pr.number])}))')
            out.append('    )')
        out.append('  )')
        out.append(')')
        return "\n".join(out) + "\n"

    def connectivity_md(self) -> str:
        lines = ["# Connectivity", "", "| Net | Connections |", "|---|---|"]
        for name, pins in sorted(self.nets.items()):
            lines.append(f"| `{name}` | " + ", ".join(f"{p.part.ref}.{p.number} ({p.part.pins[p.number]})" for p in pins) + " |")
        return "\n".join(lines) + "\n"

    def bom_rows(self):
        return [(p.ref, p.value, p.mpn, p.footprint, p.description) for p in self.parts]

    def check(self) -> list[str]:
        problems = []
        used = {(p.part.ref, p.number) for pins in self.nets.values() for p in pins}
        for p in self.parts:
            for n, nm in p.pins.items():
                if (p.ref, n) not in used and not nm.startswith("NC"):
                    problems.append(f"unconnected pin {p.ref}.{n} ({nm})")
        for name, pins in self.nets.items():
            if len(pins) < 2:
                problems.append(f"net {name} has a single node")
        return problems


def build() -> Netlist:
    nl = Netlist()

    # ---- FPGA: Lattice iCE40UP5K-SG48 (QFN-48). Pin numbers below are the SG48 package;
    # confirm against the iCE40 UltraPlus pinout before import (marked TBD where the design
    # does not care which I/O is used). ----
    fpga_pins = {
        "1": "GND_PAD", "9": "VCC_1V2", "22": "VCC_1V2", "29": "VCC_1V2_PLL",
        "5": "VCCIO_3V3", "30": "VCCIO_3V3", "33": "VCCIO_3V3", "7": "VPP_2V5",
        "15": "CRESET_B", "16": "CDONE", "17": "SPI_SS", "14": "SPI_SCK", "13": "SPI_SI", "11": "SPI_SO",
        # user I/O (names are the signals this board puts on them; assignment TBD)
        "35": "IO_PCM_CLK_IN", "36": "IO_PCM_DATA_IN", "37": "IO_TX_CLK", "38": "IO_TX_DATA",
        "42": "IO_TTL_CLK_IN", "43": "IO_TTL_DATA_IN", "44": "IO_TTL_CLK_OUT", "45": "IO_TTL_DATA_OUT",
        "46": "IO_KEYFILL_RX", "47": "IO_KEYFILL_TX", "48": "IO_ZEROIZE_N", "2": "IO_LED_LOCK",
        "3": "IO_LED_STARTED", "4": "IO_LED_KEY", "6": "IO_CLK_48M", "10": "IO_MODE_RS422_N",
        "49": "EP_GND",
    }
    U1 = nl.add(Part("U1", "ICE40UP5K-SG48ITR", "Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm",
                     "FPGA, iCE40 UltraPlus 5280 LUT, industrial", "ICE40UP5K-SG48ITR", fpga_pins))
    # ---- RS-422 receiver and driver (TI AM26LV32E / AM26LV31E, SOIC-16; pinouts per TI) ----
    U2 = nl.add(Part("U2", "AM26LV32E", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
                     "Quad RS-422 receiver, 3.3 V, industrial", "AM26LV32EIDR",
                     {"1": "1B", "2": "1A", "3": "1Y", "4": "G", "5": "2Y", "6": "2A", "7": "2B", "8": "GND",
                      "9": "3B", "10": "3A", "11": "3Y", "12": "G_N", "13": "4Y", "14": "4A", "15": "4B", "16": "VCC"}))
    U3 = nl.add(Part("U3", "AM26LV31E", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
                     "Quad RS-422 driver, 3.3 V, 32 Mb/s, industrial", "AM26LV31EIDR",
                     {"1": "1A", "2": "1Y", "3": "1Z", "4": "G", "5": "2Z", "6": "2Y", "7": "2A", "8": "GND",
                      "9": "3A", "10": "3Y", "11": "3Z", "12": "G_N", "13": "4Z", "14": "4Y", "15": "4A", "16": "VCC"}))
    # ---- TTL path: 5 V tolerant buffer (74LVC2G34), optional population ----
    U4 = nl.add(Part("U4", "74LVC2G34", "Package_TO_SOT_SMD:SOT-363_SC-70-6",
                     "Dual buffer, 5 V tolerant inputs (TTL input option)", "SN74LVC2G34DBVR",
                     {"1": "1A", "2": "GND", "3": "2A", "4": "2Y", "5": "VCC", "6": "1Y"}))
    # ---- Power: 28 V bus -> 5 V buck module, then 3.3 V and 1.2 V LDOs ----
    U5 = nl.add(Part("U5", "TPSM365R6", "Package_LGA:TPSM365R6_B3QFN", "28 V in, 5 V/0.6 A buck module", "TPSM365R6V5RDNR",
                     {"1": "VIN", "2": "GND", "3": "VOUT", "4": "EN", "5": "NC_PG"}))
    U6 = nl.add(Part("U6", "TPS7A2033", "Package_TO_SOT_SMD:SOT-23-5", "3.3 V LDO 300 mA", "TPS7A2033PDBVR",
                     {"1": "IN", "2": "GND", "3": "EN", "4": "NC", "5": "OUT"}))
    U7 = nl.add(Part("U7", "TPS7A2012", "Package_TO_SOT_SMD:SOT-23-5", "1.2 V LDO 300 mA (FPGA core)", "TPS7A2012PDBVR",
                     {"1": "IN", "2": "GND", "3": "EN", "4": "NC", "5": "OUT"}))
    U8 = nl.add(Part("U8", "TPS7A2025", "Package_TO_SOT_SMD:SOT-23-5", "2.5 V LDO (iCE40 VPP)", "TPS7A2025PDBVR",
                     {"1": "IN", "2": "GND", "3": "EN", "4": "NC", "5": "OUT"}))
    # ---- Configuration flash, oscillator, key fill, zeroize ----
    U9 = nl.add(Part("U9", "W25Q32JV", "Package_SO:SOIC-8_5.23x5.23mm_P1.27mm", "32 Mbit SPI NOR flash (bitstream only, never keys)", "W25Q32JVSSIQ",
                     {"1": "CS_N", "2": "DO", "3": "WP_N", "4": "GND", "5": "DI", "6": "CLK", "7": "HOLD_N", "8": "VCC"}))
    Y1 = nl.add(Part("Y1", "48MHz", "Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm", "48 MHz 3.3 V oscillator, -40/+85 C", "ASE-48.000MHZ-LC-T",
                     {"1": "EN", "2": "GND", "3": "OUT", "4": "VDD"}))
    U10 = nl.add(Part("U10", "FT230XS", "Package_SO:SSOP-16_3.9x4.9mm_P0.635mm", "USB-UART for key fill", "FT230XS-R",
                      {"1": "TXD", "2": "RTS", "3": "VCCIO", "4": "RXD", "5": "3V3OUT", "6": "USBDM", "7": "USBDP", "8": "GND",
                       "9": "NC_CBUS3", "10": "CBUS2", "11": "CBUS1", "12": "CBUS0", "13": "GND2", "14": "CTS", "15": "VCC", "16": "RESET_N"}))
    SW1 = nl.add(Part("SW1", "ZEROIZE", "Button_Switch_SMD:SW_SPST_PTS645", "Zeroize pushbutton (volatile key clear)", "PTS645SM43SMTR92",
                      {"1": "A", "2": "B"}))
    # ---- Connectors ----
    J1 = nl.add(Part("J1", "PCM_IN", "Connector_Dsub:DSUB-9_Male_Horizontal_P2.77x2.84mm_EdgePinOffset4.94mm_Housed_MountingHolesOffset7.48mm",
                     "From BCU/101: RS-422 CLK/DATA pairs and TTL NRZ-L/clock (verify BCU/101 pinout)", "",
                     {"1": "CLK_P", "2": "CLK_N", "3": "DATA_P", "4": "DATA_N", "5": "GND", "6": "TTL_CLK", "7": "TTL_DATA", "8": "NC", "9": "NC2"}))
    J2 = nl.add(Part("J2", "PCM_OUT", "Connector_Dsub:DSUB-9_Female_Horizontal_P2.77x2.84mm_EdgePinOffset4.94mm_Housed_MountingHolesOffset7.48mm",
                     "To nanoTX baseband input: RS-422 or TTL per transmitter interface code (adapter to 16-pin Samtec nano)", "",
                     {"1": "CLK_P", "2": "CLK_N", "3": "DATA_P", "4": "DATA_N", "5": "GND", "6": "TTL_CLK", "7": "TTL_DATA", "8": "NC", "9": "NC2"}))
    J3 = nl.add(Part("J3", "PWR_28V", "Connector_Molex:Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal", "Vehicle bus 28 V", "43045-0200",
                     {"1": "VIN", "2": "GND"}))
    J4 = nl.add(Part("J4", "KEYFILL_USB", "Connector_USB:USB_Micro-B_Molex-105017-0001", "Key fill (USB-UART)", "105017-0001",
                     {"1": "VBUS", "2": "D-", "3": "D+", "4": "ID", "5": "GND", "6": "SHIELD"}))
    J5 = nl.add(Part("J5", "PROG_SPI", "Connector_PinHeader_1.27mm:PinHeader_2x03_P1.27mm_Vertical", "Bitstream programming header", "",
                     {"1": "VCC", "2": "SCK", "3": "SI", "4": "SO", "5": "SS", "6": "GND"}))
    # ---- Passives (representative; decoupling per the iCE40 and LDO datasheets) ----
    R1 = nl.add(Part("R1", "120R", "Resistor_SMD:R_0603_1608Metric", "RS-422 termination, clock pair", "", {"1": "1", "2": "2"}))
    R2 = nl.add(Part("R2", "120R", "Resistor_SMD:R_0603_1608Metric", "RS-422 termination, data pair", "", {"1": "1", "2": "2"}))
    R3 = nl.add(Part("R3", "10k", "Resistor_SMD:R_0603_1608Metric", "ZEROIZE pull-up", "", {"1": "1", "2": "2"}))
    R4 = nl.add(Part("R4", "10k", "Resistor_SMD:R_0603_1608Metric", "CRESET_B pull-up", "", {"1": "1", "2": "2"}))
    R5 = nl.add(Part("R5", "10k", "Resistor_SMD:R_0603_1608Metric", "MODE_RS422_N pull-up (open = RS-422 output)", "", {"1": "1", "2": "2"}))
    D1 = nl.add(Part("D1", "SMBJ33A", "Diode_SMD:D_SMB", "Bus transient suppressor", "SMBJ33A", {"1": "K", "2": "A"}))
    D2 = nl.add(Part("D2", "SS34", "Diode_SMD:D_SMA", "Reverse-polarity blocking", "SS34", {"1": "K", "2": "A"}))
    LED = [nl.add(Part(f"LED{i}", c, "LED_SMD:LED_0603_1608Metric", f"Status: {n}", "", {"1": "K", "2": "A"}))
           for i, (c, n) in enumerate([("GRN", "frame lock"), ("BLU", "stream started"), ("YEL", "key loaded")], start=1)]
    RL = [nl.add(Part(f"R{10 + i}", "1k", "Resistor_SMD:R_0603_1608Metric", "LED series", "", {"1": "1", "2": "2"})) for i in range(3)]
    caps = [nl.add(Part(f"C{i}", v, "Capacitor_SMD:C_0603_1608Metric", d, "", {"1": "1", "2": "2"}))
            for i, (v, d) in enumerate([("100n", "FPGA VCCIO decoupling"), ("100n", "FPGA VCC decoupling"), ("10u", "3V3 bulk"),
                                        ("10u", "1V2 bulk"), ("1u", "2V5 bulk"), ("100n", "U2 decoupling"), ("100n", "U3 decoupling"),
                                        ("100n", "U9 decoupling"), ("100n", "Y1 decoupling"), ("100n", "U10 decoupling"),
                                        ("4.7u", "U5 input"), ("22u", "U5 output")], start=1)]

    # ---- nets ----
    GND = [U1.pin("1"), U1.pin("49"), U2.pin("8"), U3.pin("8"), U4.pin("2"), U5.pin("2"), U6.pin("2"), U7.pin("2"), U8.pin("2"),
           U9.pin("4"), Y1.pin("2"), U10.pin("8"), U10.pin("13"), J1.pin("5"), J2.pin("5"), J3.pin("2"), J4.pin("5"), J4.pin("6"),
           J5.pin("6"), D1.pin("2"), SW1.pin("2")] + [c.pin("2") for c in caps] + [l.pin("1") for l in LED]
    nl.net("GND", *GND)
    nl.net("VIN_28V", J3.pin("1"), D2.pin("2"), D1.pin("1"))
    nl.net("VIN_PROT", D2.pin("1"), U5.pin("1"), U5.pin("4"), caps[10].pin("1"))
    nl.net("+5V", U5.pin("3"), U6.pin("1"), U7.pin("1"), U8.pin("1"), U6.pin("3"), U7.pin("3"), U8.pin("3"), caps[11].pin("1"))
    nl.net("+3V3", U6.pin("5"), U1.pin("5"), U1.pin("30"), U1.pin("33"), U2.pin("16"), U3.pin("16"), U4.pin("5"), U9.pin("8"),
           Y1.pin("4"), Y1.pin("1"), U10.pin("15"), U10.pin("3"), J5.pin("1"), R3.pin("1"), R4.pin("1"), R5.pin("1"),
           caps[0].pin("1"), caps[2].pin("1"), caps[5].pin("1"), caps[6].pin("1"), caps[7].pin("1"), caps[8].pin("1"), caps[9].pin("1"))
    nl.net("+1V2", U7.pin("5"), U1.pin("9"), U1.pin("22"), U1.pin("29"), caps[1].pin("1"), caps[3].pin("1"))
    nl.net("+2V5_VPP", U8.pin("5"), U1.pin("7"), caps[4].pin("1"))
    # RS-422 in: BCU/101 clock and data pairs -> receiver channels 1 and 2 -> FPGA
    nl.net("RX_CLK_P", J1.pin("1"), U2.pin("2"), R1.pin("1"))
    nl.net("RX_CLK_N", J1.pin("2"), U2.pin("1"), R1.pin("2"))
    nl.net("RX_DATA_P", J1.pin("3"), U2.pin("6"), R2.pin("1"))
    nl.net("RX_DATA_N", J1.pin("4"), U2.pin("7"), R2.pin("2"))
    nl.net("PCM_CLK_IN", U2.pin("3"), U1.pin("35"))
    nl.net("PCM_DATA_IN", U2.pin("5"), U1.pin("36"))
    nl.net("RX_EN", U2.pin("4"), U3.pin("4"), U2.pin("12"), U3.pin("12"))   # G tied high / G_N low via jumper: see note
    # TTL input alternative (BCU/101 buffered TTL outputs) through 5 V tolerant buffer
    nl.net("TTL_CLK_IN", J1.pin("6"), U4.pin("1"))
    nl.net("TTL_DATA_IN", J1.pin("7"), U4.pin("3"))
    nl.net("TTL_CLK_BUF", U4.pin("6"), U1.pin("42"))
    nl.net("TTL_DATA_BUF", U4.pin("4"), U1.pin("43"))
    # FPGA outputs -> RS-422 driver channels 1 and 2 -> J2; TTL copies on J2.6/7
    nl.net("TX_CLK", U1.pin("37"), U3.pin("1"), J2.pin("6"))
    nl.net("TX_DATA", U1.pin("38"), U3.pin("7"), J2.pin("7"))
    nl.net("TX_CLK_P", U3.pin("2"), J2.pin("1"))
    nl.net("TX_CLK_N", U3.pin("3"), J2.pin("2"))
    nl.net("TX_DATA_P", U3.pin("6"), J2.pin("3"))
    nl.net("TX_DATA_N", U3.pin("5"), J2.pin("4"))
    nl.net("MODE_RS422_N", U1.pin("10"), R5.pin("2"))
    # configuration flash + programming header
    nl.net("SPI_SS", U1.pin("17"), U9.pin("1"), J5.pin("5"))
    nl.net("SPI_SCK", U1.pin("14"), U9.pin("6"), J5.pin("2"))
    nl.net("SPI_SI", U1.pin("13"), U9.pin("2"), J5.pin("4"))
    nl.net("SPI_SO", U1.pin("11"), U9.pin("5"), J5.pin("3"))
    nl.net("FLASH_WP_N", U9.pin("3"), U9.pin("7"))     # tie to +3V3 in layout (pull-up)
    nl.net("CRESET_B", U1.pin("15"), R4.pin("2"))
    nl.net("CLK_48M", Y1.pin("3"), U1.pin("6"))
    # key fill UART and zeroize
    nl.net("KEYFILL_RX", U10.pin("1"), U1.pin("46"))
    nl.net("KEYFILL_TX", U10.pin("4"), U1.pin("47"))
    nl.net("USB_DM", J4.pin("2"), U10.pin("6"))
    nl.net("USB_DP", J4.pin("3"), U10.pin("7"))
    nl.net("USB_VBUS", J4.pin("1"), U10.pin("16"))     # VBUS sense via RESET_N pull-up network in layout
    nl.net("ZEROIZE_N", U1.pin("48"), R3.pin("2"), SW1.pin("1"))
    # LEDs
    for led, r, pin in zip(LED, RL, ("2", "3", "4")):
        nl.net(f"LED_{led.ref}", led.pin("2"), r.pin("1"))
        nl.net(f"IO_{led.ref}", r.pin("2"), U1.pin(pin))
    return nl


def main():
    nl = build()
    with open(os.path.join(HERE, "pcm_encryptor.net"), "w") as fh:
        fh.write(nl.kicad())
    with open(os.path.join(HERE, "connectivity.md"), "w") as fh:
        fh.write(nl.connectivity_md())
    with open(os.path.join(HERE, "bom.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Ref", "Value", "MPN", "Footprint", "Description"])
        w.writerows(nl.bom_rows())
    problems = nl.check()
    print(f"{len(nl.parts)} parts, {len(nl.nets)} nets")
    for p in problems:
        print("note:", p)


if __name__ == "__main__":
    main()
