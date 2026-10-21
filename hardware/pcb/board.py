#!/usr/bin/env python3
"""Board-as-code: stack-up, outline, mounting holes, net classes and plane zones for the
PCM encryptor carrier, written as a KiCad 8 board file (`pcm_encryptor.kicad_pcb`).

The file opens in pcbnew with the layers, outline, holes and design rules in place and
the nets from `netlist.py` declared; footprints are then placed from the imported
netlist.  Nothing here depends on KiCad being installed.

    python3 board.py          # writes pcm_encryptor.kicad_pcb and stackup.md
"""
import os, uuid
from netlist import build

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- board geometry (mm) ----
W, H = 80.0, 50.0            # fits beside the KAM-500 chassis; two DSUB-9 on one edge
CORNER_R = 2.0
HOLES = [(4.0, 4.0), (W - 4.0, 4.0), (4.0, H - 4.0), (W - 4.0, H - 4.0)]   # M3
HOLE_D = 3.2

# ---- stack-up: 4 layers, 1.6 mm, controlled impedance for the RS-422 pairs ----
STACKUP = [
    ("F.Cu",     "signal",     0.035, "Top: components, RS-422 pairs routed as 100 ohm differential"),
    ("In1.Cu",   "ground",     0.035, "Solid GND reference under every signal layer"),
    ("In2.Cu",   "power",      0.035, "Power: +3V3 pour, +1V2 and +5V islands; keep a GND return under J1/J2"),
    ("B.Cu",     "signal",     0.035, "Bottom: decoupling, slow signals (LEDs, SPI, UART)"),
]
PREPREG = 0.2104   # mm, F.Cu-In1 and In2-B.Cu (7628 x1 class); gives ~100 ohm diff at 0.25/0.2 mm
CORE = 1.0         # mm, In1-In2

NETCLASSES = {
    "Default": dict(clearance=0.2, trace=0.25, via_dia=0.6, via_drill=0.3, diff_width=0.25, diff_gap=0.2),
    "RS422":   dict(clearance=0.25, trace=0.25, via_dia=0.6, via_drill=0.3, diff_width=0.25, diff_gap=0.2),
    "Power":   dict(clearance=0.25, trace=0.8, via_dia=0.8, via_drill=0.4, diff_width=0.25, diff_gap=0.2),
}
CLASS_OF = {
    "RS422": ["RX_CLK_P", "RX_CLK_N", "RX_DATA_P", "RX_DATA_N", "TX_CLK_P", "TX_CLK_N", "TX_DATA_P", "TX_DATA_N"],
    "Power": ["GND", "VIN_28V", "VIN_PROT", "+5V", "+3V3", "+1V2", "+2V5_VPP"],
}


def u():
    return str(uuid.uuid4())


def outline_sexp():
    # rounded-rectangle outline on Edge.Cuts as four lines and four arcs
    r = CORNER_R
    s = []
    def line(x1, y1, x2, y2):
        s.append(f'  (gr_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{u()}"))')
    def arc(sx, sy, mx, my, ex, ey):
        s.append(f'  (gr_arc (start {sx:.3f} {sy:.3f}) (mid {mx:.3f} {my:.3f}) (end {ex:.3f} {ey:.3f}) (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{u()}"))')
    k = r * (1 - 0.70710678)
    line(r, 0, W - r, 0); line(W, r, W, H - r); line(W - r, H, r, H); line(0, H - r, 0, r)
    arc(W - r, 0, W - k, k, W, r)
    arc(W, H - r, W - k, H - k, W - r, H)
    arc(r, H, k, H - k, 0, H - r)
    arc(0, r, k, k, r, 0)
    return "\n".join(s)


def hole_sexp(x, y):
    return (f'  (footprint "MountingHole:MountingHole_3.2mm_M3" (layer "F.Cu") (uuid "{u()}") (at {x:.3f} {y:.3f})\n'
            f'    (attr exclude_from_pos_files exclude_from_bom)\n'
            f'    (fp_circle (center 0 0) (end 3.2 0) (stroke (width 0.15) (type default)) (fill none) (layer "F.CrtYd"))\n'
            f'    (pad "" np_thru_hole circle (at 0 0) (size {HOLE_D:.2f} {HOLE_D:.2f}) (drill {HOLE_D:.2f}) (layers "*.Cu" "*.Mask") (uuid "{u()}"))\n'
            f'  )')


