"""Molecular data for 2-Sigma polar radicals and the critical refractive index.

The trap couples to two transitions of a 2-Sigma molecule in its N=0 ground
rotational state:

* the electric-dipole rotational transition N=0 -> N=1 at f_rot = 2B, with an
  effective transition dipole d_eff = d / sqrt(3) for linearly polarised light;
* the magnetic-dipole electron-spin-flip transition, Zeeman-tuned by a static
  field B0 to f_Z = g_s mu_B B0 / h, with effective moment mu_eff = g_s mu_B / 2
  (the rotating-wave half of a linearly polarised transverse field).

For a wave with E = v_p B the Rabi frequencies are Omega_E = d_eff E / hbar and
Omega_B = mu_eff B / hbar; they are equal when v_p = c / n* with

    n* = c d_eff / mu_eff.

For d = 1 D and mu_eff = 1 mu_B this is 107.8, because 1 D * c = 1e-21 J/T.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .constants import amu, c, debye, g_s, muB


@dataclass(frozen=True)
class Molecule:
    name: str
    mass_amu: float
    dipole_debye: float         # body-frame permanent dipole |d|
    f_rot_hz: float             # N=0 -> N=1 transition frequency (~2B)
    g_factor: float = g_s       # electron-spin g-factor (2-Sigma, N=0)
    clebsch: float = 1.0 / math.sqrt(3.0)   # <1,M| cos(theta) |0,0> summed strength
    notes: str = ""

    @property
    def mass_kg(self) -> float:
        return self.mass_amu * amu

    @property
    def dipole_Cm(self) -> float:
        return self.dipole_debye * debye

    @property
    def d_eff(self) -> float:
        """Effective transition dipole for the N=0->1 line, C m."""
        return self.dipole_Cm * self.clebsch

    @property
    def mu_eff(self) -> float:
        """Effective RWA magnetic transition moment of the spin flip, J/T."""
        return self.g_factor * muB / 2.0

    @property
    def critical_index(self) -> float:
        """n* at which d_eff E = mu_eff B for a wave with E = (c/n) B."""
        return c * self.d_eff / self.mu_eff

    def zeeman_bias_field(self, f_spin_hz: float) -> float:
        """Static field B0 (tesla) that puts the spin-flip line at f_spin_hz."""
        from .constants import h
        return h * f_spin_hz / (self.g_factor * muB)


def critical_index(dipole_debye: float, mu_eff_in_muB: float = 1.0,
                   clebsch: float = 1.0) -> float:
    """n* = c d_eff / mu_eff for arbitrary first-order couplings."""
    return c * dipole_debye * debye * clebsch / (mu_eff_in_muB * muB)


# Rotational constants and dipoles: standard spectroscopic values, rounded.
MOLECULES = {
    "CaF": Molecule("CaF", 59.08, 3.07, 2 * 10.267e9,
                    notes="X2Sigma+, B=10.267 GHz; laser-coolable; microwave trap studied by Wright et al. 2019"),
    "SrF": Molecule("SrF", 106.6, 3.47, 2 * 7.517e9,
                    notes="X2Sigma+, B=7.517 GHz; first laser-cooled molecule"),
    "BaF": Molecule("BaF", 156.3, 3.17, 2 * 6.47e9,
                    notes="X2Sigma+, B=6.47 GHz"),
    "YO": Molecule("YO", 104.9, 4.52, 2 * 11.63e9,
                   notes="X2Sigma+, B=11.63 GHz"),
}

__all__ = ["Molecule", "MOLECULES", "critical_index"]
