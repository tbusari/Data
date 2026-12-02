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

from .constants import c, eps0, mu0
from .feasibility import KineticInductorLimits, bulk_niobium_sheet_current_limit, sheet_current_peak
from .metasurface import CapacitiveSheet, SlotGuide, sheet_reactance_for_index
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
    sheet: object = None     # prebuilt sheet (non-resonant platforms)
    target_index: float | None = None


J_C_NB_4K = 3e10            # A/m^2, conservative critical current density of Nb film at 4 K


def max_index_capacitive(f, t, eps_r, d_min, cells_per_wavelength=5.0, n0=50.0):
    """Largest n_eff a non-resonant patch sheet reaches with dielectric >= d_min."""
    w = 2 * math.pi * f
    n = n0
    for _ in range(200):
        a = c / f / n / cells_per_wavelength
        C = eps0 * eps_r * a**2 / (4 * d_min)
        X = 1.0 / (w * C)
        kappa = w * mu0 / (2 * X)
        for _ in range(100):
            kappa = (w * mu0 / (2 * X)) * (1 + math.exp(-kappa * t))
        n_new = math.sqrt(1 + (kappa * c / w) ** 2)
        if abs(n_new - n) < 1e-9 * n:
            break
        n = 0.5 * (n + n_new)
    return n


def mim_platform(label, f_op, t, n_star, eps_r, tan_delta, d_min, metal_thickness=500e-9,
                 cells_per_wavelength=5.0):
    n_max = max_index_capacitive(f_op, t, eps_r, d_min, cells_per_wavelength)
    n_target = min(n_star, n_max)
    pitch = c / f_op / n_target / cells_per_wavelength
    X = sheet_reactance_for_index(n_target, t, f_op)
    sheet = CapacitiveSheet.design(f_op, X, pitch, eps_r, tan_delta, metal_thickness=metal_thickness)
    return Platform(label, 0.0, 1 / tan_delta, J_C_NB_4K * metal_thickness,
                    f"dielectric {sheet.dielectric_thickness*1e9:.0f} nm, n_max {n_max:.0f}", sheet, n_target)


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
             guide_width=1e-3, guide_length=1e-3, platforms=("film", "asi", "sto", "bulk"),
             slot_t_lowindex=None):
    mol = MOLECULES[mol_name]
    rows = []
    base = TrapDesign(molecule=mol, delta_E_2pi=delta_E_2pi, slot_width=slot_t, nz=61, nx=31)
    pitch = base.mode.wavelength * pitch_over_lambda
    X_s = float(base.sheet.X(base.f_op))
    for p in platforms:
        t = slot_t
        if p == "film":
            plat = kinetic_film_platform(pitch, X_s, base.f_op)
        elif p == "bulk":
            plat = bulk_nb_platform(base.f_op)
        elif p == "asi":
            t = slot_t_lowindex or slot_t
            plat = mim_platform("Nb / a-Si:H / Nb patch sheet (non-resonant)", base.f_op, t,
                                mol.critical_index, eps_r=11.7, tan_delta=1e-5, d_min=50e-9)
        elif p == "sto":
            plat = mim_platform("Nb / SrTiO3 / Nb patch sheet (non-resonant)", base.f_op, t,
                                mol.critical_index, eps_r=1000.0, tan_delta=3e-3, d_min=20e-9)
        kw = dict(molecule=mol, delta_E_2pi=delta_E_2pi, slot_width=t, L_cell=plat.L_cell or 5e-9,
                  Q_cell=plat.Q_cell, pitch=plat.sheet.pitch if plat.sheet else pitch,
                  guide_width=guide_width, guide_length=guide_length, sheet=plat.sheet)
        P = power_for_depth(kw, target_depth_K, plat.Js_limit)
        d = TrapDesign(**kw, power_per_width=P, standing=True)
        m = d.metrics()
        rows.append({
            "molecule": mol_name, "platform": plat.name, "platform_note": plat.note,
            "f_op_GHz": d.f_op / 1e9, "n_star": mol.critical_index, "n_eff": m.n_eff,
            "X_s_ohm": float(d.sheet.X(d.f_op)), "slot_um": t * 1e6, "decay_length_um": d.mode.decay_length * 1e6,
            "guided_wavelength_um": m.guided_wavelength_um, "cell_pitch_um": d.pitch * 1e6,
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
        ("CaF", 200e6, 25e-6, 150e-6),
        ("BaF", 150e6, 40e-6, 200e-6),
        ("OH", 30e6, 450e-6, 450e-6),
    ]
    rows = []
    for mol, dE, t, t_low in cases:
        rows += evaluate(mol, dE, t, slot_t_lowindex=t_low)
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "design_space.json"), "w") as fh:
        json.dump(rows, fh, indent=2)
    hdr = f"{'mol':4s} {'platform':44s} {'f(GHz)':>7s} {'n*':>4s} {'n_eff':>5s} {'Xs':>6s} {'slot':>5s} {'pitch':>5s} {'B0':>6s} {'dB(MHz)':>7s} {'P(W/mm)':>8s} {'E(V/cm)':>7s} {'Js':>6s} {'Jslim':>6s} {'uK':>6s} {'Latt(mm)':>8s} {'Pdiss(mW)':>9s} note"
    print(hdr)
    for r in rows:
        print(f"{r['molecule']:4s} {r['platform'][:44]:44s} {r['f_op_GHz']:7.3f} {r['n_star']:4.0f} {r['n_eff']:5.1f} {r['X_s_ohm']:6.2f} {r['slot_um']:5.0f} {r['cell_pitch_um']:5.0f} {r['B0_T']:6.3f} {r['delta_B_MHz']:7.1f} {r['P_circ_W_per_mm']:8.3g} {r['E_centre_V_per_cm']:7.1f} {r['J_s_A_per_m']:6.0f} {r['J_s_limit_A_per_m']:6.0f} {r['depth_uK']:6.1f} {r['L_att_mm']:8.1f} {r['P_diss_W']*1e3:9.3g} {r['platform_note']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
