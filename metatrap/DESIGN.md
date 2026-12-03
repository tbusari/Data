# A slow-wave metamaterial trap for neutral polar molecules

**Design brief.** Build a metamaterial in which the reduced speed of light makes
the electric and magnetic field strengths, as a molecule experiences them,
similar, and use the resulting pair of forces to trap neutral molecules.

**Result.** A vacuum slot between two superconducting capacitive metasurfaces
guides a transverse-electric (TE) wave with phase velocity c/n_eff. At the slot
centre the wave carries c·B = n_eff·E; at n_eff = 191 that is exactly the ratio
at which the electric-dipole coupling of CaF's rotational transition equals the
magnetic-dipole coupling of its electron-spin transition, and at any smaller
n_eff the same balance is reached by setting the two detunings in the ratio
Δ_B/Δ_E = (n_eff/n*)². The balance makes the standing-wave lattice along the
guide switchable. Sections 1, 2 and 4 (physics) stand. Sections 3, 5 and 6
describe the *first* worked design (resonant thin-film cells, 25 µm slot, 1 W,
1.28 mK); the revision note below and `RESEARCH_THRUST.md` §4 give the
corrected baseline that replaces it. Numbers for the first design come from
`python -m metatrap.design` (`results/design.json`); numbers for the revised
baseline from `python -m metatrap.design_space` (`results/design_space.json`).

> **Revision note (3 December 2026).** A full-text literature study
> (`RESEARCH_THRUST.md` §3) showed that the thin-film kinetic-inductance
> metasurface of §3 cannot be built as specified: its 1.1 Ω/sq reactance is a
> 10⁻³ residual of two ~650 Ω reactances and needs cell uniformity ten times
> better than the best reported (0.22 %); thin films at 4 K have Q ≈ 10²–10³,
> not 10⁵; and the sheet current a 1 mK trap requires (~20 kA/m) exceeds the
> measured depairing limit of thin NbTiN/NbN by 10× and the Kerr-nonlinearity
> limit by 10³. The revised baseline is a **non-resonant Nb/a-Si:H/Nb
> overlapping-patch capacitor sheet** (X_s = 4.1 Ω/sq, Q = 1/tan δ ≈ 10⁵ at any
> temperature below T_c, no resonance to detune or scatter), a **150 µm slot**
> (accepts a 60 µm cloud, keeps molecules ≥ 75 µm from the surfaces), n_eff = 48
> with balance through Δ_B = 12.7 MHz, and **51 mW/mm for a 100 µK trap** at a
> sheet current of 1.4 kA/m against a 15 kA/m limit for 500 nm Nb; attenuation
> length 2.7 m, dissipation 0.04 mW. n_eff = n* remains reachable with SrTiO₃
> patch sheets or bulk-Nb slow-wave structures (mm–cm attenuation lengths,
> 4–30 mW dissipation). The same study established that the blue-detuned,
> linearly polarised dressing used here **does not shield** CaF collisions
> (circular polarisation and Ω ≳ Δ are required for shielding), so trap
> lifetimes are two-body limited at ~0.2 s for 10¹⁰ cm⁻³; the earlier hint in
> §6 that the trap might be intrinsically shielded is withdrawn.

---

## 1. Why the speed of light is the knob

For a travelling wave in a medium with effective index n the fields satisfy
B = n E / c. A polar paramagnetic molecule with effective electric dipole
d_eff and effective magnetic moment μ_eff then sees the couplings

    ħΩ_E = d_eff E,        ħΩ_B = μ_eff B = μ_eff n E / c .

They are equal at the **critical index**

    n* = c d_eff / μ_eff .

Because 1 debye × c = 1.000 × 10⁻²¹ J/T, a molecule with a 1 D dipole and a
1 μ_B moment has n* = 107.8. In vacuum (n = 1) the magnetic coupling is
therefore ~100× weaker, and AC magnetic trapping of molecules is negligible;
slowing the wave by a factor of ~100–300 puts the two on an equal footing.

| Molecule (X ²Σ⁺, N = 0) | d (D) | f(N=0→1) (GHz) | n* |
|---|---|---|---|
| CaF | 3.07 | 20.53 | 191 |
| SrF | 3.47 | 15.03 | 216 |
| BaF | 3.17 | 12.94 | 197 |
| YO  | 4.52 | 23.26 | 281 |

