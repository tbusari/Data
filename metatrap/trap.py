"""Assembled trap: metasurface slot guide -> fields -> molecular potentials -> metrics.

Coordinate and polarisation choices (see DESIGN.md):

* x  propagation along the slot, static bias field B0 along x;
* y  microwave electric field E_y (TE mode), transverse to the guide;
* z  slot normal; the trap sits near z = 0 in the vacuum slot.

With B0 along x, only the microwave component B_z (in phase with E_y, and
c B_z = n_eff E_y at the slot centre) drives the spin flip; B_x is parallel to
B0 and does not.  Both the N=0->1 Stark coupling and the spin-flip Zeeman
coupling are then linearly polarised, symmetric in z, and share the same
spatial profile cosh(kappa z) in the slot.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

from .constants import c, kB, hbar
from .fields import ModeFields, amplitude_for_power, slot_mode_fields
from .metasurface import SeriesLCSheet, SlotGuide, SlotMode, sheet_reactance_for_index
from .molecules import MOLECULES, Molecule
from .potentials import stark_potential, zeeman_potential


@dataclass
class TrapMetrics:
    n_eff: float
    cB_over_E_centre: float
    E_centre: float            # V/m
    B_centre: float            # T
    U_E_centre_mK: float
    U_B_centre_mK: float
    balance_UB_over_UE: float
    U_min_mK: float
    z_min_um: float
    depth_z_mK: float          # barrier to the nearer wall from the minimum
    lattice_depth_mK: float    # along x (0 for a travelling wave)
    omega_z_2pi_Hz: float
    omega_x_2pi_Hz: float
    P_circ_W: float            # circulating power in the guide of width w
    P_diss_W: float            # power dissipated in the metasurfaces
    B0_T: float
    L_att_mm: float
    guided_wavelength_um: float
    cells_per_wavelength: float


@dataclass
class TrapDesign:
    molecule: Molecule = field(default_factory=lambda: MOLECULES["CaF"])
    delta_E_2pi: float = 200e6        # Stark detuning / 2pi, Hz (>0 blue)
    delta_B_2pi: Optional[float] = None   # Zeeman detuning / 2pi, Hz (None: balanced)
    slot_width: float = 25e-6         # t, m
    target_index: Optional[float] = None  # None: n* of the molecule
    L_cell: float = 5e-9              # kinetic inductance per cell, H
    Q_cell: float = 1e5
    pitch: float = 15e-6
    power_per_width: float = 1e3      # circulating travelling power per unit width, W/m
    guide_width: float = 1e-3         # m
    guide_length: float = 1e-3        # m (standing-wave cavity length)
    standing: bool = True
    nz: int = 401
    nx: int = 241
    sheet: object = None              # pre-built sheet (SeriesLCSheet or CapacitiveSheet); None: design for n*

    def __post_init__(self):
        if self.delta_E_2pi <= 0:
            raise ValueError("this trap is blue detuned: delta_E_2pi > 0 (molecules sit at the field minimum)")
        self.f_op = self.molecule.f_rot_hz + self.delta_E_2pi
        self.n_target = self.target_index or self.molecule.critical_index
        if self.sheet is None:
            X_target = sheet_reactance_for_index(self.n_target, self.slot_width, self.f_op)
            self.sheet = SeriesLCSheet.design(self.f_op, X_target, L=self.L_cell,
                                              Q=self.Q_cell, pitch=self.pitch)
        else:
            self.pitch = self.sheet.pitch
        self.guide = SlotGuide(self.sheet, self.slot_width)
        self.mode: SlotMode = self.guide.solve(self.f_op, parity=+1)
        if self.mode is None:
            raise RuntimeError("no guided even TE mode at the operating point")
        if self.delta_B_2pi is None:
            # balance U_B = U_E at the slot centre in the perturbative limit
            self.delta_B_2pi = self.delta_E_2pi * (self.mode.n_eff / self.molecule.critical_index) ** 2
        self.f_spin = self.f_op - self.delta_B_2pi
        self.B0 = self.molecule.zeeman_bias_field(self.f_spin)

    # -- fields --------------------------------------------------------------
    @property
    def amplitude(self) -> float:
        """Centre E amplitude per travelling component, V/m."""
        return amplitude_for_power(self.mode, self.power_per_width)

    def grid(self):
        z = np.linspace(-self.slot_width / 2, self.slot_width / 2, self.nz)
        if self.standing:
            lam = self.mode.wavelength
            x = np.linspace(-lam / 2, lam / 2, self.nx)
        else:
            x = np.zeros(1)
        return x, z

    def fields(self) -> ModeFields:
        x, z = self.grid()
        return slot_mode_fields(self.mode, self.amplitude, z, x, standing=self.standing)

    # -- potentials ----------------------------------------------------------
    def potentials(self, F: ModeFields | None = None):
        """U_E, U_B, U_total (J) on the (z, x) grid."""
        F = self.fields() if F is None else F
        UE = stark_potential(self.molecule, F.Ey, 2 * math.pi * self.delta_E_2pi)
        UB = zeeman_potential(self.molecule, F.Bz, 2 * math.pi * self.delta_B_2pi)
        return UE, UB, UE + UB

    # -- metrics -------------------------------------------------------------
    def metrics(self) -> TrapMetrics:
        x, z = self.grid()
        F = self.fields()
        UE, UB, U = self.potentials(F)
        iz0 = np.argmin(np.abs(z))
        if self.standing:
            ix0 = np.argmin(np.abs(x))          # E antinode
        else:
            ix0 = 0
        # global minimum inside the slot
        imin = np.unravel_index(np.argmin(U), U.shape)
        Umin = U[imin]
        # barrier to the walls at the x of the minimum
        wall = min(U[0, imin[1]], U[-1, imin[1]])
        depth_z = wall - Umin
        # lattice depth along x at z of the minimum
        lattice = (U[imin[0], :].max() - Umin) if self.standing else 0.0
        # trap frequencies from finite differences around the minimum
        m = self.molecule.mass_kg
        dz = z[1] - z[0]
        iz = min(max(imin[0], 1), len(z) - 2)
        kz = (U[iz + 1, imin[1]] - 2 * U[iz, imin[1]] + U[iz - 1, imin[1]]) / dz**2
        wz = math.sqrt(max(kz, 0.0) / m)
        if self.standing and len(x) > 2:
            dx = x[1] - x[0]
            ix = min(max(imin[1], 1), len(x) - 2)
            kx = (U[imin[0], ix + 1] - 2 * U[imin[0], ix] + U[imin[0], ix - 1]) / dx**2
            wx = math.sqrt(max(kx, 0.0) / m)
        else:
            wx = 0.0
        # power book-keeping
        P_circ = self.power_per_width * self.guide_width
        Latt = self.mode.power_attenuation_length
        if self.standing:
            # fraction of circulating power lost per round trip in a cavity of length L
            P_diss = P_circ * (1 - math.exp(-2 * self.guide_length / Latt))
        else:
            P_diss = P_circ * (1 - math.exp(-self.guide_length / Latt))
        Ec = F.Ey[iz0, ix0]
        Bc = F.Bz[iz0, ix0] if not self.standing else F.Bz[iz0, np.argmin(np.abs(np.abs(x) - self.mode.wavelength / 4))]
        UEc = UE[iz0, ix0] if not self.standing else UE[iz0, ix0]
        UBc = UB[iz0, ix0] if not self.standing else UB[iz0, np.argmin(np.abs(np.abs(x) - self.mode.wavelength / 4))]
        return TrapMetrics(
            n_eff=self.mode.n_eff,
            cB_over_E_centre=c * Bc / Ec,
            E_centre=float(Ec), B_centre=float(Bc),
            U_E_centre_mK=float(UEc / kB * 1e3), U_B_centre_mK=float(UBc / kB * 1e3),
            balance_UB_over_UE=float(UBc / UEc),
            U_min_mK=float(Umin / kB * 1e3), z_min_um=float(z[imin[0]] * 1e6),
            depth_z_mK=float(depth_z / kB * 1e3), lattice_depth_mK=float(lattice / kB * 1e3),
            omega_z_2pi_Hz=wz / (2 * math.pi), omega_x_2pi_Hz=wx / (2 * math.pi),
            P_circ_W=P_circ, P_diss_W=P_diss, B0_T=self.B0, L_att_mm=Latt * 1e3,
            guided_wavelength_um=self.mode.wavelength * 1e6,
            cells_per_wavelength=self.mode.wavelength / self.pitch,
        )

    def summary(self) -> dict:
        mt = self.metrics()
        s = self.sheet
        return {
            "molecule": self.molecule.name,
            "f_op_GHz": self.f_op / 1e9,
            "delta_E_2pi_MHz": self.delta_E_2pi / 1e6,
            "delta_B_2pi_MHz": self.delta_B_2pi / 1e6,
            "critical_index": self.molecule.critical_index,
            "metasurface": {
                "type": type(s).__name__,
                "cell_pitch_um": self.pitch * 1e6,
                "X_s_ohm": float(s.X(self.f_op)),
                "R_s_ohm": float(np.real(s.Z(self.f_op))),
                "Q_cell": s.Q,
                **({"L_nH": s.L * 1e9, "C_fF": s.C * 1e15, "f_res_GHz": s.f_res / 1e9,
                    "dX_df_ohm_per_MHz": s.frequency_sensitivity(self.f_op) * 1e6,
                    "inductor_squares": s.inductor_squares,
                    "inductor_length_um": s.inductor_length * 1e6}
                   if hasattr(s, "L") else
                   {"dielectric_nm": s.dielectric_thickness * 1e9, "eps_r": s.eps_r,
                    "tan_delta": s.tan_delta, "C_sq_pF": s.C_sq * 1e12}),
            },
            "slot_width_um": self.slot_width * 1e6,
            "guide_width_mm": self.guide_width * 1e3,
            "guide_length_mm": self.guide_length * 1e3,
            "standing_wave": self.standing,
            "decay_length_um": self.mode.decay_length * 1e6,
            "metrics": mt.__dict__,
        }


def vacuum_comparison(mol: Molecule, E_centre: float, delta_E_2pi: float, delta_B_2pi: float):
    """U_E and U_B (J) for the same E amplitude in a vacuum wave, cB = E (n_eff = 1)."""
    UE = stark_potential(mol, E_centre, 2 * math.pi * delta_E_2pi)
    UB = zeeman_potential(mol, E_centre / c, 2 * math.pi * delta_B_2pi)
    return float(UE), float(UB)


__all__ = ["TrapDesign", "TrapMetrics", "vacuum_comparison"]