def zone_sexp(net_code, net_name, layer, inset=1.0):
    pts = " ".join(f"(xy {x:.3f} {y:.3f})" for x, y in [(inset, inset), (W - inset, inset), (W - inset, H - inset), (inset, H - inset)])
    return (f'  (zone (net {net_code}) (net_name "{net_name}") (layer "{layer}") (uuid "{u()}") (hatch edge 0.5)\n'
            f'    (connect_pads (clearance 0.3)) (min_thickness 0.25) (filled_areas_thickness no)\n'
            f'    (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.4))\n'
            f'    (polygon (pts {pts}))\n  )')


def board_sexp(nets):
    layers = []
    for i, (name, kind, _, _) in enumerate(STACKUP):
        idx = {"F.Cu": 0, "In1.Cu": 1, "In2.Cu": 2, "B.Cu": 31}[name]
        layers.append(f'    ({idx} "{name}" {kind})')
    aux = ['    (32 "B.Adhes" user "B.Adhesive")', '    (33 "F.Adhes" user "F.Adhesive")', '    (34 "B.Paste" user)',
           '    (35 "F.Paste" user)', '    (36 "B.SilkS" user "B.Silkscreen")', '    (37 "F.SilkS" user "F.Silkscreen")',
           '    (38 "B.Mask" user)', '    (39 "F.Mask" user)', '    (40 "Dwgs.User" user "User.Drawings")',
           '    (41 "Cmts.User" user "User.Comments")', '    (44 "Edge.Cuts" user)', '    (45 "Margin" user)',
           '    (46 "B.CrtYd" user "B.Courtyard")', '    (47 "F.CrtYd" user "F.Courtyard")', '    (48 "B.Fab" user)', '    (49 "F.Fab" user)']
    stack = ['      (layer "F.SilkS" (type "Top Silk Screen"))', '      (layer "F.Paste" (type "Top Solder Paste"))',
             '      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))',
             f'      (layer "F.Cu" (type "copper") (thickness {STACKUP[0][2]}))',
             f'      (layer "dielectric 1" (type "prepreg") (thickness {PREPREG}) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))',
             f'      (layer "In1.Cu" (type "copper") (thickness {STACKUP[1][2]}))',
             f'      (layer "dielectric 2" (type "core") (thickness {CORE}) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))',
             f'      (layer "In2.Cu" (type "copper") (thickness {STACKUP[2][2]}))',
             f'      (layer "dielectric 3" (type "prepreg") (thickness {PREPREG}) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))',
             f'      (layer "B.Cu" (type "copper") (thickness {STACKUP[3][2]}))',
             '      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))', '      (layer "B.Paste" (type "Bottom Solder Paste"))',
             '      (layer "B.SilkS" (type "Bottom Silk Screen"))', '      (copper_finish "ENIG") (dielectric_constraints no)']
    net_lines = ['  (net 0 "")'] + [f'  (net {i} "{n}")' for i, n in enumerate(nets, start=1)]
    net_code = {n: i for i, n in enumerate(nets, start=1)}
    d = NETCLASSES["Default"]
    out = ['(kicad_pcb (version 20240108) (generator "pcmsec_board_py") (generator_version "8.0")',
           '  (general (thickness 1.6) (legacy_teardrops no))', '  (paper "A4")',
           '  (layers', *layers, *aux, '  )',
           '  (setup', '    (stackup', *stack, '    )', '    (pad_to_mask_clearance 0)',
           '    (pcbplotparams (layerselection 0x00010fc_ffffffff) (plot_on_all_layers_selection 0x0000000_00000000) (disableapertmacros no) (usegerberextensions no) (usegerberattributes yes) (usegerberadvancedattributes yes) (creategerberjobfile yes) (dashed_line_dash_ratio 12.000000) (dashed_line_gap_ratio 3.000000) (svgprecision 4) (plotframeref no) (viasonmask no) (mode 1) (useauxorigin no) (hpglpennumber 1) (hpglpenspeed 20) (hpglpendiameter 15.000000) (pdf_front_fp_property_popups yes) (pdf_back_fp_property_popups yes) (dxfpolygonmode no) (dxfimperialunits yes) (dxfusepcbnewfont yes) (psnegative no) (psa4output no) (plotreference yes) (plotvalue yes) (plotfptext yes) (plotinvisibletext no) (sketchpadsonfab no) (subtractmaskfromsilk no) (outputformat 1) (mirror no) (drillshape 1) (scaleselection 1) (outputdirectory ""))',
           '  )', *net_lines, outline_sexp()]
    out += [hole_sexp(x, y) for x, y in HOLES]
    out.append(zone_sexp(net_code["GND"], "GND", "In1.Cu"))
    out.append(zone_sexp(net_code["+3V3"], "+3V3", "In2.Cu"))
    out.append(f'  (gr_text "PCM ENCRYPTOR  rev A  {W:.0f}x{H:.0f} mm  4-layer" (at {W/2:.3f} {H-1.5:.3f}) (layer "F.SilkS") (uuid "{u()}") (effects (font (size 1 1) (thickness 0.15))))')
    out.append(')')
    return "\n".join(out) + "\n"


