"""Dressed-state AC Stark and AC Zeeman potentials for a two-level coupling.

For a two-level transition at angular frequency w0 driven at w with Rabi
frequency Omega (rotating-wave approximation, valid for |Delta| << w), the
ground state is shifted by

    U = sign(Delta) * (hbar/2) * ( sqrt(Delta^2 + Omega^2) - |Delta| ),
    Delta = w - w0,

which tends to hbar Omega^2 / (4 Delta) for Omega << |Delta| (red detuning
attractive, blue detuning repulsive) and to +-hbar Omega / 2 when saturated.

Electric (rotational) coupling, linear polarisation:  Omega_E = d_eff E / hbar.
Magnetic (spin-flip) coupling, B1 perpendicular to the static bias field B0,
linear polarisation:                               Omega_B = g mu_B B1 / (2 hbar).

In the Paschen-Back regime (electron Zeeman splitting >> spin-rotation and
hyperfine) the rotational and spin transitions act on different degrees of
freedom and their shifts add.
"""

from __future__ import annotations

import numpy as np

from .constants import hbar, kB, muB
from .molecules import Molecule


def dressed_shift(omega_rabi, delta):
    """Ground-state energy shift (J) of a two-level system; arrays allowed."""
    omega_rabi = np.asarray(omega_rabi, dtype=float)
    delta = float(delta)
    if delta == 0.0:
        raise ValueError("detuning must be non-zero")
    return np.sign(delta) * 0.5 * hbar * (np.sqrt(delta**2 + omega_rabi**2) - abs(delta))


def rabi_electric(mol: Molecule, E):
    """Rabi frequency (rad/s) of the N=0->1 line for peak field E (V/m)."""
    return mol.d_eff * np.asarray(E, dtype=float) / hbar


def rabi_magnetic(mol: Molecule, B_perp):
    """Rabi frequency (rad/s) of the spin flip for peak transverse field B1 (T)."""
    return mol.g_factor * muB * np.asarray(B_perp, dtype=float) / (2 * hbar)


def stark_potential(mol: Molecule, E, delta_E):
    """AC Stark potential (J) of N=0 for peak field E and detuning delta_E (rad/s)."""
    return dressed_shift(rabi_electric(mol, E), delta_E)


def zeeman_potential(mol: Molecule, B_perp, delta_B):
    """AC Zeeman potential (J) of the lower spin state for peak B1 and detuning delta_B."""
    return dressed_shift(rabi_magnetic(mol, B_perp), delta_B)


def to_mK(U):
    """Energy (J) -> temperature equivalent (mK)."""
    return np.asarray(U) / kB * 1e3


def balance_ratio(mol: Molecule, n_eff: float, delta_E: float, delta_B: float) -> float:
    """U_B/U_E in the perturbative limit for a wave with cB = n_eff E.

    (Omega_B/Omega_E)^2 (Delta_E/Delta_B) = (n_eff/n*)^2 (Delta_E/Delta_B).
    """
    return (n_eff / mol.critical_index) ** 2 * (delta_E / delta_B)


__all__ = ["dressed_shift", "rabi_electric", "rabi_magnetic", "stark_potential",
           "zeeman_potential", "to_mK", "balance_ratio"]
