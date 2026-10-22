"""Worked design: CaF in a NbTiN slot-metasurface slow-wave trap.

Run  python -m metatrap.design  to regenerate metatrap/results/*.png and
metatrap/results/design.json.
"""

from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

from .constants import c, kB
from .fields import slot_mode_fields
from .molecules import MOLECULES
from .potentials import stark_potential, zeeman_potential
from .trap import TrapDesign, vacuum_comparison

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3,
                         "figure.dpi": 130, "savefig.bbox": "tight"})
    return plt


def fig_dispersion(d: TrapDesign, plt):
    f0 = d.f_op
    freqs = f0 + np.linspace(-20e6, 20e6, 801)
    n, latt = d.guide.sweep(freqs)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    ax[0].plot((freqs - f0) / 1e6, n, color="C0")
    ax[0].axhline(d.molecule.critical_index, color="C3", ls="--", lw=1,
                  label=f"n* = {d.molecule.critical_index:.0f} ({d.molecule.name})")
    ax[0].axvline(0, color="k", lw=0.6)
    ax[0].set_xlabel("f - f_op  (MHz)")
    ax[0].set_ylabel("effective index n_eff = c / v_phase")
    ax[0].set_yscale("log")
    ax[0].set_title("TE slot-mode dispersion near the cell resonance")
    ax[0].legend(loc="upper left")
    ax2 = ax[0].twinx()
    ax2.plot((freqs - f0) / 1e6, latt * 1e3, color="C2", lw=1)
    ax2.set_ylabel("power attenuation length (mm)", color="C2", labelpad=10)
    ax2.set_yscale("log")
    ax2.grid(False)
    # n_eff versus sheet reactance (lossless, exact inverse relation)
    X = np.logspace(-0.5, 2.3, 400)
    k0 = 2 * math.pi * f0 / c
    kap = np.array([_kappa_from_X(x, d.slot_width, f0) for x in X])
    neff = np.sqrt(kap**2 + k0**2) / k0
    ax[1].loglog(X, neff, color="C0")
    ax[1].axhline(d.molecule.critical_index, color="C3", ls="--", lw=1)
    ax[1].axvline(float(d.sheet.X(f0)), color="k", lw=0.6)
    ax[1].set_xlabel("sheet reactance |X_s|  (ohm per square)")
    ax[1].set_ylabel("n_eff")
    ax[1].set_title(f"n_eff vs sheet reactance, slot t = {d.slot_width*1e6:.0f} um")
    fig.subplots_adjust(wspace=0.55)
    fig.savefig(os.path.join(RESULTS, "fig_dispersion.png"))
    plt.close(fig)


def _kappa_from_X(X: float, t: float, f: float) -> float:
    from .constants import mu0
    w = 2 * math.pi * f
    k = w * mu0 / (2 * X)
    for _ in range(200):
        k_new = (w * mu0 / (2 * X)) * (1 + math.exp(-k * t))
        if abs(k_new - k) < 1e-12 * k:
            break
        k = k_new
    return k


def fig_fields(d: TrapDesign, plt):
    z = np.linspace(-d.slot_width / 2 - 2 * d.mode.decay_length, d.slot_width / 2 + 2 * d.mode.decay_length, 801)
    F = slot_mode_fields(d.mode, d.amplitude, z)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    ax[0].plot(z * 1e6, F.Ey[:, 0] / 100, label="|E_y|  (V/cm)")
    ax[0].plot(z * 1e6, c * F.Bz[:, 0] / 100, label="c|B_z|  (V/cm)")
    ax[0].plot(z * 1e6, c * F.Bx[:, 0] / 100, label="c|B_x|  (V/cm)", ls=":")
    for s in (-1, 1):
        ax[0].axvline(s * d.slot_width / 2 * 1e6, color="k", lw=1)
    ax[0].set_xlabel("z  (um)")
    ax[0].set_ylabel("peak field, electric units")
    ax[0].set_title(f"Mode fields, {d.power_per_width/1e3:.1f} W/mm travelling")
    ax[0].legend()
    ax[0].set_yscale("log")
    ratio = c * F.B[:, 0] / F.Ey[:, 0]
    ax[1].plot(z * 1e6, ratio, color="C1")
    ax[1].axhline(d.mode.n_eff, color="C0", ls="--", lw=1, label=f"n_eff = {d.mode.n_eff:.0f}")
    ax[1].axhline(1, color="gray", ls=":", lw=1, label="vacuum plane wave")
    for s in (-1, 1):
        ax[1].axvline(s * d.slot_width / 2 * 1e6, color="k", lw=1)
    ax[1].set_xlabel("z  (um)")
    ax[1].set_ylabel("c |B| / |E|")
    ax[1].set_yscale("log")
    ax[1].set_title("Field ratio: the slowed wave makes cB ~ n_eff E")
    ax[1].legend()
    fig.savefig(os.path.join(RESULTS, "fig_fields.png"))
    plt.close(fig)