def stackup_md():
    lines = ["# Stack-up and layout rules", "",
             f"Board: {W:.0f} x {H:.0f} mm, 1.6 mm, 4 layers, ENIG, four M3 holes at 4 mm from the corners.", "",
             "| Layer | Role | Cu (mm) | Notes |", "|---|---|---|---|"]
    for name, kind, t, note in STACKUP:
        lines.append(f"| {name} | {kind} | {t} | {note} |")
    lines += ["", f"Dielectrics: prepreg {PREPREG} mm (F.Cu-In1, In2-B.Cu), core {CORE} mm (In1-In2), FR4 Er 4.5.", "",
              "## Net classes", "", "| Class | Nets | Trace (mm) | Clearance (mm) | Diff pair (w/gap, mm) | Via (dia/drill) |", "|---|---|---|---|---|---|"]
    for cls, d in NETCLASSES.items():
        nets = ", ".join(CLASS_OF.get(cls, ["(all others)"]))
        lines.append(f"| {cls} | {nets} | {d['trace']} | {d['clearance']} | {d['diff_width']}/{d['diff_gap']} | {d['via_dia']}/{d['via_drill']} |")
    lines += ["", "## Layout rules", "",
              "- RS-422 pairs (`RX_*`, `TX_*`) are routed as 100 ohm differential pairs on F.Cu over the In1 ground plane,",
              "  length-matched within 5 mm, terminated with 120 ohm at the receiver (R1, R2) only; the driver end is",
              "  terminated at the nanoTX.",
              "- Keep the input side (J1, U2) and the output side (J2, U3) at opposite board edges; the FPGA sits between.",
              "  No plaintext signal (PCM_CLK_IN/PCM_DATA_IN, TTL_*_BUF) is routed near the output connector.",
              "- The 48 MHz oscillator is next to the FPGA with its own decoupling; its output trace does not cross a plane split.",
              "- The 28 V input (J3, D1, D2, U5) is an island in one corner with a local ground return; the buck module's",
              "  switching loop is kept inside that island.",
              "- Key-fill UART (U10, J4) and ZEROIZE (SW1) are on the B.Cu side away from the signal path; the USB connector",
              "  is accessible with the enclosure closed.",
              "- iCE40UP5K decoupling: 100 nF at every VCC/VCCIO pin, 10 uF bulk on 1V2 and 3V3, 1 uF on 2V5 VPP, per the",
              "  iCE40 UltraPlus family datasheet; the exposed pad is the core ground.",
              "- Unused RS-422 receiver inputs (U2 channels 3, 4) are biased to a defined state (A high, B low) through",
              "  10 k resistors so they do not oscillate; unused driver inputs are tied low.",
              "- Conformal coat after test; the board is mounted on four standoffs inside the avionics bay, connectors",
              "  facing the BCU/101 and the transmitter respectively."]
    return "\n".join(lines) + "\n"


def main():
    nl = build()
    nets = sorted(nl.nets)
    with open(os.path.join(HERE, "pcm_encryptor.kicad_pcb"), "w") as fh:
        fh.write(board_sexp(nets))
    with open(os.path.join(HERE, "stackup.md"), "w") as fh:
        fh.write(stackup_md())
    print(f"wrote pcm_encryptor.kicad_pcb ({len(nets)} nets) and stackup.md")


if __name__ == "__main__":
    main()