(d_eff = d/√3 for the linearly polarised N=0→1 line; μ_eff = g_s μ_B/2 is the
rotating-wave half of a linearly polarised transverse field acting on the
electron spin.)

Two consequences of "similar strengths" are used in the design:

1. **Co-located equal potentials.** In a travelling wave E and B peak at the
   same place, so a blue-detuned Stark wall and a blue-detuned Zeeman wall add,
   doubling the trap depth at fixed power.
2. **Tunable lattice contrast.** In a standing wave the E and B antinodes are a
   quarter wavelength apart. With U_E = U_B the lattice along the guide cancels
   (a smooth 2-D guide); detuning the balance either way restores a lattice.
   The balance is controlled by the static bias field alone (section 4).

## 2. Why a bulk high-index slab is the wrong metamaterial

Molecules must sit in vacuum, and the field they see is fixed by the boundary
conditions of the vacuum region, not by the bulk index. In a thin vacuum slot
cut into a medium (ε_r, μ_r):

* slot normal ∥ E: E_slot = ε_r E (electric enhancement, the wrong way);
* slot normal ∥ H: B_slot = B/μ_r, c B_slot/E_slot = c √(μ_r/ε_r) → needs ε_r/μ_r ≈ 4×10⁴;
* slot normal ⊥ both E and H (slot plane contains E and k): c B_slot/E_slot = n.

Only the last orientation gives the bulk-index ratio, and even then a slot much
thinner than the medium wavelength has no field gradient across it and so no
confinement. A bulk slab with ε_r = μ_r ≈ 190 would also need two resonator
families with loss tangents below 10⁻³ at 0.2 % from resonance.

The guided-wave geometry avoids all of this. For a TE wave in vacuum that is
evanescent in z and travels along x with in-plane index n_eff = c/v_phase,
Faraday's law gives B_z = (β/ω) E_y = n_eff E_y / c and
B_x = (i/ω) ∂E_y/∂z. The time-averaged magnetic energy exceeds the electric by
u_B/u_E = 2 n_eff² − 1. **The in-plane phase velocity of a slow surface wave is
the "speed of light" that sets the field ratio, in vacuum, with an exponential
field profile that provides the confining gradient.**

## 3. The metamaterial: a superconducting capacitive metasurface slot (first design; see revision note)

```
         vacuum
   ──────────────────── sheet 1: NbTiN series-LC array, Z_s = R + iX_s     z = +t/2
         vacuum slot, t = 25 µm  ← molecules here, near z = 0
   ──────────────────── sheet 2: identical                                 z = −t/2
         vacuum
   x: propagation and static bias field B₀;  y: microwave E;  z: slot normal
```

**Unit cell.** Pitch a = 15 µm. Each cell is a strip along y made of a
kinetic inductor (NbTiN, ~10 nm film, 100 pH/sq; 50 squares as a
0.3 µm × 15 µm meander, L = 5.0 nH) in series with an interdigitated capacitor
on sapphire (C = 11.8 fF). The strips tile continuously along y so the array
acts as a sheet with per-square impedance (physics convention e^{−iωt})

    Z_s = R − iωL + i/(ωC),    f_res = 1/(2π√LC) = 20.75 GHz.

Operating 17 MHz *below* resonance the sheet is capacitive with
X_s = +1.11 Ω. A capacitive sheet supports a TE surface wave; an inductive one
does not (checked in `tests/test_metatrap.py::test_inductive_sheet_has_no_te_mode`).

**Dispersion.** Matching E_y and the jump of H_x across both sheets gives the
exact relation (even mode, E_y ∝ cosh κz in the slot; odd mode with the minus
sign, E_y ∝ sinh κz):

    Z_s = (i ω μ₀ / 2κ) (1 ± e^{−κt}),      β² = κ² + k₀²,   n_eff = Re β / k₀ .

For n_eff ≫ 1 this is n_eff ≈ Z₀(1 + e^{−κt})/(2|X_s|): a sheet reactance of
about 1 Ω per square buys an index of about 200. Loss enters through R:
the power attenuation length is L_att ≈ X_s²/(ωμ₀R), which with a cell Q of
10⁵ (R = 6.5 mΩ) is 1.26 mm and with Q = 10⁶ is 12.6 mm. Normal-metal
resonators (Q ~ 10³) would give 13 µm; the metasurface must be superconducting
and cold (NbTiN, T_c ≈ 14 K, at ≤ 4 K).

**Design point** (`TrapDesign()` defaults):

