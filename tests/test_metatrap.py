"""Tests for the metatrap package (slow-wave metamaterial molecule trap)."""

import math

import numpy as np
import pytest

from metatrap.constants import Z0, c, hbar, mu0, muB
from metatrap.fields import (amplitude_for_power, energy_ratio_evanescent, guided_power_numeric,
                             guided_power_per_width, slot_mode_fields)
from metatrap.metasurface import CapacitiveSheet, SeriesLCSheet, SlotGuide, sheet_reactance_for_index
from metatrap.molecules import MOLECULES, critical_index
from metatrap.potentials import dressed_shift, stark_potential, zeeman_potential
from metatrap.trap import TrapDesign, vacuum_comparison

F_OP = 20.7e9
T_SLOT = 25e-6


def lossless_guide(n_target=150.0, t=T_SLOT, f=F_OP):
    X = sheet_reactance_for_index(n_target, t, f)
    sheet = SeriesLCSheet.design(f, X, L=5e-9, Q=1e12, pitch=15e-6)
    return SlotGuide(sheet, t), X


# ---------------------------------------------------------------- molecules
def test_critical_index_one_debye_one_bohr_magneton():
    # 1 D * c = 1e-21 J/T exactly, so n* = 1e-21 / mu_B
    assert critical_index(1.0, 1.0) == pytest.approx(1e-21 / muB, rel=1e-9)
    assert critical_index(1.0, 1.0) == pytest.approx(107.8, rel=1e-3)


def test_caf_critical_index():
    caf = MOLECULES["CaF"]
    # d_eff = 3.07 D / sqrt(3), mu_eff = g_s mu_B / 2
    expected = c * 3.07 * 1e-21 / c / math.sqrt(3) / (caf.g_factor * muB / 2)
    assert caf.critical_index == pytest.approx(expected, rel=1e-12)
    assert 189 < caf.critical_index < 193


def test_zeeman_bias_field():
    caf = MOLECULES["CaF"]
    B0 = caf.zeeman_bias_field(28.0e9)
    assert B0 == pytest.approx(1.0, rel=2e-3)     # ~28 GHz/T for a free electron spin


# ---------------------------------------------------------------- sheet design
def test_sheet_design_hits_reactance_and_is_capacitive():
    sheet = SeriesLCSheet.design(F_OP, 1.1, L=5e-9, Q=1e5, pitch=15e-6)
    assert float(sheet.X(F_OP)) == pytest.approx(1.1, rel=1e-12)
    assert sheet.f_res > F_OP                     # below resonance: capacitive
    assert sheet.Q == pytest.approx(1e5, rel=1e-12)
    assert sheet.Z(F_OP).real == pytest.approx(sheet.R)


def test_sheet_design_rejects_inductive_target():
    with pytest.raises(ValueError):
        SeriesLCSheet.design(F_OP, -1.0, L=5e-9, Q=1e5, pitch=15e-6)


# ---------------------------------------------------------------- dispersion
def test_lossless_dispersion_reproduces_target_index():
    guide, X = lossless_guide(150.0)
    mode = guide.solve(F_OP)
    assert mode.n_eff == pytest.approx(150.0, rel=1e-9)
    assert mode.alpha == pytest.approx(0.0, abs=1e-3)       # Q = 1e12 leaves a ~1e-5 /m residue
    assert mode.power_attenuation_length > 1e3


def test_single_sheet_limit_wide_slot():
    # t >> 1/kappa: kappa -> w mu0 / (2 X)
    X = 2.0
    w = 2 * math.pi * F_OP
    sheet = SeriesLCSheet.design(F_OP, X, L=5e-9, Q=1e12, pitch=15e-6)
    mode = SlotGuide(sheet, t=1e-2).solve(F_OP)
    assert mode.kappa.real == pytest.approx(w * mu0 / (2 * X), rel=1e-9)


def test_merged_sheets_limit_zero_slot():
    # t -> 0: two sheets in parallel, kappa -> w mu0 / X
    X = 2.0
    w = 2 * math.pi * F_OP
    sheet = SeriesLCSheet.design(F_OP, X, L=5e-9, Q=1e12, pitch=15e-6)
    mode = SlotGuide(sheet, t=1e-12).solve(F_OP)
    assert mode.kappa.real == pytest.approx(w * mu0 / X, rel=1e-6)


def test_large_index_approximation():
    guide, X = lossless_guide(200.0)
    mode = guide.solve(F_OP)
    approx = Z0 * (1 + math.exp(-mode.kappa.real * T_SLOT)) / (2 * X)
    assert mode.n_eff == pytest.approx(approx, rel=1e-4)


def test_inductive_sheet_has_no_te_mode():
    sheet = SeriesLCSheet(L=5e-9, C=11e-15, R=0.0, pitch=15e-6)
    f_above = sheet.f_res * 1.01
    assert sheet.X(f_above) < 0
    assert SlotGuide(sheet, T_SLOT).solve(f_above) is None


