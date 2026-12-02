"""Current handling and nonlinearity limits of the metasurface sheets.

The surface wave's magnetic field at a sheet is carried by a surface current.
From the jump condition the peak sheet current density is

    J_s = |E_y(t/2)| / |Z_s|          (A/m, per sheet, travelling wave)

and twice that at the antinode of a standing wave.  For a given trap depth the
field is fixed, so J_s is a requirement on the sheet, independent of how the
cells are built.  Three ceilings are compared with it:

1. Kinetic-inductance (thin-film) cells.  For a cell of pitch a that must
   provide inductance L from a film of sheet kinetic inductance L_sq, the
   longest meander that fits is l_max = a sqrt(L / L_sq) and its total
   conductor width is N w = L_sq l / L, so the depairing current of the cell
   is I_dep = J_dep d (N w) whatever the split into strips.  Kinetic
   inductance is also nonlinear, L(I) = L(1 + (I/I*)^2); keeping the sheet
   reactance within a fraction `tol` of its design value requires
   (I/I*)^2 <= tol X_s / (w L).  Near resonance (X_s << w L) this is the
   binding limit.

2. Bulk (geometric) superconducting structures.  Niobium cavities sustain
   peak surface fields of order 100 mT, i.e. sheet currents of order
   80 kA/m, without nonlinearity.  Deep grooves, corrugations or stacked
   quarter-wave resonators realise the capacitive sheet geometrically.

3. Room-temperature copper (PCB demonstrator): current is not the limit;
   loss is.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .constants import mu0
from .metasurface import SlotMode


def sheet_current_peak(mode: SlotMode, A: float, standing: bool = False) -> float:
    """Peak sheet current density (A/m) on each sheet for centre amplitude A (V/m)."""
    k = mode.kappa.real
    edge = math.cosh(k * mode.t / 2) if mode.parity == +1 else math.sinh(k * mode.t / 2)
    Js = A * edge / abs(mode.Zs)
    return 2 * Js if standing else Js


def amplitude_for_sheet_current(mode: SlotMode, Js: float, standing: bool = False) -> float:
    """Centre amplitude A (V/m) that produces peak sheet current Js (A/m)."""
    return Js / sheet_current_peak(mode, 1.0, standing)


@dataclass
class KineticInductorLimits:
    pitch: float
    L_cell: float
    L_sq: float
    thickness: float
    J_dep: float = 1e11          # A/m^2, depairing current density (measured 0.5-1.5e11 for NbTiN/NbN films)
    I_star_over_I_dep: float = 1.0   # nonlinearity current I* relative to I_dep

    @property
    def meander_length_max(self) -> float:
        return self.pitch * math.sqrt(self.L_cell / self.L_sq)

    @property
    def conductor_width_total(self) -> float:
        return self.L_sq * self.meander_length_max / self.L_cell

    @property
    def I_dep(self) -> float:
        return self.J_dep * self.thickness * self.conductor_width_total

    def I_nonlinear(self, X_s: float, omega_L: float, tol: float = 0.1) -> float:
        """Max cell current keeping the sheet reactance within `tol` of design."""
        return self.I_star_over_I_dep * self.I_dep * math.sqrt(tol * X_s / omega_L)

    def sheet_current_limits(self, X_s: float, omega_L: float, tol: float = 0.1):
        """(depairing, nonlinearity) limits on the sheet current density, A/m."""
        return self.I_dep / self.pitch, self.I_nonlinear(X_s, omega_L, tol) / self.pitch


def bulk_niobium_sheet_current_limit(B_surface_max: float = 0.10) -> float:
    """Sheet current (A/m) at a peak surface field B_surface_max (T) on bulk Nb."""
    return B_surface_max / mu0


__all__ = ["sheet_current_peak", "amplitude_for_sheet_current", "KineticInductorLimits",
           "bulk_niobium_sheet_current_limit"]
