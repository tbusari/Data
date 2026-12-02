"""Sheet-impedance model of the metamaterial and the TE slot-mode dispersion.

Geometry (x = propagation, y = electric field, z = slot normal):

        vacuum
    ============  metasurface sheet, surface impedance Z_s      z = +t/2
        vacuum slot (molecules live here)                        |z| < t/2
    ============  metasurface sheet, surface impedance Z_s      z = -t/2
        vacuum

Each sheet is a 2-D array (pitch a) of superconducting series-LC resonators:
strips along y carrying a kinetic inductance L in series with a capacitor C
every cell, so the sheet impedance per square is Z_s = R - i w L + i/(w C)
(physics time convention exp(-i w t); a capacitive sheet has Im Z_s > 0).
Just below the cell resonance the reactance is small and capacitive, and a
capacitive sheet supports a TE surface wave whose transverse decay constant
kappa is set by the sheet reactance alone.

Matching the TE fields E_y, H_x across both sheets of the slot gives

    Z_s = (i w mu0 / (2 kappa)) * (1 + s exp(-kappa t)),   s = +1 even, -1 odd

where the even mode has E_y ~ cosh(kappa z) in the slot (field minimum at the
centre, used for the blue-detuned trap) and the odd mode E_y ~ sinh(kappa z)
(exact field zero at the centre).  The propagation constant follows from
beta^2 = kappa^2 + k0^2, so the effective index is

    n_eff = Re(beta) / k0 ~ Z0 (1 + s e^{-kappa t}) / (2 |X_s|)   for n_eff >> 1.

Loss (Re Z_s = R) makes kappa and beta complex; Im(beta) is the amplitude
attenuation constant of the guided wave.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import numpy as np

from .constants import Z0, c, mu0


@dataclass
class SeriesLCSheet:
    """Capacitively loaded superconducting strip grating, one resonator per cell."""

    L: float          # series (kinetic) inductance per cell, H
    C: float          # series capacitance per cell, F
    R: float          # series resistance per cell, ohm (superconductor + dielectric loss)
    pitch: float      # unit-cell pitch a, m (same in x and y)
    strip_width: float = 0.3e-6        # strip width, m (for the kinetic-inductance estimate)
    sheet_inductance_per_sq: float = 100e-12  # kinetic inductance per square (~10 nm NbTiN), H
    label: str = "NbTiN series-LC sheet"

    # -- impedance -----------------------------------------------------------
    def Z(self, f: float | np.ndarray) -> complex | np.ndarray:
        """Sheet impedance per square at frequency f (Hz), physics convention."""
        w = 2 * np.pi * np.asarray(f, dtype=float)
        return self.R - 1j * w * self.L + 1j / (w * self.C)

    def X(self, f):
        return np.imag(self.Z(f))

    @property
    def f_res(self) -> float:
        return 1.0 / (2 * math.pi * math.sqrt(self.L * self.C))

    @property
    def Q(self) -> float:
        """Unloaded quality factor of one cell resonator."""
        return math.sqrt(self.L / self.C) / self.R

    @property
    def inductor_squares(self) -> float:
        """Number of film squares needed for L at the given kinetic inductance."""
        return self.L / self.sheet_inductance_per_sq

    @property
    def inductor_length(self) -> float:
        """Strip length (m) of the kinetic inductor at the given strip width."""
        return self.inductor_squares * self.strip_width

    # -- design --------------------------------------------------------------
    @classmethod
    def design(cls, f_op: float, X_target: float, L: float, Q: float,
               pitch: float, **kw) -> "SeriesLCSheet":
        """Choose C so that Im Z_s(f_op) = X_target (>0: capacitive), R from Q."""
        if X_target <= 0:
            raise ValueError("TE surface waves need a capacitive sheet: X_target > 0")
        w = 2 * math.pi * f_op
        C = 1.0 / (w * (X_target + w * L))
        R = math.sqrt(L / C) / Q
        return cls(L=L, C=C, R=R, pitch=pitch, **kw)

    def frequency_sensitivity(self, f_op: float) -> float:
        """dX_s/df at f_op (ohm/Hz), for tolerance analysis."""
        w = 2 * math.pi * f_op
        return 2 * math.pi * (-self.L - 1.0 / (w**2 * self.C))


def sheet_reactance_for_index(n_eff: float, t: float, f: float, parity: int = +1) -> float:
    """Sheet reactance X_s (ohm) giving effective index n_eff for a slot of width t.

    Inverse of the lossless dispersion relation; exact (no large-n approximation).
    """
    k0 = 2 * math.pi * f / c
    kappa = k0 * math.sqrt(n_eff**2 - 1.0)
    return (2 * math.pi * f * mu0 / (2 * kappa)) * (1.0 + parity * math.exp(-kappa * t))


@dataclass
class SlotMode:
    f: float
    t: float
    parity: int
    kappa: complex        # transverse decay constant (1/m), Re > 0
    beta: complex         # propagation constant (1/m)
    Zs: complex

    @property
    def k0(self) -> float:
        return 2 * math.pi * self.f / c

    @property
    def omega(self) -> float:
        return 2 * math.pi * self.f

    @property
    def n_eff(self) -> float:
        return float(self.beta.real / self.k0)

    @property
    def phase_velocity(self) -> float:
        return c / self.n_eff

    @property
    def alpha(self) -> float:
        """Amplitude attenuation constant Im(beta), 1/m."""
        return float(self.beta.imag)

    @property
    def power_attenuation_length(self) -> float:
        """1/e length of the guided power, m (inf if lossless)."""
        return math.inf if self.alpha == 0 else 1.0 / (2 * self.alpha)

    @property
    def decay_length(self) -> float:
        """1/kappa, the transverse e-folding length of the field, m."""
        return 1.0 / self.kappa.real

    @property
    def wavelength(self) -> float:
        return 2 * math.pi / self.beta.real

    @property
    def cB_over_E_centre(self) -> float:
        """c|B|/|E| at the slot centre of the even mode (= n_eff exactly)."""
        return self.n_eff


class SlotGuide:
    """Two identical metasurfaces facing each other across a vacuum slot of width t."""

    def __init__(self, sheet: SeriesLCSheet, t: float):
        self.sheet = sheet
        self.t = t

    def solve(self, f: float, parity: int = +1, Zs: Optional[complex] = None,
              tol: float = 1e-12, maxiter: int = 200) -> Optional[SlotMode]:
        """Solve  kappa Z_s = (i w mu0 / 2)(1 + s e^{-kappa t})  for complex kappa.

        Returns None when the mode is cut off (odd mode with kappa0 t < 1, or an
        inductive sheet, which carries no TE surface wave).
        """
        if parity not in (+1, -1):
            raise ValueError("parity must be +1 (even) or -1 (odd)")
        w = 2 * math.pi * f
        Zs = complex(self.sheet.Z(f)) if Zs is None else complex(Zs)
        if Zs.imag <= 0:
            return None
        k0 = w / c
        g0 = 1j * w * mu0 / 2.0
        kappa = g0 / Zs                      # single-sheet starting point
        if parity == -1 and (kappa.real * self.t) <= 1.0:
            return None                      # odd mode below cutoff
        if parity == -1:
            kappa = kappa * (1 - math.exp(-kappa.real * self.t)) + 1e-9 * kappa
        for _ in range(maxiter):
            ex = np.exp(-kappa * self.t)
            g = kappa * Zs - g0 * (1 + parity * ex)
            dg = Zs + g0 * parity * self.t * ex
            step = g / dg
            kappa -= step
            if abs(step) < tol * max(1.0, abs(kappa)):
                break
        if kappa.real <= 0 or not np.isfinite(kappa):
            return None
        residual = abs(kappa * Zs - g0 * (1 + parity * np.exp(-kappa * self.t)))
        if residual > 1e-6 * abs(g0):
            raise RuntimeError(f"dispersion solver did not converge (residual {residual:.3e})")
        beta = np.sqrt(kappa**2 + k0**2)
        if beta.real < 0:
            beta = -beta
        return SlotMode(f=f, t=self.t, parity=parity, kappa=complex(kappa),
                        beta=complex(beta), Zs=Zs)

    def sweep(self, freqs: np.ndarray, parity: int = +1):
        """n_eff and power attenuation length over a frequency array (NaN where cut off)."""
        n = np.full(len(freqs), np.nan)
        latt = np.full(len(freqs), np.nan)
        for i, f in enumerate(freqs):
            m = self.solve(float(f), parity=parity)
            if m is not None:
                n[i] = m.n_eff
                latt[i] = m.power_attenuation_length
        return n, latt

    def effective_medium_ok(self, mode: SlotMode, ratio: float = 4.0) -> bool:
        """True when the guided wavelength spans at least `ratio` unit cells."""
        return mode.wavelength >= ratio * self.sheet.pitch


__all__ = ["SeriesLCSheet", "SlotGuide", "SlotMode", "sheet_reactance_for_index"]


@dataclass
class CapacitiveSheet:
    """Non-resonant capacitive sheet: two layers of overlapping superconducting
    patches (side ~ pitch, offset by half a cell) separated by a thin dielectric.

    Current along the sheet crosses one overlap capacitor per cell, so the sheet
    capacitance per square is C_sq = eps0 eps_r a^2 / (4 d) for a square lattice
    of pitch a and dielectric thickness d.  The reactance X_s = 1/(w C_sq) is set
    by geometry alone (no resonance, no detuning tolerance, no kinetic
    nonlinearity); the loss is the dielectric's, R = X_s tan(delta) + R_metal,
    so the guided wave decays in 1/(4 pi tan delta) guided wavelengths.
    """

    pitch: float
    dielectric_thickness: float
    eps_r: float
    tan_delta: float
    R_metal: float = 0.0           # ohm per square, both metal layers together
    metal_thickness: float = 300e-9
    label: str = "Nb/dielectric/Nb overlapping-patch sheet"

    @property
    def C_sq(self) -> float:
        from .constants import eps0
        return eps0 * self.eps_r * self.pitch**2 / (4 * self.dielectric_thickness)

    def Z(self, f):
        w = 2 * np.pi * np.asarray(f, dtype=float)
        X = 1.0 / (w * self.C_sq)
        return self.R_metal + X * self.tan_delta + 1j * X

    def X(self, f):
        return np.imag(self.Z(f))

    @property
    def Q(self) -> float:
        return 1.0 / self.tan_delta

    @property
    def f_res(self) -> float:
        return math.inf

    @classmethod
    def design(cls, f_op: float, X_target: float, pitch: float, eps_r: float,
               tan_delta: float, **kw) -> "CapacitiveSheet":
        """Choose the dielectric thickness that gives X_s = X_target at f_op."""
        from .constants import eps0
        w = 2 * math.pi * f_op
        C = 1.0 / (w * X_target)
        d = eps0 * eps_r * pitch**2 / (4 * C)
        return cls(pitch=pitch, dielectric_thickness=d, eps_r=eps_r, tan_delta=tan_delta, **kw)


__all__.append("CapacitiveSheet")
