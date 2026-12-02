"""Design-space table across platforms and molecules.

For each operating point the sheet is designed for n_eff = n* and the power is
chosen so that the trap depth (wall barrier) is `target_depth` or the sheet
current hits the platform's ceiling, whichever comes first.
Run: python -m metatrap.design_space
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass

from .constants import mu0
from .feasibility import KineticInductorLimits, bulk_niobium_sheet_current_limit, sheet_current_peak
from .molecules import MOLECULES
from .trap import TrapDesign

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


@dataclass
class Platform:
    name: str
    L_cell: float
    Q_cell: float
    Js_limit: float          # A/m, ceiling on peak sheet current per sheet
    note: str


def kinetic_film_platform(pitch, X_s, f_op, L_cell=5e-9, L_sq=100e-12, thickness=10e-9, Q=1e5):
    k = KineticInductorLimits(pitch, L_cell, L_sq, thickness)
    Jdep, Jnl = k.sheet_current_limits(X_s, 2 * math.pi * f_op * L_cell)
    return Platform("thin-film NbTiN kinetic-inductance cells", L_cell, Q, Jnl,
                    f"depairing {Jdep:.0f} A/m, 10 % reactance nonlinearity {Jnl:.1f} A/m")


def bulk_nb_platform(f_op, Q=1e6, B_surf=0.10):
    # geometric resonator with characteristic impedance ~300 ohm
    L = 300.0 / (2 * math.pi * f_op)
    return Platform("bulk Nb micromachined slow-wave (SRF-class surfaces)", L, Q,
                    bulk_niobium_sheet_current_limit(B_surf), f"peak surface field {B_surf*1e3:.0f} mT")


def power_for_depth(kw, target_depth_K, Js_limit, standing=True):
    """Largest power/width (W/m) with depth <= target and J_s <= limit."""
    lo, hi = 1e-6, 1e6
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        d = TrapDesign(**kw, power_per_width=mid, standing=standing, nz=121, nx=61)
        Js = sheet_current_peak(d.mode, d.amplitude, standing)
        depth = d.metrics().depth_z_mK * 1e-3
        if depth > target_depth_K or Js > Js_limit:
            hi = mid
        else:
            lo = mid
    return lo


def evaluate(mol_name, delta_E_2pi, slot_t, pitch_over_lambda=0.2, target_depth_K=100e-6,
             guide_width=1e-3, guide_length=1e-3, platforms=("film", "bulk")):
    mol = MOLECULES[mol_name]
    rows = []
    base = TrapDesign(molecule=mol, delta_E_2pi=delta_E_2pi, slot_width=slot_t, nz=61, nx=31)
    pitch = base.mode.wavelength * pitch_over_lambda
    X_s = float(base.sheet.X(base.f_op))
    for p in platforms:
        plat = kinetic_film_platform(pitch, X_s, base.f_op) if p == "film" else bulk_nb_platform(base.f_op)
        kw = dict(molecule=mol, delta_E_2pi=delta_E_2pi, slot_width=slot_t, L_cell=plat.L_cell,
                  Q_cell=plat.Q_cell, pitch=pitch, guide_width=guide_width, guide_length=guide_length)
        P = power_for_depth(kw, target_depth_K, plat.Js_limit)
        d = TrapDesign(**kw, power_per_width=P, standing=True)
        m = d.metrics()
        rows.append({
            "molecule": mol_name, "platform": plat.name, "platform_note": plat.note,
            "f_op_GHz": d.f_op / 1e9, "n_star": mol.critical_index, "n_eff": m.n_eff,
            "X_s_ohm": X_s, "slot_um": slot_t * 1e6, "decay_length_um": d.mode.decay_length * 1e6,
            "guided_wavelength_um": m.guided_wavelength_um, "cell_pitch_um": pitch * 1e6,
            "B0_T": m.B0_T, "delta_E_MHz": delta_E_2pi / 1e6, "delta_B_MHz": d.delta_B_2pi / 1e6,
            "P_circ_W_per_mm": P * 1e-3, "P_diss_W": m.P_diss_W, "L_att_mm": m.L_att_mm,
            "E_centre_V_per_cm": m.E_centre / 100, "B_centre_mT": m.B_centre * 1e3,
            "J_s_A_per_m": sheet_current_peak(d.mode, d.amplitude, True), "J_s_limit_A_per_m": plat.Js_limit,
            "depth_uK": m.depth_z_mK * 1e3, "f_z_kHz": m.omega_z_2pi_Hz / 1e3,
            "limited_by": "sheet current" if sheet_current_peak(d.mode, d.amplitude, True) > 0.99 * plat.Js_limit else "target depth",
        })
    return rows


def main():
    cases = [
        ("CaF", 200e6, 25e-6),
        ("BaF", 150e6, 40e-6),
        ("OH", 30e6, 450e-6),
    ]
    rows = []
    for mol, dE, t in cases:
        rows += evaluate(mol, dE, t)
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "design_space.json"), "w") as fh:
        json.dump(rows, fh, indent=2)
    hdr = f"{'molecule':8s} {'platform':48s} {'f(GHz)':>7s} {'n*':>5s} {'Xs(ohm)':>8s} {'slot':>6s} {'pitch':>6s} {'B0(T)':>6s} {'P(W/mm)':>9s} {'E(V/cm)':>8s} {'Js(A/m)':>8s} {'limit':>8s} {'depth(uK)':>9s} {'Latt(mm)':>8s} limited by"
    print(hdr)
    for r in rows:
        print(f"{r['molecule']:8s} {r['platform'][:48]:48s} {r['f_op_GHz']:7.3f} {r['n_star']:5.0f} {r['X_s_ohm']:8.2f} {r['slot_um']:6.0f} {r['cell_pitch_um']:6.0f} {r['B0_T']:6.3f} {r['P_circ_W_per_mm']:9.3g} {r['E_centre_V_per_cm']:8.1f} {r['J_s_A_per_m']:8.0f} {r['J_s_limit_A_per_m']:8.0f} {r['depth_uK']:9.1f} {r['L_att_mm']:8.1f} {r['limited_by']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