def test_odd_mode_cutoff_and_existence():
    guide, X = lossless_guide(150.0)
    odd = guide.solve(F_OP, parity=-1)
    assert odd is not None and odd.n_eff < 150.0
    # narrow slot: kappa0 t < 1 -> no odd mode
    sheet = guide.sheet
    assert SlotGuide(sheet, t=1e-6).solve(F_OP, parity=-1) is None


def test_loss_gives_attenuation_matching_small_R_formula():
    X = 1.1
    w = 2 * math.pi * F_OP
    for Q in (1e5, 1e6):
        sheet = SeriesLCSheet.design(F_OP, X, L=5e-9, Q=Q, pitch=15e-6)
        mode = SlotGuide(sheet, t=1.0).solve(F_OP)   # wide slot -> single sheet
        R = sheet.R
        # kappa ~ (w mu0 / 2X)(1 + iR/X), beta ~ kappa  =>  1/(2 Im beta) = X^2 / (w mu0 R)
        expected = X**2 / (w * mu0 * R)
        assert mode.alpha > 0
        assert mode.power_attenuation_length == pytest.approx(expected, rel=0.02)


def test_frequency_sweep_is_monotonic_below_resonance():
    guide, _ = lossless_guide(150.0)
    freqs = F_OP + np.linspace(-10e6, 5e6, 31)
    n, latt = guide.sweep(freqs)
    assert np.all(np.isfinite(n))
    assert np.all(np.diff(n) > 0)                     # slower as the resonance is approached


# ---------------------------------------------------------------- fields and power
def test_field_ratio_at_centre_equals_n_eff():
    guide, _ = lossless_guide(190.0)
    mode = guide.solve(F_OP)
    z = np.array([0.0])
    F = slot_mode_fields(mode, 1e4, z)
    assert F.Bx[0, 0] == pytest.approx(0.0, abs=1e-12)
    assert c * F.Bz[0, 0] / F.Ey[0, 0] == pytest.approx(mode.n_eff, rel=1e-12)


def test_field_continuity_at_the_sheet():
    guide, _ = lossless_guide(190.0)
    mode = guide.solve(F_OP)
    z = np.array([T_SLOT / 2 * (1 - 1e-9), T_SLOT / 2 * (1 + 1e-9)])
    F = slot_mode_fields(mode, 1e4, z)
    assert F.Ey[0, 0] == pytest.approx(F.Ey[1, 0], rel=1e-6)   # tangential E continuous
    assert F.Bz[0, 0] == pytest.approx(F.Bz[1, 0], rel=1e-6)   # normal B continuous


def test_guided_power_closed_form_matches_quadrature():
    guide, _ = lossless_guide(190.0)
    for parity in (+1, -1):
        mode = guide.solve(F_OP, parity=parity)
        P = guided_power_per_width(mode, 1e4)
        assert P == pytest.approx(guided_power_numeric(mode, 1e4), rel=1e-6)
    mode = guide.solve(F_OP)
    A = amplitude_for_power(mode, 1e3)
    assert guided_power_per_width(mode, A) == pytest.approx(1e3, rel=1e-12)


def test_evanescent_energy_ratio():
    assert energy_ratio_evanescent(1.0) == 1.0
    assert energy_ratio_evanescent(10.0) == 199.0


def test_standing_wave_has_shifted_e_and_b_antinodes():
    guide, _ = lossless_guide(190.0)
    mode = guide.solve(F_OP)
    x = np.linspace(-mode.wavelength / 2, mode.wavelength / 2, 401)
    F = slot_mode_fields(mode, 1e4, np.array([0.0]), x, standing=True)
    ixE = np.argmax(F.Ey[0]); ixB = np.argmax(F.Bz[0])
    assert F.Ey[0, ixE] == pytest.approx(2e4, rel=1e-6)
    assert abs(abs(x[ixE] - x[ixB]) - mode.wavelength / 4) < mode.wavelength / 100


# ---------------------------------------------------------------- potentials
def test_dressed_shift_limits_and_signs():
    delta = 2 * math.pi * 200e6
    omega = 2 * math.pi * 10e6
    U = dressed_shift(omega, delta)
    assert U == pytest.approx(hbar * omega**2 / (4 * delta), rel=1e-3)   # perturbative, blue -> positive
    assert dressed_shift(omega, -delta) == pytest.approx(-U)             # red -> attractive
    big = 2 * math.pi * 100e9
    assert dressed_shift(big, delta) == pytest.approx(hbar * big / 2, rel=1e-2)   # saturated
    with pytest.raises(ValueError):
        dressed_shift(omega, 0.0)


def test_stark_and_zeeman_equal_at_critical_field_ratio():
    caf = MOLECULES["CaF"]
    E = 1e4
    B = caf.critical_index * E / c
    d = 2 * math.pi * 300e6
    assert zeeman_potential(caf, B, d) == pytest.approx(stark_potential(caf, E, d), rel=1e-12)


# ---------------------------------------------------------------- assembled trap
@pytest.fixture(scope="module")
def design():
    return TrapDesign(standing=False, nz=201)