def fig_potentials(d: TrapDesign, plt):
    dt = TrapDesign(**{**_kwargs(d), "standing": False})
    x, z = dt.grid()
    F = dt.fields()
    UE, UB, U = dt.potentials(F)
    UEv, UBv = vacuum_comparison(dt.molecule, F.Ey[len(z) // 2, 0], dt.delta_E_2pi, dt.delta_B_2pi)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    ax[0].plot(z * 1e6, UE[:, 0] / kB * 1e3, label="U_E (AC Stark, N=0->1)")
    ax[0].plot(z * 1e6, UB[:, 0] / kB * 1e3, label="U_B (AC Zeeman, spin flip)", ls="--")
    ax[0].plot(z * 1e6, U[:, 0] / kB * 1e3, label="U_E + U_B", color="k")
    ax[0].set_title(f"Metamaterial slot, n_eff = {dt.mode.n_eff:.0f} = n*")
    ax[0].set_xlabel("z  (um)")
    ax[0].set_ylabel("potential  (mK)")
    ax[0].legend(fontsize=8)
    # vacuum: same E profile but B = E/c
    UBvac = zeeman_potential(dt.molecule, F.Ey[:, 0] / c, 2 * math.pi * dt.delta_B_2pi)
    ax[1].plot(z * 1e6, UE[:, 0] / kB * 1e3, label="U_E")
    ax[1].plot(z * 1e6, UBvac / kB * 1e3, label=f"U_B  (x{UE[len(z)//2,0]/UBvac[len(z)//2]:.0f} smaller)", ls="--")
    ax[1].set_title("Same E field, vacuum wave (cB = E)")
    ax[1].set_xlabel("z  (um)")
    ax[1].legend(fontsize=8)
    fig.savefig(os.path.join(RESULTS, "fig_potentials.png"))
    plt.close(fig)


def fig_lattice(d: TrapDesign, plt):
    cases = [("balanced: delta_B = delta_E (n_eff/n*)^2", None),
             ("imbalanced: delta_B = 3 delta_E", 3 * d.delta_E_2pi),
             ("imbalanced: delta_B = delta_E / 3", d.delta_E_2pi / 3)]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.4), sharey=True)
    for a, (title, dB) in zip(ax, cases):
        ds = TrapDesign(**{**_kwargs(d), "standing": True, "delta_B_2pi": dB})
        x, z = ds.grid()
        _, _, U = ds.potentials()
        im = a.pcolormesh(x * 1e6, z * 1e6, U / kB * 1e3, shading="auto", cmap="viridis")
        a.set_title(title, fontsize=8)
        a.set_xlabel("x  (um)")
        m = ds.metrics()
        a.text(0.02, 0.95, f"lattice {m.lattice_depth_mK:.2f} mK, wall barrier {m.depth_z_mK:.2f} mK",
               transform=a.transAxes, color="w", fontsize=7, va="top")
        fig.colorbar(im, ax=a, label="U (mK)")
    ax[0].set_ylabel("z  (um)")
    fig.suptitle("Standing wave: E and B antinodes alternate along x; the E-B balance sets the lattice contrast", fontsize=9)
    fig.savefig(os.path.join(RESULTS, "fig_lattice.png"))
    plt.close(fig)


def fig_power(d: TrapDesign, plt):
    powers = np.logspace(-1, 1, 25) * 1e3     # W/m  (0.1 .. 10 W/mm)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    for dE in (100e6, 200e6, 400e6):
        depth = []
        for P in powers:
            ds = TrapDesign(**{**_kwargs(d), "standing": False, "delta_E_2pi": dE, "power_per_width": P})
            depth.append(ds.metrics().depth_z_mK)
        ax[0].loglog(powers / 1e3, depth, label=f"delta_E/2pi = {dE/1e6:.0f} MHz")
    ax[0].set_xlabel("circulating power per guide width  (W/mm)")
    ax[0].set_ylabel("trap depth to the walls  (mK)")
    ax[0].set_title("Balanced trap depth (travelling wave)")
    ax[0].legend(fontsize=8)
    Qs = np.logspace(4, 6.5, 30)
    latt = []
    for Q in Qs:
        ds = TrapDesign(**{**_kwargs(d), "Q_cell": Q})
        latt.append(ds.mode.power_attenuation_length * 1e3)
    ax[1].loglog(Qs, latt, color="C3")
    ax[1].set_xlabel("cell resonator Q")
    ax[1].set_ylabel("power attenuation length  (mm)")
    ax[1].set_title("Loss budget of the slow wave")
    fig.savefig(os.path.join(RESULTS, "fig_power.png"))
    plt.close(fig)


