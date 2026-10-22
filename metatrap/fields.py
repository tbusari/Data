"""Fields of the TE slot mode and their power normalisation.

Physics convention exp(i beta x - i w t).  For the even mode with E_y(0) = A:

    |z| <  t/2 :  E_y = A cosh(kappa z)
    |z| >= t/2 :  E_y = A cosh(kappa t/2) exp(-kappa (|z| - t/2))

    B_x = (i/w) dE_y/dz      (in quadrature with E_y)
    B_z = (beta/w) E_y       (in phase with E_y)

so at the slot centre B_x = 0 and c|B_z|/|E_y| = c beta / w = n_eff: the slowed
phase velocity sets the electric-to-magnetic field ratio.

A standing wave (two counter-propagating components of amplitude A each) has
E_y = 2A cos(beta x) cosh(kappa z), B_x = (2iA kappa/w) cos(beta x) sinh(kappa z),
B_z = (2iA beta/w) sin(beta x) cosh(kappa z): the E and B_z antinodes are a
quarter guided wavelength apart along x, as in any standing wave.

Guided power per unit width (travelling wave):  P' = int S_x dz with
S_x = beta |E_y|^2 / (2 w mu0) in vacuum.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .constants import c, mu0
from .metasurface import SlotMode


def _profile(mode: SlotMode, z: np.ndarray):
    """E_y/A and (dE_y/dz)/A for the mode (real parts of kappa used for the shape)."""
    k = mode.kappa.real
    t = mode.t
    z = np.asarray(z, dtype=float)
    inside = np.abs(z) < t / 2
    if mode.parity == +1:
        e_in = np.cosh(k * z)
        de_in = k * np.sinh(k * z)
        edge = math.cosh(k * t / 2)
        dedge = k * math.sinh(k * t / 2)
    else:
        e_in = np.sinh(k * z)
        de_in = k * np.cosh(k * z)
        edge = math.sinh(k * t / 2)
        dedge = k * math.cosh(k * t / 2)
    sgn = np.sign(z)
    e_out = edge * np.exp(-k * (np.abs(z) - t / 2))
    # odd mode is antisymmetric: outside field carries sign(z); its slope continues decaying
    if mode.parity == -1:
        e_out = e_out * sgn
        de_out = -k * e_out
    else:
        de_out = -k * sgn * e_out
    E = np.where(inside, e_in, e_out)
    dE = np.where(inside, de_in, de_out)
    return E, dE


@dataclass
class ModeFields:
    """Field amplitudes (peak values of the harmonic fields) on a grid."""
    x: np.ndarray
    z: np.ndarray
    Ey: np.ndarray       # peak |E_y|, V/m  (shape len(z) x len(x))
    Bx: np.ndarray       # peak |B_x|, T
    Bz: np.ndarray       # peak |B_z|, T
    Bx_signed: np.ndarray  # B_x with the sign of dE/dz (odd in z) for chirality analysis

    @property
    def B(self) -> np.ndarray:
        return np.sqrt(self.Bx**2 + self.Bz**2)


def slot_mode_fields(mode: SlotMode, A: float, z: np.ndarray,
                     x: np.ndarray | None = None, standing: bool = False) -> ModeFields:
    """Peak field amplitudes for amplitude A (V/m) per travelling component.

    standing=False: a single travelling wave, uniform along x (x is then a
    single point).  standing=True: two counter-propagating components of
    amplitude A each, giving E_y = 2A cos(beta x) cosh(kappa z) etc.
    """
    w = mode.omega
    beta = mode.beta.real
    z = np.asarray(z, dtype=float)
    E1, dE1 = _profile(mode, z)
    if not standing:
        x = np.zeros(1) if x is None else np.asarray(x, dtype=float)
        Ey = A * np.abs(E1)[:, None] * np.ones((1, len(x)))
        Bx_s = (A / w) * dE1[:, None] * np.ones((1, len(x)))
        Bz = (A * beta / w) * np.abs(E1)[:, None] * np.ones((1, len(x)))
    else:
        if x is None:
            raise ValueError("standing wave needs an x grid")
        x = np.asarray(x, dtype=float)
        cx = np.cos(beta * x)[None, :]
        sx = np.sin(beta * x)[None, :]
        Ey = 2 * A * np.abs(E1[:, None] * cx)
        Bx_s = (2 * A / w) * dE1[:, None] * cx
        Bz = (2 * A * beta / w) * np.abs(E1[:, None] * sx)
    return ModeFields(x=x, z=z, Ey=Ey, Bx=np.abs(Bx_s), Bz=Bz, Bx_signed=Bx_s)


def guided_power_per_width(mode: SlotMode, A: float) -> float:
    """Travelling-wave power per unit guide width (W/m) for centre amplitude A.

    Closed form for the even mode; numerical quadrature for the odd mode.
    """
    k = mode.kappa.real
    beta = mode.beta.real
    w = mode.omega
    t = mode.t
    pref = beta * A**2 / (2 * w * mu0)
    if mode.parity == +1:
        integral = t / 2 + math.sinh(k * t) / (2 * k) + math.cosh(k * t / 2) ** 2 / k
    else:
        integral = -t / 2 + math.sinh(k * t) / (2 * k) + math.sinh(k * t / 2) ** 2 / k
    return pref * integral


def amplitude_for_power(mode: SlotMode, P_per_width: float) -> float:
    """Centre amplitude A (V/m) for a travelling-wave power per unit width (W/m)."""
    return math.sqrt(P_per_width / guided_power_per_width(mode, 1.0))


def guided_power_numeric(mode: SlotMode, A: float, zmax_factor: float = 20.0,
                         n: int = 200_001) -> float:
    """Brute-force check of guided_power_per_width by trapezoidal quadrature."""
    k = mode.kappa.real
    zmax = mode.t / 2 + zmax_factor / k
    z = np.linspace(-zmax, zmax, n)
    E, _ = _profile(mode, z)
    S = mode.beta.real * (A * E) ** 2 / (2 * mode.omega * mu0)
    return float(np.trapezoid(S, z))


def energy_ratio_evanescent(n_eff: float) -> float:
    """Time-averaged u_B/u_E of a TE evanescent wave in vacuum: 2 n_eff^2 - 1."""
    return 2 * n_eff**2 - 1


__all__ = ["ModeFields", "slot_mode_fields", "guided_power_per_width",
           "amplitude_for_power", "guided_power_numeric", "energy_ratio_evanescent", "c"]