def test_balanced_design(design):
    m = design.metrics()
    assert m.n_eff == pytest.approx(design.molecule.critical_index, rel=1e-3)
    assert m.cB_over_E_centre == pytest.approx(m.n_eff, rel=1e-9)
    assert m.balance_UB_over_UE == pytest.approx(1.0, abs=2e-3)
    assert m.depth_z_mK > 0.5
    assert abs(m.z_min_um) < 0.2
    assert m.omega_z_2pi_Hz > 1e3
    assert m.lattice_depth_mK == 0.0
    assert 0 < m.P_diss_W < m.P_circ_W
    assert 0.6 < m.B0_T < 0.9


def test_vacuum_wave_magnetic_term_is_negligible(design):
    E = 1e2      # weak field: both couplings perturbative
    UE, UB = vacuum_comparison(design.molecule, E, design.delta_E_2pi, design.delta_B_2pi)
    # delta_B = delta_E (n_eff/n*)^2 with n_eff = n* to ~3e-5, hence the 1e-3 tolerance
    assert UB / UE == pytest.approx(1 / design.molecule.critical_index**2, rel=1e-3)


def test_standing_wave_lattice_vanishes_when_balanced_and_perturbative():
    kw = dict(power_per_width=20.0, delta_E_2pi=400e6, nz=101, nx=121)   # weak field: Omega << Delta
    bal = TrapDesign(standing=True, **kw).metrics()
    imb = TrapDesign(standing=True, delta_B_2pi=3 * 400e6, **kw).metrics()
    assert bal.lattice_depth_mK < 0.05 * bal.depth_z_mK
    assert imb.lattice_depth_mK > 5 * bal.lattice_depth_mK


def test_depth_scales_linearly_with_power_in_perturbative_regime():
    kw = dict(standing=False, delta_E_2pi=400e6, nz=101)
    d1 = TrapDesign(power_per_width=10.0, **kw).metrics().depth_z_mK
    d2 = TrapDesign(power_per_width=20.0, **kw).metrics().depth_z_mK
    assert d2 / d1 == pytest.approx(2.0, rel=0.05)


def test_red_detuning_rejected():
    with pytest.raises(ValueError):
        TrapDesign(delta_E_2pi=-100e6)


def test_design_script_runs(tmp_path, monkeypatch):
    from metatrap import design as design_mod
    monkeypatch.setattr(design_mod, "RESULTS", str(tmp_path))
    assert design_mod.main() == 0
    for name in ("design.json", "fig_dispersion.png", "fig_fields.png", "fig_potentials.png",
                 "fig_lattice.png", "fig_power.png", "fig_critical_index.png"):
        assert (tmp_path / name).exists()


# ---------------------------------------------------------------- non-resonant patch sheet
def test_capacitive_sheet_is_nonresonant_and_hits_reactance():
    X_target = 4.0
    sheet = CapacitiveSheet.design(F_OP, X_target, pitch=60e-6, eps_r=11.7, tan_delta=1e-5)
    assert float(sheet.X(F_OP)) == pytest.approx(X_target, rel=1e-9)
    assert math.isinf(sheet.f_res)                        # no resonance to detune from
    assert sheet.Q == pytest.approx(1e5, rel=1e-9)        # Q = 1 / tan delta
    # reactance of a pure capacitor falls as 1/f: a 1 % frequency shift moves X by ~1 %
    assert float(sheet.X(F_OP * 1.01)) == pytest.approx(X_target / 1.01, rel=1e-9)
    # parallel-plate overlap: C = eps0 eps_r a^2 / (4 d)
    from metatrap.constants import eps0
    d = sheet.dielectric_thickness
    assert sheet.C_sq == pytest.approx(eps0 * 11.7 * (60e-6) ** 2 / (4 * d), rel=1e-12)


def test_capacitive_sheet_slot_mode_matches_target_index():
    n_target = 48.0
    X = sheet_reactance_for_index(n_target, 150e-6, F_OP)
    sheet = CapacitiveSheet.design(F_OP, X, pitch=60e-6, eps_r=11.7, tan_delta=1e-5)
    mode = SlotGuide(sheet, 150e-6).solve(F_OP)
    assert mode.n_eff == pytest.approx(n_target, rel=2e-3)
    # dielectric-loss-limited attenuation length ~ lambda_g / (4 pi tan delta), to within a factor ~2
    L_att = 1.0 / (2 * mode.alpha)
    assert 0.3 < L_att / (mode.wavelength / (4 * math.pi * 1e-5)) < 3.0


def test_trapdesign_accepts_prebuilt_sheet():
    X = sheet_reactance_for_index(48.0, 150e-6, F_OP)
    sheet = CapacitiveSheet.design(F_OP, X, pitch=60e-6, eps_r=11.7, tan_delta=1e-5)
    d = TrapDesign(slot_width=150e-6, sheet=sheet, power_per_width=50.0, nz=31, nx=15)
    assert d.pitch == pytest.approx(60e-6)
    m = d.metrics()
    assert 40 < m.n_eff < 55
    # balanced detuning ratio: delta_B / delta_E = (n_eff / n*)^2
    n_star = MOLECULES["CaF"].critical_index
    assert d.delta_B_2pi / d.delta_E_2pi == pytest.approx((m.n_eff / n_star) ** 2, rel=1e-6)
    assert m.depth_z_mK > 0