| Quantity | Value |
|---|---|
| Molecule, state | CaF, N = 0, lower electron-spin Zeeman state |
| Operating frequency f_op | 20.734 GHz (N=0→1 + 200 MHz) |
| n_eff (= n* of CaF) | 190.9; v_phase = c/191 |
| Guided wavelength, cells per wavelength | 76 µm, 5.0 |
| Transverse decay length 1/κ | 12.1 µm |
| Slot width t | 25 µm (κt = 2.06) |
| Cell L, C, Q, X_s | 5.0 nH, 11.8 fF, 10⁵, 1.11 Ω |
| Bias field B₀ (along x) | 0.733 T |
| Detunings Δ_E/2π, Δ_B/2π | +200 MHz, +200 MHz (balanced) |
| Guide | 1 mm wide × 1 mm long, standing wave, 1 W circulating |

## 4. Molecular physics and the bias field

The microwave is blue-detuned by Δ_E/2π = 200 MHz from CaF's N=0→1 line, so
the AC Stark shift of N=0 is repulsive and molecules sit at the field
minimum, the slot centre. The same wave's magnetic component B_z must also act
on the molecule at 20.7 GHz; a free electron spin has no second-order AC
Zeeman shift unless a transition is nearby, so a static field B₀ = 0.733 T
along x Zeeman-tunes the electron-spin-flip line to f_op − Δ_B. The lower spin
state then sees a repulsive AC Zeeman shift. Both couplings use the
dressed-state form

    U = sign(Δ) (ħ/2) ( √(Δ² + Ω²) − |Δ| ),

so U_B/U_E = (n_eff/n*)² (Δ_E/Δ_B) in the perturbative limit. **The balance
does not require n_eff to hit n* exactly: the code sets
Δ_B = Δ_E (n_eff/n*)² and B₀ absorbs any index error.** Fabrication tolerance
on the resonators (dX_s/df = −0.063 Ω/MHz, i.e. 6 % of n_eff per MHz) is
therefore handled by B₀ (a 0.1 % change of B₀ moves Δ_B by 20 MHz), by the
choice of f_op after fabrication, and by DC-current tuning of the kinetic
inductance.

Choosing B₀ ∥ x (the propagation direction) matters: B_z is then the only
microwave component transverse to B₀, it is in phase with E_y, linearly
polarised, symmetric in z and nonzero at the centre, so U_E and U_B share the
cosh²(κz) profile and the trap is symmetric. With B₀ ∥ y the quadrature
component B_x would also couple, and because a TE evanescent field has a
transverse spin whose sense flips across the slot centre, the magnetic
potential would become chiral and asymmetric. With B₀ ∥ z only B_x couples and
the magnetic potential vanishes at the centre.

At 0.73 T the electron spin is in the Paschen–Back regime with respect to
CaF's spin–rotation (~40 MHz) and ¹⁹F hyperfine (~120 MHz) structure, so
m_S is a good quantum number, E1 transitions conserve it, and the two shifts
add. The two m_I components of the spin-flip line are ~120 MHz apart, which
sets the ~200 MHz scale of Δ_B.

## 5. Trap performance of the first design (from `results/design.json`; superseded by the revised baseline in the revision note and `RESEARCH_THRUST.md` §4)

Standing wave, 1 W circulating in the 1 mm × 1 mm guide:

| Metric | Value |
|---|---|
| E, B at the trap (antinode, slot centre) | 154 V/cm, 9.8 mT (c·B/E = 191) |
| U_E, U_B at the trap | 1.02 mK each; U_B/U_E = 1.000 |
| Barrier to the walls | 1.28 mK |
| Residual lattice along x (balanced) | 0.05 mK (saturation residue, period λ_g/4) |
| Lattice when Δ_B = 3Δ_E or Δ_E/3 | 0.65 mK, 1.04 mK |
| Trap frequencies f_z, f_x | 6.8 kHz, 3.1 kHz |
| Power dissipated in the sheets | 0.79 W (Q = 10⁵), 0.15 W (Q = 10⁶) |

Travelling wave at 1 W/mm: barrier 0.79 mK with E = 77 V/cm at the centre.
Depth scales linearly with power and inversely with detuning until
Ω ≈ Δ (`results/fig_power.png`). For the same electric field in a vacuum
wave, U_B would be 3.5 × 10⁴ times smaller than U_E
(`results/fig_potentials.png`).