def fig_molecules(plt):
    fig, ax = plt.subplots(figsize=(5, 3.2))
    names = list(MOLECULES)
    ns = [MOLECULES[n].critical_index for n in names]
    ax.bar(names, ns, color="C0")
    for i, n in enumerate(ns):
        ax.text(i, n + 4, f"{n:.0f}", ha="center", fontsize=8)
    ax.set_ylabel("critical index n* = c d_eff / mu_eff")
    ax.set_title("Slow-down needed for equal Stark and Zeeman coupling")
    fig.savefig(os.path.join(RESULTS, "fig_critical_index.png"))
    plt.close(fig)


def _kwargs(d: TrapDesign) -> dict:
    return dict(molecule=d.molecule, delta_E_2pi=d.delta_E_2pi, delta_B_2pi=None,
                slot_width=d.slot_width, target_index=d.target_index, L_cell=d.L_cell,
                Q_cell=d.Q_cell, pitch=d.pitch, power_per_width=d.power_per_width,
                guide_width=d.guide_width, guide_length=d.guide_length, standing=d.standing)


def main(argv=None) -> int:
    os.makedirs(RESULTS, exist_ok=True)
    d = TrapDesign()
    summary = d.summary()
    summary["travelling_wave_metrics"] = TrapDesign(**{**_kwargs(d), "standing": False}).metrics().__dict__
    summary["high_Q_variant_Q1e6"] = TrapDesign(**{**_kwargs(d), "Q_cell": 1e6}).summary()["metrics"]
    summary["critical_indices"] = {n: m.critical_index for n, m in MOLECULES.items()}
    with open(os.path.join(RESULTS, "design.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    plt = _plt()
    fig_dispersion(d, plt)
    fig_fields(d, plt)
    fig_potentials(d, plt)
    fig_lattice(d, plt)
    fig_power(d, plt)
    fig_molecules(plt)
    m = summary["metrics"]
    print(f"{d.molecule.name} slow-wave slot trap at f_op = {d.f_op/1e9:.4f} GHz")
    print(f"  n_eff = {m['n_eff']:.1f}   (n* = {d.molecule.critical_index:.1f}),  cB/E at centre = {m['cB_over_E_centre']:.1f}")
    print(f"  sheet: L = {d.sheet.L*1e9:.1f} nH, C = {d.sheet.C*1e15:.1f} fF, X_s = {float(d.sheet.X(d.f_op)):.2f} ohm, Q = {d.sheet.Q:.0e}")
    print(f"  slot {d.slot_width*1e6:.0f} um, guided wavelength {m['guided_wavelength_um']:.0f} um, "
          f"{m['cells_per_wavelength']:.1f} cells/wavelength, L_att = {m['L_att_mm']:.2f} mm")
    print(f"  B0 = {m['B0_T']:.3f} T along x, delta_E/2pi = {d.delta_E_2pi/1e6:.0f} MHz, delta_B/2pi = {d.delta_B_2pi/1e6:.1f} MHz")
    print(f"  E centre = {m['E_centre']/100:.0f} V/cm, B centre = {m['B_centre']*1e3:.2f} mT, U_B/U_E = {m['balance_UB_over_UE']:.3f}")
    print(f"  wall barrier {m['depth_z_mK']:.2f} mK, lattice {m['lattice_depth_mK']:.2f} mK, "
          f"f_z = {m['omega_z_2pi_Hz']/1e3:.1f} kHz, f_x = {m['omega_x_2pi_Hz']/1e3:.1f} kHz")
    print(f"  circulating {m['P_circ_W']:.2f} W, dissipated {m['P_diss_W']:.2f} W in {d.guide_length*1e3:.0f} mm x {d.guide_width*1e3:.0f} mm")
    print(f"  figures and design.json written to {RESULTS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
