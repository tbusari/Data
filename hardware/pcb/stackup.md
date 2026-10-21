# Stack-up and layout rules

Board: 80 x 50 mm, 1.6 mm, 4 layers, ENIG, four M3 holes at 4 mm from the corners.

| Layer | Role | Cu (mm) | Notes |
|---|---|---|---|
| F.Cu | signal | 0.035 | Top: components, RS-422 pairs routed as 100 ohm differential |
| In1.Cu | ground | 0.035 | Solid GND reference under every signal layer |
| In2.Cu | power | 0.035 | Power: +3V3 pour, +1V2 and +5V islands; keep a GND return under J1/J2 |
| B.Cu | signal | 0.035 | Bottom: decoupling, slow signals (LEDs, SPI, UART) |

Dielectrics: prepreg 0.2104 mm (F.Cu-In1, In2-B.Cu), core 1.0 mm (In1-In2), FR4 Er 4.5.

## Net classes

| Class | Nets | Trace (mm) | Clearance (mm) | Diff pair (w/gap, mm) | Via (dia/drill) |
|---|---|---|---|---|---|
| Default | (all others) | 0.25 | 0.2 | 0.25/0.2 | 0.6/0.3 |
| RS422 | RX_CLK_P, RX_CLK_N, RX_DATA_P, RX_DATA_N, TX_CLK_P, TX_CLK_N, TX_DATA_P, TX_DATA_N | 0.25 | 0.25 | 0.25/0.2 | 0.6/0.3 |
| Power | GND, VIN_28V, VIN_PROT, +5V, +3V3, +1V2, +2V5_VPP | 0.8 | 0.25 | 0.25/0.2 | 0.8/0.4 |

## Layout rules

- RS-422 pairs (`RX_*`, `TX_*`) are routed as 100 ohm differential pairs on F.Cu over the In1 ground plane,
  length-matched within 5 mm, terminated with 120 ohm at the receiver (R1, R2) only; the driver end is
  terminated at the nanoTX.
- Keep the input side (J1, U2) and the output side (J2, U3) at opposite board edges; the FPGA sits between.
  No plaintext signal (PCM_CLK_IN/PCM_DATA_IN, TTL_*_BUF) is routed near the output connector.
- The 48 MHz oscillator is next to the FPGA with its own decoupling; its output trace does not cross a plane split.
- The 28 V input (J3, D1, D2, U5) is an island in one corner with a local ground return; the buck module's
  switching loop is kept inside that island.
- Key-fill UART (U10, J4) and ZEROIZE (SW1) are on the B.Cu side away from the signal path; the USB connector
  is accessible with the enclosure closed.
- iCE40UP5K decoupling: 100 nF at every VCC/VCCIO pin, 10 uF bulk on 1V2 and 3V3, 1 uF on 2V5 VPP, per the
  iCE40 UltraPlus family datasheet; the exposed pad is the core ground.
- Unused RS-422 receiver inputs (U2 channels 3, 4) are biased to a defined state (A high, B low) through
  10 k resistors so they do not oscillate; unused driver inputs are tied low.
- Conformal coat after test; the board is mounted on four standoffs inside the avionics bay, connectors
  facing the BCU/101 and the transmitter respectively.