Figures: `fig_dispersion.png` (n_eff and L_att vs frequency, n_eff vs X_s),
`fig_fields.png` (mode profile and c|B|/|E|), `fig_potentials.png`
(U_E, U_B, metamaterial vs vacuum), `fig_lattice.png` (standing-wave maps,
balanced and imbalanced), `fig_power.png` (depth vs power, L_att vs Q),
`fig_critical_index.png` (n* per molecule).

## 6. Realisation notes and limits

* **Effective-medium validity.** 5 cells per guided wavelength is at the edge
  of the sheet-impedance description; the cell could be shrunk to 10 µm
  (7.6 cells) at the price of a smaller capacitor. A full-wave simulation of
  the unit cell with periodic boundaries should replace the series-LC model
  before fabrication, and should include inter-strip capacitance and the
  magnetic (loop) response of the meander, both neglected here.
* **Loss and heat.** For the first design 0.15–0.8 W at 4 K would have been the
  dominant load; the literature shows Q ≥ 10⁵ is not available in thin films
  at 4 K at all. The revised non-resonant sheet removes the problem (X/R =
  1/tan δ, 0.04 mW dissipated). Vortex entry under 0.73 T requires the field
  in the film plane to better than 0.04° (B_c1,⊥ ≤ 6 µT for thin NbTiN).
* **Sheet current, not power, limits depth.** The trap depth fixes the surface
  current in the sheets (J_s = 2|E(t/2)|/|Z_s| for a standing wave). Thin-film
  kinetic inductors are limited to ~1–2 A/m by Kerr nonlinearity and ~1 kA/m
  by depairing; thick Nb carries ~15 kA/m (3 × 10¹⁰ A/m² × 500 nm); bulk Nb at
  100 mT surface field carries 80 kA/m. See `feasibility.py` and
  `design_space.py`.
* **Collisions.** Linearly polarised, far-detuned dressing does not shield
  two-body loss (Karman & Hutson 2018/2019). Expect β ≈ 4–5 × 10⁻¹⁰ cm³/s for
  CaF in N = 0; a shielding scheme for this geometry is a theory task
  (`RESEARCH_THRUST.md`, Aim 1).
* **Thermal photons.** At 4 K and 20.7 GHz the mean occupation is 3.6, so
  the resonators, not the molecules, see the thermal field; the molecules'
  N=0→1 line has negligible spontaneous emission.
* **Confinement along y.** The model is uniform across the 1 mm guide width;
  the real TE mode of a finite strip has a cos-like transverse profile that
  confines weakly along y. End reflectors (a short-circuited section of
  sheet) define the standing wave along x.
* **Loading.** The 25 µm slot is open along its 1 mm edges; molecules can be
  delivered by an optical conveyor from a MOT, or the slot can be made a
  short section of a longer guide whose entrance is widened adiabatically.
* **Tuning.** B₀ sets the balance; f_op (within ±100 MHz of the rotational
  line) and kinetic-inductance bias current set n_eff; both are fast.
* **Odd mode.** The slot also supports an odd TE mode (n_eff = 126 here) with
  E = 0 and B ≠ 0 at the centre, a purely magnetic trap bottom. It is not
  used in the baseline but the solver returns it (`parity=-1`).

## 7. Code map

| File | Content |
|---|---|
| `molecules.py` | molecule data, `critical_index`, bias-field helper |
| `metasurface.py` | `SeriesLCSheet` (resonant cell, first design), `CapacitiveSheet` (non-resonant patch sheet, revised baseline), `SlotGuide.solve` (complex-κ Newton solver for both parities), `sheet_reactance_for_index` |
| `fields.py` | mode profile, standing/travelling fields, closed-form and numerical power normalisation |
| `potentials.py` | dressed-state Stark and Zeeman shifts, balance ratio |
| `trap.py` | `TrapDesign`: assembles sheet → mode → fields → potentials → depth, frequencies, power, B₀ |
| `design.py` | worked design, figures, `results/design.json` |
| `feasibility.py` | sheet-current, depairing, Kerr and bulk-Nb current limits |
| `design_space.py` | platform comparison table (thin-film, a-Si:H patch, SrTiO₃ patch, bulk Nb) for CaF, BaF, OH → `results/design_space.json` |
| `../tests/test_metatrap.py` | 29 checks: n*, dispersion limits (single sheet, merged sheets, cutoff, inductive), loss formula, field ratio and continuity, power quadrature, dressed-state limits, balanced trap, lattice cancellation, non-resonant patch sheet |
