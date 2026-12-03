# Research thrust: electric–magnetic balanced microwave trapping of polar molecules on a slow-wave superconducting metasurface

Formal statement of the thrust, prepared for proposal writing. Dated 2 December 2026.
Companion files: `DESIGN.md` (physics and worked design, revised), `PRIOR_ART_AND_ROADMAP.md`
(first-pass survey, superseded where this document differs), `references.bib`
(bibliography), `design_space.py` / `results/design_space.json` (platform table reproduced
in §4), `tests/test_metatrap.py` (29 checks on the model).

**How evidence is marked in this document.**
[R] the paper was read in full text (arXiv PDF or HTML, publisher PDF where open) during this
study; [A] abstract or selected sections only; [S] search-result snippet only, details unverified;
[U] from memory, unverified. Seven literature strands were read by dedicated reviewers between
1 and 3 December 2026 (molecular physics and shielding; metamaterials and superconducting films;
superconducting chips and surfaces; microwave and AC traps for molecules; AC Zeeman and
magnetic-field engineering; evanescent-wave spin and chiral coupling; funding and facilities),
about 200 papers in full text in total. Publisher sites that block automated access (APS, Nature,
Science, IEEE, Elsevier, ACS) could not be read directly; those papers are cited from their arXiv
versions where one exists and are otherwise marked [S] or [U].

---

## 1. The claim, in one paragraph

A polar paramagnetic molecule couples to a microwave field through two transitions near the same
frequency: an electric-dipole rotational transition (N = 0 → 1, 20.5 GHz for CaF) and a
magnetic-dipole electron-spin flip that a static field tunes to the same frequency
(0.74 T for CaF). In vacuum the magnetic coupling is weaker by the ratio
μ_eff/(c·d_eff) ≈ 1/191. In a guided wave with phase index n_eff the magnetic field is larger
by n_eff relative to the electric field, so at the **critical index** n* = c·d_eff/μ_eff the two
couplings are equal. We propose to build a superconducting capacitive metasurface slot that
guides a transverse-electric wave with n_eff in the range 30–190, to dress CaF in it with a single
blue-detuned microwave tone so that the AC Stark and AC Zeeman repulsions act together, and to
use the ratio of the two as a control knob: when the two potentials are balanced their standing-wave
lattices cancel (E and B antinodes are a quarter guided wavelength apart), when they are not the
lattice switches on. No experiment has used the magnetic component of a microwave field to act on
a molecule, no theory of microwave-dressed molecular collisions includes the microwave magnetic
field, and no superconducting slow-wave structure has been built to hold a particle in its field.
Those three gaps are the thrust.

## 2. Physical basis (summary; derivations and code in `DESIGN.md`)

**Critical index.** With d_eff = d/√3 for N = 0 → 1 and μ_eff = g_S μ_B/2 for the spin flip,
n* = c·d_eff/μ_eff. Since 1 D·c = 10⁻²¹ J/T exactly, n* = 107.8 × (d_eff/1 D)/(μ_eff/1 μ_B).
CaF: 190.9; SrF: 216; BaF: 197; YO: 281; OH (two-level estimate): 133.

**Slot guide.** Two identical sheets of surface impedance Z_s (physics convention e^{−iωt},
capacitive means Im Z_s > 0) separated by a vacuum slot of width t support an even TE mode with
E_y ∝ cosh κz, satisfying Z_s = (iωμ₀/2κ)(1 + e^{−κt}), β² = κ² + k₀², n_eff = β/k₀. For
n_eff ≫ 1, n_eff ≈ Z₀(1 + e^{−κt})/(2|X_s|). At the slot centre the longitudinal magnetic field is
in phase with E_y with c·B_z/E_y = n_eff; the transverse component B_x is in quadrature and
reverses across the centre (transverse spin), so the static bias field is put along x and only B_z
drives the spin flip. Loss: L_att = X_s²/(ωμ₀R_s) for a general sheet; for a dielectric-loss-limited
capacitive sheet L_att ≈ λ_g/(4π tan δ).

**Potentials.** For blue detuning Δ > 0 from either transition the molecule in the upper dressed
state feels U = (ħ/2)(√(Δ² + Ω²) − Δ) ≈ ħΩ²/(4Δ), with Ω_E = d_eff E/ħ and Ω_B = g μ_B B_⊥/(2ħ).
Balance: U_B/U_E = (n_eff/n*)² (Δ_E/Δ_B). With Δ_B = Δ_E (n_eff/n*)² the two contributions are
equal at any n_eff ≤ n*; the static field B₀ sets Δ_B and is the fine-balance knob. A molecule
confined between two repulsive sheets at the slot centre sits in a field minimum along z and in
the lattice-free trough along x when balanced.

**What is new.** (i) Using n_eff to set the E/B ratio seen by a particle; (ii) a molecule dressed
simultaneously on an E1 and an M1 transition by one field; (iii) the balance-controlled lattice;
(iv) a superconducting metasurface whose function is to hold a particle rather than to be a
resonator or amplifier. The closest precedent, found during this study, is an optical proposal
posted on 10 November 2026 (Orellana-Paillaleo, Vera & Solano, arXiv:2611.14607 [R]) for E1 + M1
trapping of Er and Dy near a narrow magnetic-dipole line: it defines a critical *detuning* at
which |U_M| = |U_E| in a free-space beam and notes the λ/4 separation of electric and magnetic
antinodes in a standing wave. Our scheme reaches the same balance through the *index* of a guided
wave, at microwave frequencies, for a molecule, with the two transitions on different degrees of
freedom (rotation and electron spin); it should cite that paper as the optical analogue.

## 3. What the deep literature read establishes and rules out

### 3.1 Molecular physics (CaF; microwave dressing; collisions; samples)

**Microwave shielding does not come for free in this trap.** The shielding literature
(Karman & Hutson 2018 [R]; Lassablière & Quéméner 2018 [R]; Karman & Hutson 2019 [R];
Karman, Yan & Zwierlein 2021 [R]; Anderegg et al. 2021 [R]; Schindewolf et al. 2022 [R];
Bigagli et al. 2023, 2024 [R]; Lin et al. 2023 [R]; Chen et al. 2023 [R]) is unanimous that
shielding requires **circular** polarisation and **Ω ≳ Δ**. For linear polarisation (π or in-plane)
the coupling from the entrance channel |++⟩ to the repulsive branch vanishes for collisions along
the polarisation axis, leaving a hole in the shield; the entrance channel crosses the lower dressed
pair level outside the barrier; losses persist at high Ω and are structured by field-linked
resonances (Karman & Hutson 2019 §III–IV; Karman, Yan & Zwierlein 2021 Fig. 5; observed by Chen
et al. 2023 as ellipticity → 45°). Our baseline (linear E ∥ y, Δ_E = 200 MHz ≫ Ω) is therefore
**unshielded**. Expected two-body loss for CaF in N = 0: β ≈ 4–5 × 10⁻¹⁰ cm³/s (measured bare
4.2(8) × 10⁻¹⁰, Anderegg 2021; universal 5 × 10⁻¹⁰, Karman & Hutson 2019), possibly resonantly
larger. Lifetimes: ~2 s at 10⁹ cm⁻³, 0.2 s at 10¹⁰ cm⁻³, 2 ms at 10¹² cm⁻³. A first
demonstration at MOT-like densities is unaffected; a dense or degenerate sample needs a shielding
scheme designed for this geometry (Aim 1).

**No shielding theory includes the microwave magnetic field.** Karman & Hutson 2018 SI states
explicitly that the interaction of the magnetic moments with the microwave magnetic field is not
included. In our trap it is equal to the electric coupling by construction. The two-body problem
for a molecule dressed on both E1 and M1 transitions is therefore open (Aim 1).

**Static-field shielding exists for CaF.** Mukherjee et al. 2023 [R]: loss suppressed by ≥10⁷
at 23 kV/cm; Ho et al. 2026 [R]: 22.5 kV/cm plus a red-detuned σ⁻ microwave on (1,0) → (1,1)
gives total loss 2.4 × 10⁻¹³ cm³/s at Ω = 60 MHz. In a slot the two sheets are natural
electrodes: 23 kV/cm is 58 V across 25 µm or 345 V across 150 µm. At that field the N = 0 and
N = 1 states are strongly mixed (d·E/h ≈ 35 GHz vs 2B ≈ 20.5 GHz), so the dressing picture must
be rebuilt in pendular states and in the simultaneous presence of 0.74 T. That is a defined theory
task, not a show-stopper (Aim 1, variant B).

**CaF constants** (Karman & Hutson 2018 SI Table I; Williams et al. 2018; Caldwell et al. 2020;
Fitch & Tarbutt 2021 [all R]): B₀ = 10.267 GHz, γ = 39.659 MHz, b_F = 122.556 MHz, c = 40.11 MHz,
μ = 3.07(7) D, g_S = 2.0023, g_l = −1.87(8) × 10⁻³, g_r = −5.0(2) × 10⁻⁵. N = 0 → 1 lines at
20 481.94 MHz (|1,0,0⟩ → |0,1,0⟩) and 20 553.4 MHz (stretched–stretched). At 0.74 T the electron
Zeeman energy (20.7 GHz) exceeds all hyperfine and spin–rotation splittings by >100×, so
(m_S, m_N, m_I) are good labels (Paschen–Back) and E1 transitions conserve m_S; the two m_I
components of the spin-flip line are ~120 MHz apart. Our trap state is N = 0, m_S = −1/2, upper
dressed state of both transitions (weak-field seeker in both). Tensor light shifts, which limit
tweezer-based shielding (Anderegg 2021: 10 MHz splitting at 1.8 mK), are absent because there is no
optical field at the trap.

**Available samples.** CaF: 5.4(7) µK in free space (Caldwell 2019 [R]); 20 µK in a 130 µK ODT
at 6 × 10⁸ cm⁻³ (Cheuk 2018 [R]); 1.3 × 10⁵ molecules at 3.6 × 10¹⁰ cm⁻³ with 64 µm radius in a
conveyor-belt MOT, 2.6 × 10⁴ in an ODT at 14 µK (Yu et al. 2025 [R]); tweezer depths 130–330 µK
with 80 µK molecules (Anderegg 2019 [R]); adiabatic cooling to 5 µK in a 26 µK tweezer with
η = U/k_BT > 5 (Burchesky 2021 [R]); Raman sideband cooling to n̄ ≈ 0.2 (Lu 2024, Bao 2023 [R]).
Transport: 46 cm in 50 ms at 48 % efficiency in a moving lattice (Bao 2022 [R]). SrF ODT at
3 × 10¹⁰ cm⁻³ (Jorapur 2023 [R]); YO blue MOT at 8.8 µK (Burau 2023 [R]). **Design consequence:**
a 100 µK trap depth with a ≥ 150 µm slot accepting a 60 µm-radius cloud is matched to today's
sources; a 25 µm slot is not.

### 3.2 Metasurfaces, slow waves and superconducting films

**TE on capacitive sheets.** Luukkonen et al. 2008 [R] (grid impedance of patch arrays;
transverse-resonance surface-wave condition): a capacitive sheet cancels the inductive evanescent
TE impedance iωμ₀/κ and supports TE surface waves; inductive sheets support TM. Our solver
reproduces this (test `test_inductive_sheet_has_no_te_mode`). Holloway & Kuester 2018 [R] and
Achouri & Caloz 2017 [R] give the generalized sheet transition conditions for extracting sheet
parameters from unit-cell simulations.

**High index is reached by capacitance, and resonant high index is lossy.** Shin, Shen & Fan
2009 [R]: non-resonant dense metal cubes give ε ≈ a/(a − b) but diamagnetism limits n to ≈ 3–4
in bulk. Choi et al. 2011 [S]: n = 38.6 at 0.3 THz with I-shaped patches. Singh, Singh & Zhang
2022 [R]: simulated 77 + 43i, measured 41.8 + 22i at 2 THz, i.e. Im n/Re n ≈ 0.5 at the record.
The slot geometry escapes the bulk diamagnetic limit because the index comes from a sheet reactance
and the evanescent decay, not from a bulk μ_eff, but any index obtained as a resonant residual
inherits resonant loss and tolerance (next point).

**The original thin-film kinetic-inductance design fails on four counts** (quantified from
Eom 2012, Malnou 2021, Klimovich 2023, Giachero 2024, Annunziata 2010, Frasca 2019/2023,
Samkharadze 2016, Niepce 2019, Müller 2021, Scarano 2024, Kim 2025, Jouanny 2024 [all R]):

1. *Tolerance.* X_s = 1.1 Ω/sq as the residual of two ~650 Ω reactances requires cell resonance
   scatter ≪ 0.1 %; the best reported high-L_k lumped-resonator uniformity is 0.22 % (Jouanny
   et al. 2024), so some cells would be inductive (TM-supporting) and some capacitive.
2. *Q at 4 K.* Mattis–Bardeen thermal quasiparticle loss at 20.7 GHz limits a thin film to
   Q ≈ 2 × 10² (T_c 9.5 K), 9 × 10² (13 K), 3 × 10³ (16 K) at 4 K; measured: Müller's 150 nm
   NbTiN falls to 1.5 % of its low-T Q by 13 K, Kim's 45 nm NbTiN CPW has Q_i = 3.6 × 10³ at
   1.8 K, Scarano measures losses 10× above Mattis–Bardeen at 1.7–6 K. Q ≥ 10⁵ is documented only
   below ~1 K and for ≥ 20 nm films or wide IDCs (Frasca 2023; Shearrow 2018; Barends 2010;
   Geerlings 2012). Even then the metasurface's effective X/R is only ~200 because X_eff is a 10⁻³
   residual of ωL.
3. *Depairing.* Measured depairing or critical current densities for thin NbN/NbTiN are
   0.4–1.5 × 10¹¹ A/m² (Annunziata 2010: 3.8 × 10¹⁰; Frasca 2019: 5.3 × 10¹⁰; Malnou 2021:
   1.2 × 10¹¹), falling 20–50 % at 4 K. A 1 kA/m sheet current in a 5 nm film is 2 × 10¹¹ A/m².
4. *Kerr nonlinearity.* L_k(I) = L_k0[1 + (I/I*)²] with I* = 3–40 mA for 1–13 µm wide, 20 nm
   strips; holding the Kerr shift below the 10⁻³ detuning that sets X_s allows ~I*/30 ≈ 15–30 µA
   per cell, i.e. K_s ≈ 1–2 A/m, three orders below what a 100 µK trap needs. KI-TWPAs confirm the
   scale (P_1dB = −63 to −51 dBm).

**What the film literature does support.** Field resilience: ≤ 50 nm NbTiN/NbN keep Q_i > 10⁴–10⁵
to 6 T in-plane (Samkharadze 2016; Kroll 2019; Yu 2021) but only at ≤ 2 K and with
B_c1,⊥ ≤ 6 µT, i.e. alignment better than 0.04° (Kim 2025). Dielectrics: a-Si:H tan δ_TLS⁰ =
7–12 × 10⁻⁶ (Defrance 2024 [R]), PECVD a-Si:H < 10⁻⁵ at high power (Buijtendorp 2022 [R]); AlOx
MIM capacitors tan δ ~10⁻⁴–10⁻³ (unsuitable). Nb bulk/thick film: measured Z_s = 0.0004 + 1.09i
Ω/sq at 270 GHz and 2.6 K (Scalari 2014 [R]), R_s/X_s ≈ 4 × 10⁻⁴. Spin resonances: g ≈ 2 and
g = 1.85 defect lines appear in field sweeps of NbTiN resonators (Kroll 2019; Bahr 2023); at
0.73 T a g = 2 line sits at 20.4 GHz, within Δ_B of the operating frequency by construction, since
the molecule's spin flip is also a g ≈ 2 resonance.

**Tools.** AWS Palace (docs read at v0.11–0.13 [R]) has a volumetric London-depth model but no
Mattis–Bardeen loss, no nonlinearity, no sheet-impedance model; Sonnet is used in the resonator
literature with a calibrated sheet reactance (Samkharadze; Frasca; Giachero); CST with a measured
surface impedance reproduced Scalari's Q and frequency. Resonator frequencies predicted within
0.3 % of cryogenic measurements with Palace (pyPalace, arXiv:2511.01220 [S]).

### 3.3 Superconducting chips, surfaces, strong fields, loading

**Atoms on superconducting chips are mature** (Nirrengarten 2006; Mukai 2007; Roux 2008;
Emmert 2009; Bernon 2013; Hattermann 2017; Kaiser 2022 [all R]): 4 K Nb/MgB₂ chips at
10⁻¹¹ mbar, trap lifetimes of hundreds of seconds, BECs at 50–85 µm, Ramsey T₂ = 20 s at 60 µm and
3 s at 14 µm. Nobody has placed atoms closer than ~14 µm to a superconducting film. CPW resonators
on these chips have Q ≈ 10⁴ at 4.2 K (Hattermann) and Q ≈ 2 300–3 000 at 19.5–20.5 GHz and
3.7–4.5 K (Kaiser 2022; Morgan & Hogan 2020; Walker 2020 [R]) with ~25 MHz/K frequency drift.
These 20 GHz third-harmonic resonators are the closest existing analogue of our guide.

**Surface effects at tens of microns.** Spin-flip suppression by superconductors is verified to
20–30 µm at MHz Larmor frequencies (Kasch 2010 [R]; theory Rekdal 2006, Nogues 2009 [R], z⁻⁴
scaling, vortex flux-flow costs ~10³ but still ≥10⁴ s at 20 µm); nothing is measured at 20 GHz
spin frequencies or at 0.7 T. Adsorbate and patch fields are the dominant observed effect:
0.1–40 V/cm with ~70 µm decay length (Kaiser 2022; Hattermann 2012; Thiele 2014/2015 [R]), gap
charges −24 µC/m² on NbTiN CPWs, growth to >5 V/cm from residual-gas adsorption unless cool-down
is temperature-managed (Thiele 2014). Electric Casimir–Polder is negligible at ≥10 µm
(André 2006 [R]); 4 K blackbody is benign for vibrational pumping (Fitch & Tarbutt 2021).
Meissner screening and flux conservation distort magnetic traps within one conductor width of the
film (Bernon; Kasch).

**Hybrid molecule–circuit proposals** (André 2006; Rabl 2006; Tordrup & Mølmer 2008; Schuster
2011 [all R]) assume electrostatic traps at ≤ 10 µm, Q ≥ 10⁶, mK temperatures and sweet-spot
biasing; none treats the microwave magnetic field, vortex noise, 4 K thermal photons
(n̄ = 3.5 at 20.7 GHz and 4 K; 0.6 at 1 K) or mW–W drive. The TU Wien Na-in-neon platform
(Kanagin 2025 [R]) reaches strong ensemble coupling and names polar molecules as a target, in a
solid matrix.

**Loading.** Best CaF sources: ~10⁴–10⁵ molecules at 14–50 µK and ≤ 3.6 × 10¹⁰ cm⁻³ in ~60 µm
clouds; lattice transport over 46 cm at 48 %; no molecular transport into a cryostat exists;
Rb tweezer transports over 35–44 mm into 4 K cryostats do (Bernon; Hattermann 2012).

### 3.4 Microwave and AC-field traps for molecules

**All microwave molecule traps to date are free-space Fabry–Pérot E1 traps.** DeMille, Glenn &
Petricka 2004 [R] proposed trapping strong-field-seeking ground-state molecules at the E-field
maximum of a 15 GHz confocal cavity (Q ≈ 10⁵, 2 kW klystron → 28 kV/cm; SrO depth 2.8 K; depth
≳ 1 K needs μ ≳ 4 D); they showed that *linear* polarisation produces multiphoton avoided
crossings |0,0⟩ → |J′,0⟩ that excite rotation when μE ≳ B, and chose circular polarisation to
remove them. Dunseith et al. 2015 [R] built the Imperial 14 GHz copper cavity: Q₀ = 30 000 at
293 K and 51 000 at 77 K, 39 kV/cm at 1.5 kW, 700 W coupled without breakdown, predicted 400 mK for
CaF. Wright, Wall & Tarbutt 2019 [R] trapped Li atoms in it at 610 W (E₀ ≈ 20–23 kV/cm, depth
200 µK, lifetime 1.76(12) s, 22 µK, 1.5 × 10⁸ cm⁻³) and state that the magnetic field "provides a
correction of less than 1.5 % to the trap potential". Molecules have never been trapped in a
microwave trap; no microwave trap uses the magnetic field; the 2020–2026 microwave literature on
molecules is entirely shielding and dressing. Sympathetic-cooling models exist for microwave traps
(Tokunaga et al. 2011 [R]: Li + LiH, no collisional loss, 100 mK → 200 µK in 10 s; Lim et al.
2015 [A]: CaF with Rb, 1 µK in 30 s) and transfer to our case; Avdeenkov 2009 [R] computed
collisions of ¹Σ molecules in a circularly polarised microwave trap. Switched AC electric traps
(van Veldhoven 2005; Bethlem 2006; Schnell 2007 [R]) are ≤ 5–10 mK deep, ≤ 20 mm³, and
collision-unstable, the competitor both microwave traps aim to supersede.

**Design consequences.** (i) Our Ω_E/Δ_E ≈ 0.16 and depth/B ≈ 10⁻⁵ put us far from DeMille's
multiphoton regime; the nearest linear-polarisation k-resonance (three photons to J = 2 at
6B, detuned by 3Δ_E minus centrifugal terms) gives an estimated shift below 1 kHz at our Ω_E, to be
confirmed in the Aim 1 Floquet model. (ii) Blue detuning (field-minimum, weak-field seeking) has
not been used in a molecule microwave trap; DeMille and Wright are red-detuned. (iii) The power
reduction from 610 W (cavity) to ~50 mW/mm (slot) comes from confinement (λ_g/n_eff scale instead
of λ³) and from the magnetic half of the force, and is bounded by the sheet-current ceiling, not by
Q.

### 3.5 AC Zeeman potentials and magnetic-field engineering

**Dressed potentials for atoms are a mature toolkit.** rf-dressed adiabatic potentials (Zobay &
Garraway 2001/2004; Colombe 2004; Schumm 2005; Perrin & Garraway 2017 review [R]) and microwave
near-field potentials on atom chips (Treutlein 2006; Böhi 2009 [R]) use Ω = g_F μ_B B₁/(2ħ),
V = Fħ√(δ² + Ω²), typical Ω/2π = 0.1–1 MHz with Landau–Zener loss setting the minimum Ω. Böhi
2009 already adds the microwave *electric* field as a state-independent term V_e = −(α₀/4)|E|² and
lists "electrodynamic traps for ultracold molecules" as an outlook. The AC Zeeman force was measured
by Fancher et al. 2018 [R via thesis; paper A] (⁸⁷Rb, 6.8 GHz, Ω/2π = 1.3 MHz at 100 µm from a chip
wire, force > 3 g, "very similar in strength to the DC Zeeman effect" at equal power) and at rf by
Rotunno et al. 2024 [R] (2.5 g for 14 mW at 8.4 MHz). AC Zeeman *traps* exist only at rf
(Rotunno thesis 2021: two-wire chip trap, 5 µK deep, 0.25 s; Miyahira & Aubin 2024: roughness
suppression ×4) with a microwave ACZ chip at design stage (Miyahira thesis 2026 [R]). Du et al.
2022 [R] give the far-detuned validity condition k_BT ≪ 0.21 ħ|δ| and predict roughness suppression
of 4 × 10⁵ at 6.8 GHz relative to DC traps.

**The one quantitative ACZ-versus-AC-Stark comparison for a guided wave** is Miyahira 2021/2026
[R]: a 50 Ω microstrip (quasi-TEM, n_eff ≈ 2.5) carrying two counter-propagating 12.5 W waves
gives Rb an ACZ lattice of 250 µK and an AC Stark lattice of 12 µK at 100 µm. That is the
near-field analogue of our slot: there B is set by current and E by voltage independently
(Schumm 2005: "the magnetic near-field part completely dominates"); in our guide the field *itself*
is magnetic-dominated by u_B/u_E = 2n_eff² − 1.

**Low-impedance circuit design states the principle.** Vacuum magnetic field per photon scales
as Z^{−1/2} (Eichler et al. 2017 [R], Z ≈ 8 Ω Nb resonators; Bienfait 2016 [R]; arXiv:2511.00857
[R]: b_mw ∝ L^{−1/2}, "L and C can be designed independently"). Two statements from the ESR/MRI
literature articulate why a homogeneous dielectric cannot do what the metasurface does: raising B
in a dielectric "is necessarily accompanied by an increase in emf (electric field) … due to
Faraday's law" (Hyde-group loop-gap work [R]), and "in the homogeneous medium the antinodes of the
magnetic field coincide with the nodes of the electric one" (Slobozhanyuk et al. 2016 [R], who
break it with a wire metasurface for MRI). Magnetic "hot spots" and magnetic Purcell enhancement
(Hein & Giessen 2013; Baranov et al. 2017 [R]) are the optical counterpart. Field-per-√W
benchmarks: chip wires 0.1–0.8 mT/√W at 100 µm; planar NV resonators 0.3–2.8 mT/√W; loop-gap
and dielectric resonators 2–4 mT/√W; our baseline slot gives 0.36 mT at 51 mW/mm over a 1 mm
width, i.e. ≈ 1.6 mT/√W, with the field extended over the whole slot rather than at a wire.

**No AC Zeeman potential for a molecule, and no theory of simultaneous E1 + M1 dressing with an
engineered E/B ratio, exists in the literature read** (searches exhausted without a hit).

### 3.6 Transverse spin of evanescent waves, chiral coupling, evanescent traps

**The field structure of the slot mode is textbook.** Bliokh, Bekshaev & Nori 2014 [R]
(Supplementary Eq. 2.5), Bliokh & Nori 2015 [R] (Eqs. 3.2–3.6) and Bliokh, Smirnova & Nori 2015
[R] give, for a TE evanescent wave, E linearly polarised, H with an in-phase component along the
decay normal of magnitude (k_z/k)|E| = n_eff|E|/c and a quadrature component along propagation of
magnitude √(n_eff² − 1)|E|/c; for TE "the entire transverse spin is magnetic" (S^e_y = 0,
S^m_y = Wκ/ωk_z). The spin sense flips when the propagation direction *or* the decay side is
reversed (Phys. Rep. §3.3.5), so in a symmetric slot the quadrature component vanishes at the
centre and reverses across it, which is why B₀ ∥ x makes only B_z drive the spin flip. The energy
ratio u_B/u_E = 2n_eff² − 1 follows from their field expressions but is not quoted; we present it
as a derivation (checked in `energy_ratio_evanescent`).

**Chiral quantum optics uses only the electric spin.** Petersen 2014; Mitsch 2014 (92 % vs 8 %
directional emission on opposite sides of a nanofibre); Le Kien & Rauschenbeutel 2014; Lodahl et
al. 2017 review [all R]: all direction- and side-dependence is handled by the choice of
quantisation axis, the same logic as our bias-field direction; Lodahl states the review is
restricted to S_E. **No experiment or proposal uses the magnetic transverse spin of a TE evanescent
wave to act on matter.**

**Evanescent and slot traps.** Blue-detuned evanescent mirrors and gravito-optical surface traps
hold atoms 0.9–4 µm from a dielectric (Hammes 2003; Rychtarik 2004 [R]); nanofibre traps at
200–230 nm with 12–140 ms lifetimes and vector light shifts cancelled by counter-propagating beams
(Vetsch 2010; Goban 2012; Lacroûte 2012 [R]); fictitious magnetic fields from the elliptical
evanescent field are cancelled by bias-field direction (Albrecht 2016; Le Kien 2013;
Schneeweiss 2014 [R]). The only two-surface slot trap is the double-nanobeam of Hung et al. 2013
[R] (250 nm gap, Casimir–Polder closing the trap). **No blue-detuned (dark) optical trap for
ground-state molecules was found in 2020–2026**; molecular "magic" traps are all two-contribution
cancellations (tensor vs Zeeman at a magic angle, Burchesky 2021; magic ellipticity, Park 2023;
rotationally magic wavelength, Gregory 2023 and Ruttley 2025; DC-field decoupling, Seeßelberg
2018 [all R/A]), the same structure as our electric–magnetic balance.

## 4. Design revision forced by the literature

| Item | First design (`DESIGN.md`, Nov 2026) | Revised baseline (this document) | Why |
|---|---|---|---|
| Sheet | resonant series-LC cells, 5–10 nm NbTiN meander + IDC, X_s = 1.1 Ω as 10⁻³ residual | **non-resonant Nb/a-Si:H/Nb overlapping-patch capacitor sheet**, X_s = 4.1 Ω, no resonance, Q = 1/tan δ ≈ 10⁵ at any T below T_c | tolerance (§3.2 item 1), Q at 4 K (item 2), depairing and Kerr (items 3–4) |
| n_eff | 190.9 = n* | **48 (a-Si:H, 50 nm)**; n* reachable with SrTiO₃ (74 nm) or bulk-Nb slow-wave structures | the 50 nm dielectric floor of a-Si:H caps the capacitance per cell |
| Balance | n_eff = n* and Δ_B = Δ_E | **Δ_B = Δ_E (n_eff/n*)²** (12.7 MHz for n_eff = 48) | balance is a detuning ratio, not an index condition |
| Slot | 25 µm | **150 µm** | accept a 60 µm-radius cloud; keep molecules ≥ 75 µm from surfaces (adsorbate fields, Meissner distortion, unverified near-field noise) |
| Power, depth | 1 W circulating → 1.28 mK | **51 mW/mm → 100 µK**, sheet current 1.4 kA/m against a 15 kA/m limit (500 nm Nb at 3 × 10¹⁰ A/m²) | depth is set by the sheet-current ceiling, not by available power |
| Loss | L_att 1.3 mm at Q = 10⁵ | **L_att 2.7 m** (tan δ = 10⁻⁵), dissipation 0.04 mW | non-resonant sheet: X/R = 1/tan δ instead of ~200 |
| Shielding | implied as a possible bonus | **not provided** by linear, Δ ≫ Ω dressing; density-limited lifetimes; shielding is Aim 1 | §3.1 |
| Temperature | ≤ 4 K | 4 K baseline, ≤ 1 K preferred for thermal photons (n̄ 3.5 → 0.6) and film loss | §3.2–3.3 |

**Platform table** (`python -m metatrap.design_space`, target depth 100 µK, 1 mm guide, standing
wave; `results/design_space.json`):

| Molecule | Platform | n_eff | X_s (Ω) | slot (µm) | pitch (µm) | B₀ (T) | Δ_B (MHz) | P (mW/mm) | E (V/cm) | B (mT) | J_s (A/m) / limit | depth (µK) | f_z (kHz) | L_att | P_diss (mW) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CaF | thin-film NbTiN KI cells | 190.9 | 1.11 | 25 | 15 | 0.733 | 200 | 7 × 10⁻⁷ | 0.1 | 0.001 | 18 / 18 | 0.0 | — | 1.3 mm | — |
| CaF | **Nb/a-Si:H/Nb patch sheet** | **48.1** | 4.09 | 150 | 60 | 0.739 | 12.7 | **51** | 22 | 0.36 | 1 359 / 15 000 | **100** | 0.26 | 2.7 m | 0.04 |
| CaF | Nb/SrTiO₃/Nb patch sheet | 190.9 | 1.11 | 25 | 15 | 0.733 | 200 | 59 | 38 | 2.4 | 5 368 / 15 000 | 100 | 1.8 | 2.5 mm | 33 |
| CaF | bulk Nb slow-wave (SRF-class) | 190.9 | 1.11 | 25 | 15 | 0.733 | 200 | 59 | 38 | 2.4 | 5 368 / 79 600 | 100 | 1.8 | 27 mm | 4.2 |
| BaF | Nb/a-Si:H/Nb patch sheet | 56.1 | 3.52 | 200 | 82 | 0.467 | 12.1 | 58 | 19 | 0.36 | 1 342 / 15 000 | 100 | 0.12 | 3.7 m | 0.03 |
| BaF | Nb/SrTiO₃/Nb patch sheet | 197.1 | 1.07 | 40 | 23 | 0.462 | 150 | 64 | 30 | 2.0 | 4 606 / 15 000 | 100 | 0.68 | 3.8 mm | 26 |
| OH | Nb/a-Si:H/Nb patch sheet (1.70 GHz) | 114.6 | 1.91 | 450 | 308 | 0.074 | 22 | 1 470 | 59 | 2.2 | 4 479 / 15 000 | 100 | 0.20 | 15 m | 0.19 |
| OH | bulk Nb slow-wave (1.70 GHz) | 133.2 | 1.58 | 450 | 265 | 0.074 | 30 | 1 130 | 46 | 2.0 | 4 707 / 79 600 | 100 | 0.19 | 0.68 m | 3.3 |

Reading of the table: the thin-film kinetic-inductance platform cannot trap at any useful depth;
the a-Si:H patch sheet reaches 100 µK with mW drive, negligible dissipation and metre-scale
attenuation length but at n_eff ≈ 50, so balance is obtained through the detuning ratio and the
magnetic potential is a 1:1 partner only because Δ_B is 16× smaller than Δ_E; the SrTiO₃ sheet and
the bulk-Nb structure reach n* but with mm–cm attenuation lengths and 4–30 mW of dissipation at
4 K; SrTiO₃ adds DC tunability (ε_r(E)) and a loss tangent that must be measured at 20 GHz and
4 K in our own films. OH at 1.7 GHz is a buildable low-frequency variant (large cells, PCB-scale
prototypes) if an OH source is available through a partner.

**Worked numbers for the baseline** (CaF, a-Si:H sheet): f_op = 20.734 GHz (200 MHz above the
N = 0 → 1 line); λ_g = 301 µm (E and B antinodes 75 µm apart); 1/κ = 48 µm; 60 µm pitch, 5 cells
per λ_g; E = 22 V/cm and B = 0.36 mT at the trap, c·B/E = 48; Ω_E/2π = 32 MHz, Ω_B/2π = 5.0 MHz;
Δ_E = 200 MHz, Δ_B = 12.7 MHz; U_E = U_B = 50 µK; depth 100 µK; f_z = 260 Hz; two-body lifetime
≥ 0.2 s at 10¹⁰ cm⁻³.

## 5. Specific aims

### Aim 1 — Theory: a molecule dressed on an E1 and an M1 transition by the same field

*Hypothesis.* The single-molecule potential of §2 survives the full CaF level structure at 0.74 T,
and the two-body physics in a combined electric–magnetic microwave field admits parameter regions
(detuning ratio, static field, auxiliary field) with loss below the universal rate.

*Approach.*
1. **Single-molecule Floquet Hamiltonian** of X²Σ⁺ CaF (N ≤ 3, S, I = 1/2, hyperfine constants of
   §3.1, Zeeman Hamiltonian of Caldwell 2020 including g_l, g_r) in a static B₀ ∥ x and a
   monochromatic field with E ∥ y, B_z in phase, B_x in quadrature with the slot-mode profile.
   Outputs: adiabatic potentials versus (x, z), non-adiabatic (Landau–Zener) loss at the level
   crossings that the m_I components and the B_x transverse-spin component introduce, differential
   shifts between hyperfine components, residual lattice when balanced, sensitivity to B₀ and
   frequency noise. Check against the two-level model in `potentials.py`.
2. **Two-body coupled-channel calculations** (long-range dipole–dipole plus spin couplings, as in
   Karman & Hutson 2018/2019 and Mukherjee 2023) with the microwave *magnetic* coupling included,
   for (a) the baseline linear dressing, Δ_E ≫ Ω; (b) Ω ≳ Δ; (c) a static field of 10–25 kV/cm
   across the slot (variant B, after Mukherjee 2023 and Ho 2026), with the electrodes being the
   sheets themselves; (d) an auxiliary circularly polarised field from an external antenna or a
   second guided mode. Deliver β_in(Δ_E, Δ_B, Ω, B₀, E_dc) maps and the best achievable
   elastic-to-inelastic ratio.
3. **Decoherence budget** for a rotational superposition in the trap: magnetic near-field noise at
   20.7 GHz from a superconducting sheet with vortices (extend Rekdal 2006 / Nogues 2009 to GHz and
   0.74 T), thermal photons at 4 K and 1 K, adsorbate-field Stark shifts (0.1–40 V/cm scale,
   70 µm decay), Johnson noise of any normal-metal layers.

*Deliverables.* A paper on balanced E1/M1 microwave dressing and its collisional physics; the
loss maps that fix the operating point for Aim 3; the static-field variant if it shields.
*Success criterion.* A trap configuration with predicted β_in ≤ 10⁻¹¹ cm³/s or a documented
proof that none exists for linear dressing, in which case the thrust proceeds as a
low-density trap and the shielding field is supplied externally.

### Aim 2 — Device: a non-resonant superconducting capacitive metasurface slot guide

*Hypothesis.* Two Nb/a-Si:H/Nb overlapping-patch sheets separated by 150 µm guide a TE mode with
n_eff ≥ 30, attenuation length ≥ 0.1 m and sheet-current capacity ≥ 2 kA/m at 4 K and 0.74 T
in-plane; SrTiO₃ or bulk-Nb variants reach n_eff ≈ 190.

*Approach.*
1. **Full-wave unit cell** (Palace with the London model for the Nb; Sonnet/CST with a sheet
   reactance) to replace the parallel-plate estimate C_sq = ε₀ε_r a²/(4d); extract Z_s(f) by the
   GSTC retrieval of Holloway & Kuester; include fringing, the finite patch overlap, interlayer
   vias, and the magnetic response of the Nb patches. Target agreement of n_eff within 5 %.
2. **Benchtop analogue** (room temperature, 2–6 GHz, copper patches on low-loss laminate, slot of a
   few mm): measure the TE surface-wave dispersion with a VNA and near-field E and H probes, confirm
   c·B/E = n_eff at the slot centre, the λ_g/4 offset of E and B antinodes, and the transverse spin
   of B_x. This validates the mode physics at zero cost in cryogenics and is the first data for a
   proposal figure. (Precedent at n_eff ≈ 2.5: Shanmugadas 2022 [R] measured the E and B standing
   waves of a 6.8 GHz microstrip 90° out of phase, electric nodes at magnetic antinodes.)
3. **Cryogenic chips.** Fabricate Nb (500 nm)/a-Si:H (50–100 nm)/Nb (500 nm) patch sheets on
   sapphire at an NQNI or foundry site (SQUILL via the LPS Qubit Collaboratory; nano@stanford NbTiN
   recipe exists; Nb sputtering is standard everywhere). Measure at 4 K and at ≤ 1 K: (i) a-Si:H
   loss tangent at 20 GHz in MIM test resonators; (ii) dispersion and attenuation of the slot mode
   with a two-port VNA through tapered feeds; (iii) power handling to the sheet-current ceiling
   (watch for quasiparticle heating); (iv) the same in an in-plane field up to 0.8 T with alignment
   better than 0.04°, recording spin-resonance absorption at g ≈ 2 and g = 1.85 and its saturation
   with drive power; (v) cell-to-cell scatter of X_s from near-field scans (resonant designs needed
   10⁻³; the non-resonant design needs only ~10⁻²).
4. **Stretch:** SrTiO₃ (ε_r ~ 10³ at 4 K) patch sheets with DC bias tuning of n_eff, and a
   micromachined bulk-Nb slow-wave slot (corrugated or re-entrant cells, SRF-class surface fields
   up to 100 mT) for n_eff = n* with cm-scale attenuation length.

*Deliverables.* Measured n_eff(f), L_att, J_s,max at 4 K and ≤ 1 K with and without 0.74 T; a
validated sheet-impedance design flow; a device paper.
*Success criterion.* n_eff ≥ 30 with L_att ≥ 10 cm and J_s ≥ 2 kA/m at 4 K in 0.74 T.

### Aim 3 — Demonstration: CaF spectroscopy and trapping in the guide

*Hypothesis.* CaF delivered into the slot by optical transport shows the predicted combined AC
Stark + AC Zeeman shifts, and a 100 µK trap holds molecules for a time limited by vacuum and
two-body loss.

*Approach* (with a cold-molecule partner; §8).
1. **Spectroscopy first.** Deliver a 14–50 µK CaF cloud (conveyor MOT → ODT → moving lattice,
   46 cm at 48 % efficiency demonstrated) into a room-temperature or 4 K slot; measure the dressed
   N = 0 → 1 and spin-flip shifts versus guided power and B₀, verifying Ω_B/Ω_E = n_eff/n* and the
   balance condition. This is the first observation of an AC Zeeman shift on a molecule and of the
   E/B ratio of a slow wave acting on a particle.
2. **Trapping.** Load the standing-wave slot trap at 100 µK depth; measure lifetime versus density
   (two-body β_in), heating rate, trap frequencies (parametric excitation), and the lattice contrast
   versus Δ_B/Δ_E (lattice on/off switch).
3. **Surface physics.** Measure adsorbate-field build-up (Stark shift of the rotational line
   versus z and time), compensation by sheet bias, and spin-flip/heating rates versus distance in
   the 150 µm slot, filling the gap below 20 µm later with a narrower slot.

*Deliverables.* AC Zeeman shift of a molecule; balanced trap; lattice switch; surface-noise data at
20 GHz.
*Success criterion.* Trapped CaF with lifetime ≥ 100 ms at 10⁹–10¹⁰ cm⁻³ and a measured
lattice contrast that follows (n_eff/n*)²(Δ_E/Δ_B).

## 6. Risk register

| # | Risk | Evidence | Likelihood / impact | Mitigation |
|---|---|---|---|---|
| 1 | No collisional shielding with linear dressing; density-limited lifetime | §3.1 | certain / medium | operate at ≤ 10¹⁰ cm⁻³; Aim 1 variants B–D; external σ⁺ field |
| 2 | g = 2 defect ESR in the sheets coincides with the drive | Kroll 2019; Bahr 2023 | high / medium | mW drive saturates defect spins; measure loss vs power and field; minimise interface area; a-Si:H spin density as a film-selection criterion |
| 3 | a-Si:H tan δ at 20 GHz and 4 K worse than 10⁻⁵ | measured 7–12 × 10⁻⁶ at ≤ 7 GHz and mK | medium / low | L_att scales as 1/tan δ; even 10⁻⁴ gives 27 cm |
| 4 | Vortex entry from field misalignment, flux creep, avalanches | B_c1,⊥ ≤ 6 µT; Nulens 2023; Dikovsky 2009 | high / medium | in-plane alignment < 0.04° with a vector coil; field applied above T_c then cooled (zero-field-cooled sheets); narrow patch edges; operate at ≤ 1 K where creep is slower, avalanches avoided by warming through T_c/2 |
| 5 | Adsorbate and patch fields (0.1–40 V/cm) shift and dephase | Kaiser 2022; Thiele 2014/15 | high / medium | 150 µm slot; temperature-managed cool-down; sheet bias compensation; the a-Si:H layer is buried under Nb, exposed surface is Nb |
| 6 | Unverified GHz magnetic near-field noise from superconductor at 75 µm | theory only to MHz | medium / high | measure heating and spin-flip rates in Aim 3.3; keep ≥ 75 µm; ≤ 1 K operation |
| 7 | Sheet-current ceiling lower than 3 × 10¹⁰ A/m² × 500 nm (edges, field) | Annunziata; Kim 2025 | medium / medium | measured in Aim 2.3(iii); depth scales linearly with J_s²; 10× margin to 1 mK not needed for a first demonstration |
| 8 | Loading efficiency into a 150 µm slot from a 60 µm cloud | Bao 2022 (48 %) | medium / medium | adiabatic slot taper; load from a lattice-transported cloud; accept 10 % |
| 9 | n_eff limited to ~50 with a-Si:H; n* not reached | design_space.py | certain / low | balance via detuning ratio is exact at any n_eff; SrTiO₃ and bulk-Nb stretch |
| 10 | Thermal photons (n̄ = 3.5 at 4 K) and ~25 MHz/K frequency drift of Nb structures | Morgan 2020 | medium / low | non-resonant sheet has no resonance to drift; ≤ 1 K preferred; frequency-lock the drive to the molecular line, not to the device |
| 11 | Microwave heating of the 4 K stage | 0.04 mW (a-Si:H) to 33 mW (SrTiO₃) | low / low | within pulse-tube budgets; SrTiO₃ only at ≥ 1 K stages |
| 12 | Far-detuned two-level picture marginal on the magnetic side: Δ_B = 12.7 MHz gives k_BT ≪ 0.21 ħΔ_B = 128 µK (Du 2022), and Ω_B/Δ_B = 0.4 | §3.5 | medium / low | the model uses the exact dressed shift; load at ≤ 20 µK; raise Δ_B and B at larger n_eff; Landau–Zener loss computed in Aim 1.1 |
| 13 | Multiphoton rotational excitation with linear polarisation (DeMille 2004) | §3.4 | low / low | Ω_E/Δ_E = 0.16, depth/B ~ 10⁻⁵; three-photon J = 2 shift estimated < 1 kHz; verified in Aim 1.1 |

## 7. Milestones (36 months, 3 phases)

| Month | Milestone | Aim |
|---|---|---|
| 0–3 | Floquet single-molecule model; benchtop PCB slot measured (n_eff, c·B/E, antinode offset) | 1.1, 2.2 |
| 3–6 | Palace/Sonnet unit cell validated against benchtop; first chip layout | 2.1 |
| 6–12 | Nb/a-Si:H/Nb sheets fabricated; 4 K tan δ and dispersion measured | 2.3 |
| 9–15 | Two-body calculations with microwave B field; shielding variants ranked | 1.2 |
| 12–18 | Field (0.8 T) and power-handling measurements; ESR loss characterised | 2.3 |
| 15–21 | Decoherence budget paper; SrTiO₃ or bulk-Nb test structure | 1.3, 2.4 |
| 18–24 | Slot installed at partner's CaF machine; transport into slot; AC Zeeman shift observed | 3.1 |
| 24–30 | Trapping, lifetime vs density, lattice switch | 3.2 |
| 30–36 | Surface-noise measurements; proposal for shielded, dense phase | 3.3 |

## 8. Team, facilities and budget outline

*Roles.* PI (device and microwave); theory collaborator (molecular collisions, Floquet); cold-molecule
partner hosting the CaF apparatus (regional candidates identified by the funding survey: DeMille at
JHU, Norrgard at NIST Gaithersburg; national CaF groups Doyle, Ye, Tarbutt); superconducting
device collaborator (Anlage at UMD for superconducting metamaterials; LPS Qubit Collaboratory /
SQUILL for fabrication); students and a postdoc.

*Facilities needed in-house.* 4 K closed-cycle optical cryostat with a vector magnet to 1 T
(benchmark ~$135 K for a turnkey system, plus magnet); 26.5 GHz two-port VNA ($47–61 K list);
near-field probe station; a 1 K stage (adsorption pump or ³He) as an upgrade; fabrication through
a foundry.

*Budget scale.* Phase 1 (theory + benchtop + first chips): $150–250 K/yr; Phase 2 (cryogenic
device programme): add equipment ~$250 K; Phase 3 (molecules at partner): travel, slot hardware,
partner subaward. MRI-scale instrumentation request $300–500 K for cryostat, magnet and VNA.

## 9. Funding calendar (verify every date on the primary page before relying on it)

| Programme | Fit | Status (2 Dec 2026) |
|---|---|---|
| NSF MRI, NSF 27-500 | cryostat + magnet + VNA; $100 K–$4 M; no institutional cap | window **4–29 Jan 2027** |
| NSF ECCS EPMQD / CCSS, NSF 26-514 | Aim 2 device programme | accepted anytime; send one-page summary to eccs-epmqd@nsf.gov first |
| NSF PHY AMO-E, NSF 26-523 | Aims 1 and 3 | accepted anytime; next target date Nov 2027; contact AMO-E@nsf.gov |
| LPS Qubit Collaboratory Incubator, W911NF-21-S-0009-3 | ≤ $500 K/yr, 1–3 yr, LPS collaboration, SQUILL fabrication | rolling to **30 Apr 2027** |
| AFOSR FA9550-26-S-0001 (A.3.b AMO, A.3.c EM, A.3.f QIS) | white paper | open until superseded |
| ONR Long Range BAA N0001425SB001 (Codes 311/312) | full proposals | to 31 Dec 2026; successor expected |
| DOE SC open call DE-FOA-0003665 | QIS topics | to 30 Sep 2027 |
| ExpandQISE (24-523), HBCU-EiR (23-598), DoD HBCU/MI FY2028 | institutional eligibility dependent | no FY27 ExpandQISE round yet; watch mid-2027 |

## 10. Open questions to settle before submission

1. Does the two-body loss in the combined E–B dressed state differ from the linear-E-only case
   (Aim 1.2a)? If the magnetic dressing closes the "hole" at θ = 0, the thrust's headline changes.
2. Measured a-Si:H tan δ and spin density at 20 GHz, 4 K, in our own films (Aim 2.3(i)).
3. Molecule delivery: can a moving lattice be focused into a 150 µm slot at a 4 K chip, or is the
   first demonstration done with a room-temperature copper slot (n_eff ≈ 10–20, same physics,
   higher loss) at the partner's machine?
4. Choice of the first molecule: CaF (best sources, n* = 191) versus OH at 1.7 GHz (cm-scale
   cells, no cryogenic film requirement for a first test, but no laser-cooled OH source).

## 11. Bibliography

Grouped by strand; evidence tag after each entry. Full BibTeX in `references.bib`.

### 11.1 Microwave shielding, dressed molecules, CaF physics

- T. Karman, J. M. Hutson, "Microwave shielding of ultracold polar molecules", Phys. Rev. Lett. 121, 163401 (2018); arXiv:1806.03608. [R]
- L. Lassablière, G. Quéméner, "Controlling the scattering length of ultracold dipolar molecules", Phys. Rev. Lett. 121, 163402 (2018); arXiv:1806.09995. [R]
- T. Karman, J. M. Hutson, "Microwave shielding of ultracold polar molecules with imperfectly circular polarization", Phys. Rev. A 100, 052704 (2019); arXiv:1908.01759. [R]
- T. Karman, Z. Z. Yan, M. Zwierlein, "Resonant and first-order dipolar interactions between ultracold molecules in static and microwave electric fields", Phys. Rev. A 105, 013321 (2022); arXiv:2106.01610. [R; journal ref U]
- Z. Z. Yan et al., "Resonant dipolar collisions of ultracold molecules induced by microwave dressing", Phys. Rev. Lett. 125, 063401 (2020); arXiv:2003.02830. [R]
- L. Anderegg et al., "Observation of microwave shielding of ultracold molecules", Science 373, 779 (2021); arXiv:2102.04365. [R]
- A. Schindewolf et al., "Evaporation of microwave-shielded polar molecules to quantum degeneracy", Nature 607, 677 (2022); arXiv:2201.05143. [R]
- N. Bigagli et al., "Collisionally stable gas of bosonic dipolar ground-state molecules", Nature Phys. 19, 1579 (2023); arXiv:2303.16845. [R]
- N. Bigagli et al., "Observation of Bose–Einstein condensation of dipolar molecules", Nature 631, 289 (2024); arXiv:2312.10965. [R]
- J. Lin et al., "Microwave shielding of bosonic NaRb molecules", Phys. Rev. X 13, 031032 (2023); arXiv:2304.08312. [R]
- X.-Y. Chen et al., "Field-linked resonances of polar molecules", Nature 614, 59 (2023); arXiv:2210.13324. [R]
- X.-Y. Chen et al., "Ultracold field-linked tetratomic molecules", Nature 626, 283 (2024); arXiv:2306.00962. [R]
- F. Deng et al., "Effective potential and superfluidity of microwave-shielded polar molecules", Phys. Rev. Lett. 130, 183001 (2023); arXiv:2210.13253. [R]
- B. Mukherjee, M. D. Frye, C. R. Le Sueur, M. R. Tarbutt, J. M. Hutson, "Shielding collisions of ultracold CaF molecules with static electric fields", Phys. Rev. Research 5, 033097 (2023); arXiv:2305.07600. [R]
- T. Ho, A. Dutta, B. Mukherjee, J. M. Hutson, M. R. Tarbutt, "Combined static-field and microwave shielding of CaF", Phys. Rev. Research 8, 023087 (2026); arXiv:2602.03225. [R; title paraphrased]
- T. Karman, S. Will, Z. Z. Yan, "Low-entropy arrays of microwave-shielded molecules prepared by interaction blockade", arXiv:2603.00400 (2026); Phys. Rev. Lett. 137, 113402 [S]. [R]
- H. J. Williams et al., "Magnetic trapping and coherent control of laser-cooled molecules", Phys. Rev. Lett. 120, 163201 (2018); arXiv:1711.07355. [R]
- L. Caldwell et al., "Deep laser cooling and efficient magnetic compression of molecules", Phys. Rev. Lett. 123, 033202 (2019); arXiv:1812.07926. [R]
- L. Caldwell et al., "Long rotational coherence times of molecules in a magnetic trap", Phys. Rev. Lett. 124, 063001 (2020); arXiv:1908.11839. [R]
- L. Caldwell, M. R. Tarbutt, "Enhancing dipolar interactions between molecules using state-dependent optical tweezer traps", Phys. Rev. Research 3, 013291 (2021); arXiv:2012.10346. [R]
- J. A. Blackmore et al., "Ultracold molecules for quantum simulation: rotational coherences in CaF and RbCs", Quantum Sci. Technol. 4, 014010 (2018); arXiv:1804.02372. [R]
- N. J. Fitch, M. R. Tarbutt, "Laser-cooled molecules", Adv. At. Mol. Opt. Phys. 70, 157 (2021); arXiv:2103.00968. [R]
- L. W. Cheuk et al., "Λ-enhanced imaging of molecules in an optical trap", Phys. Rev. Lett. 121, 083201 (2018); arXiv:1807.00740. [R]
- L. Anderegg et al., "Laser cooling of optically trapped molecules", Nature Phys. 14, 890 (2018); arXiv:1803.04571. [R]
- L. Anderegg et al., "An optical tweezer array of ultracold molecules", Science 365, 1156 (2019); arXiv:1902.00497. [R]
- S. Burchesky et al., "Rotational coherence times of polar molecules in optical tweezers", Phys. Rev. Lett. 127, 123202 (2021); arXiv:2105.15199. [R]
- Y. Bao et al., "Dipolar spin-exchange and entanglement between molecules in an optical tweezer array", Science 382, 1138 (2023); arXiv:2211.09780. [R]
- C. M. Holland, Y. Lu, L. W. Cheuk, "On-demand entanglement of molecules in a reconfigurable optical tweezer array", Science 382, 1143 (2023); arXiv:2210.06309. [R]
- Y. Lu et al., "Raman sideband cooling of molecules in an optical tweezer array", Nature Phys. 20, 389 (2024); arXiv:2306.02455. [R]
- Y. Bao et al., "Raman sideband cooling of molecules in an optical tweezer array to the 3-D motional ground state", arXiv:2309.08706 (2023). [R]
- Y. Bao et al., "Fast optical transport of ultracold molecules over long distances", New J. Phys. 24, 093028 (2022); arXiv:2205.06334. [R]
- S. Yu et al., "A conveyor-belt magneto-optical trap of CaF", Phys. Rev. Lett. 134, 173401 (2025); arXiv:2409.15262. [R]
- V. Jorapur et al., "High density loading and collisional loss of laser-cooled molecules in an optical trap", arXiv:2307.05347 (2023). [R]
- J. J. Burau et al., "Blue-detuned magneto-optical trap of molecules", Phys. Rev. Lett. 130, 193401 (2023); arXiv:2212.07472. [R]
- C. Hallas et al., "High compression blue-detuned magneto-optical trap of polyatomic molecules", arXiv:2404.03636 (2024). [R]
- N. R. Hutzler, H.-I. Lu, J. M. Doyle, "The buffer gas beam", Chem. Rev. 112, 4803 (2012); arXiv:1111.2841. [R]
- S. C. Wright et al., "Cryogenic buffer gas beams of AlF, CaF, MgF, YbF, Al, Ca, Yb and NO – a comparison", Mol. Phys. 121, e2146541 (2023); arXiv:2209.06564. [A]

### 11.2 Microwave and AC traps for molecules

- D. DeMille, D. R. Glenn, J. Petricka, "Microwave traps for cold polar molecules", Eur. Phys. J. D 31, 375 (2004); arXiv:physics/0407038. [R]
- D. P. Dunseith, S. Truppe, R. J. Hendricks, B. E. Sauer, E. A. Hinds, M. R. Tarbutt, "A high quality, efficiently coupled microwave cavity for trapping cold molecules", J. Phys. B 48, 045001 (2015). [R]
- S. C. Wright, T. E. Wall, M. R. Tarbutt, "Microwave trap for atoms and molecules", Phys. Rev. Research 1, 033035 (2019); arXiv:1906.05380. [R]
- S. C. Wright, PhD thesis, Imperial College London (2019), Spiral 10044/1/79760. [A]
- J. van Veldhoven, H. L. Bethlem, G. Meijer, "ac electric trap for ground-state molecules", Phys. Rev. Lett. 94, 083001 (2005); arXiv:physics/0501092. [R]
- H. L. Bethlem, J. van Veldhoven, M. Schnell, G. Meijer, "Trapping polar molecules in an ac trap", Phys. Rev. A 74, 063403 (2006). [R]
- M. Schnell et al., "Microstructured switchable mirror / linear AC trap for polar molecules", J. Phys. Chem. A 111, 7411 (2007). [R; title U]
- S. Schlunk et al., "Trapping of Rb atoms by ac electric fields", Phys. Rev. Lett. 98, 223002 (2007); arXiv:physics/0702119. [R]
- T. Rieger et al., "Trapping of neutral rubidium with a macroscopic three-phase electric trap", Phys. Rev. Lett. 99, 063001 (2007); arXiv:0707.1703. [A]
- S. K. Tokunaga, W. Skomorowski, P. S. Żuchowski, R. Moszynski, J. M. Hutson, E. A. Hinds, M. R. Tarbutt, "Prospects for sympathetic cooling of molecules in electrostatic, ac and microwave traps", Eur. Phys. J. D 65, 141 (2011); arXiv:1012.5029. [R]
- J. Lim, M. D. Frye, J. M. Hutson, M. R. Tarbutt, "Modeling sympathetic cooling of molecules by ultracold atoms", Phys. Rev. A 92, 053419 (2015); arXiv:1508.03987. [A]
- A. V. Avdeenkov, "Ultracold polar molecules in a microwave trap: collisions", arXiv:0903.3202 (2009). [R; title paraphrased]
- H. Odashima, S. Merz, K. Enomoto, M. Schnell, G. Meijer, "Microwave lens for polar molecules", Phys. Rev. Lett. 104, 253001 (2010); arXiv:1006.3323. [A]
- F. Orellana-Paillaleo, D. Vera, E. Solano, "Optical magnetic-dipole trapping of Er and Dy: hybrid E1 + M1 tweezers and lattices", arXiv:2611.14607 (10 Nov 2026). [R; title paraphrased]

### 11.3 AC Zeeman potentials and magnetic-field engineering

- O. Zobay, B. M. Garraway, "Two-dimensional atom trapping in field-induced adiabatic potentials", Phys. Rev. Lett. 86, 1195 (2001). [S]
- O. Zobay, B. M. Garraway, "Atom trapping and two-dimensional Bose–Einstein condensates in field-induced adiabatic potentials", Phys. Rev. A 69, 023605 (2004); arXiv:cond-mat/0306189. [R]
- Y. Colombe et al., "Ultracold atoms confined in rf-induced two-dimensional trapping potentials", Europhys. Lett. 67, 593 (2004); arXiv:quant-ph/0403006. [R]
- T. Schumm et al., "Matter-wave interferometry in a double well on an atom chip", Nature Phys. 1, 57 (2005); arXiv:quant-ph/0507047. [R]
- H. Perrin, B. M. Garraway, "Trapping atoms with radio-frequency adiabatic potentials", Adv. At. Mol. Opt. Phys. 66, 181 (2017); arXiv:1706.08063. [R]
- P. Treutlein, T. W. Hänsch, J. Reichel, A. Negretti, M. A. Cirone, T. Calarco, "Microwave potentials and optimal control for robust quantum gates on an atom chip", Phys. Rev. A 74, 022312 (2006); arXiv:quant-ph/0606082 and arXiv:quant-ph/0605163. [R]
- P. Böhi et al., "Coherent manipulation of Bose–Einstein condensates with state-dependent microwave potentials on an atom chip", Nature Phys. 5, 592 (2009); arXiv:0904.4837. [R]
- C. T. Fancher, A. J. Pyle, A. P. Rotunno, S. Aubin, "Microwave ac Zeeman force for ultracold atoms", Phys. Rev. A 97, 043430 (2018). [A; C. T. Fancher PhD thesis, W&M 2016, R]
- S. Du, A. R. Ziltz, W. Miyahira, S. Aubin, "Suppression of potential roughness in atom-chip ac Zeeman traps", Phys. Rev. A 105, 053127 (2022). [R]
- A. P. Rotunno, W. Miyahira, S. Du, S. Aubin, "Radio-frequency ac Zeeman force for ultracold atoms", Phys. Rev. A 110, 063321 (2024). [R]
- A. P. Rotunno, PhD thesis, "Radiofrequency AC Zeeman trapping for neutral atoms", William & Mary (2021). [A]
- W. Miyahira, A. P. Rotunno, S. Du, S. Aubin, "Microwave atom chip design", Atoms 9, 54 (2021). [R]
- W. Miyahira, S. Aubin, "Potential roughness suppression in a RF AC Zeeman atom chip trap", Proc. SPIE 12912, 129120X (2024). [R]
- W. Miyahira, PhD thesis, William & Mary (2026). [A]
- S. Shanmugadas, B.Sc. thesis, William & Mary (2022): microwave standing wave on a microstrip, E and B 90° out of phase. [R]
- R. J. C. Spreeuw et al., "Demonstration of neutral atom trapping with microwaves", Phys. Rev. Lett. 72, 3162 (1994). [S]
- W. Froncisz, J. S. Hyde, "The loop-gap resonator: a new microwave lumped circuit ESR sample structure", J. Magn. Reson. 47, 515 (1982). [S]
- Hyde group, "Rutile dielectric loop-gap resonator for X-band EPR spectroscopy of small aqueous samples", PMC6948142. [R; journal U]
- N. Aslam et al., "Single spin optically detected magnetic resonance with E-band microwave resonators", Rev. Sci. Instrum. 86, 064704 (2015); arXiv:1503.04134. [R]
- A. Savitsky, J. Zhang, D. Suter, "Variable bandwidth, high efficiency microwave resonator for control of spin-qubits in nitrogen-vacancy centers", Rev. Sci. Instrum. (2023); arXiv:2301.03911. [R]
- K. Sasaki et al., "Broadband, large-area microwave antenna for optically detected magnetic resonance of nitrogen-vacancy centers in diamond", Rev. Sci. Instrum. 87, 053904 (2016); arXiv:1605.04627. [R]
- S. M. Hein, H. Giessen, "Tailoring magnetic dipole emission with plasmonic split-ring resonators", Phys. Rev. Lett. 111, 026803 (2013). [R]
- D. G. Baranov, R. S. Savelev, S. V. Li, A. E. Krasnok, A. Alù, "Modifying magnetic dipole spontaneous emission with nanophotonic structures", Laser Photonics Rev. 11, 1600268 (2017); arXiv:1610.02001. [R]
- A. Bienfait et al., "Reaching the quantum limit of sensitivity in electron spin resonance", Nature Nanotechnol. 11, 253 (2016); arXiv:1507.06831. [R]
- C. Eichler, A. J. Sigillito, S. A. Lyon, J. R. Petta, "Electron spin resonance at the level of 10⁴ spins using low impedance superconducting resonators", Phys. Rev. Lett. 118, 037701 (2017); arXiv:1608.05130. [R]
- D. I. Schuster et al., "High-cooperativity coupling of electron-spin ensembles to superconducting cavities", Phys. Rev. Lett. 105, 140501 (2010); arXiv:1006.0242. [R]
- "Optimizing magnetic coupling in lumped element superconducting resonators for molecular spin qubits", arXiv:2511.00857 (2025). [R]
- A. P. Slobozhanyuk et al., "Enhancement of magnetic resonance imaging with metasurfaces", Adv. Mater. 28, 1832 (2016); arXiv:1507.01411. [R]
- L. Tesi et al., "Plasmonic metasurface resonators to enhance terahertz magnetic fields for high-frequency electron paramagnetic resonance", Small Methods 5, 2100376 (2021) and 2024 follow-up (PMC11222506). [R]

### 11.4 Transverse spin, chiral coupling, evanescent traps, magic traps

- K. Y. Bliokh, A. Y. Bekshaev, F. Nori, "Extraordinary momentum and spin in evanescent waves", Nature Commun. 5, 3300 (2014); arXiv:1308.0547. [R]
- K. Y. Bliokh, F. Nori, "Transverse and longitudinal angular momenta of light", Phys. Rep. 592, 1 (2015); arXiv:1504.03113. [R]
- K. Y. Bliokh, D. Smirnova, F. Nori, "Quantum spin Hall effect of light", Science 348, 1448 (2015); arXiv:1502.03319. [R]
- A. Aiello, P. Banzer, M. Neugebauer, G. Leuchs, "From transverse angular momentum to photonic wheels", Nature Photon. 9, 789 (2015). [U]
- J. Petersen, J. Volz, A. Rauschenbeutel, "Chiral nanophotonic waveguide interface based on spin-orbit interaction of light", Science 346, 67 (2014); arXiv:1406.2184. [R]
- R. Mitsch, C. Sayrin, B. Albrecht, P. Schneeweiss, A. Rauschenbeutel, "Quantum state-controlled directional spontaneous emission of photons into a nanophotonic waveguide", Nature Commun. 5, 5713 (2014); arXiv:1406.0896. [R]
- F. Le Kien, A. Rauschenbeutel, "Anisotropy in scattering of light from an atom into the guided modes of a nanofiber", Phys. Rev. A 90, 023805 (2014); arXiv:1406.0108. [R]
- P. Lodahl et al., "Chiral quantum optics", Nature 541, 473 (2017); arXiv:1608.00446. [R]
- B. Albrecht et al., "Fictitious magnetic-field gradients in optical microtraps as an experimental tool for interrogating and manipulating cold atoms", Phys. Rev. A 94, 061401(R) (2016); arXiv:1608.02517. [R]
- F. Le Kien, P. Schneeweiss, A. Rauschenbeutel, Eur. Phys. J. D 67, 92 (2013); arXiv:1211.2673; Phys. Rev. A 88, 033840 (2013); arXiv:1306.5605; P. Schneeweiss, F. Le Kien, A. Rauschenbeutel, New J. Phys. 16, 013014 (2014); arXiv:1308.4602. [R]
- M. Hammes, D. Rychtarik, B. Engeser, H.-C. Nägerl, R. Grimm, "Evanescent-wave trapping and evaporative cooling of an atomic gas at the crossover to two dimensions", Phys. Rev. Lett. 90, 173001 (2003); arXiv:physics/0208065. [R]
- D. Rychtarik, B. Engeser, H.-C. Nägerl, R. Grimm, "Two-dimensional Bose–Einstein condensate in an optical surface trap", Phys. Rev. Lett. 92, 173003 (2004); arXiv:cond-mat/0309536. [R]
- E. Vetsch et al., "Optical interface created by laser-cooled atoms trapped in the evanescent field surrounding an optical nanofiber", Phys. Rev. Lett. 104, 203603 (2010); arXiv:0912.1179. [R]
- A. Goban et al., "Demonstration of a state-insensitive, compensated nanofiber trap", Phys. Rev. Lett. 109, 033603 (2012); arXiv:1203.5108. [R]
- C. Lacroûte et al., "A state-insensitive, compensated nanofiber trap", New J. Phys. 14, 023056 (2012); arXiv:1110.5372. [R]
- C.-L. Hung, S. M. Meenehan, D. E. Chang, O. Painter, H. J. Kimble, "Trapped atoms in one-dimensional photonic crystals", New J. Phys. 15, 083026 (2013); arXiv:1301.5252. [R]
- D. Barredo et al., "Three-dimensional trapping of individual Rydberg atoms in ponderomotive bottle beam traps", Phys. Rev. Lett. 124, 023201 (2020); arXiv:1908.00853. [R]
- A. J. Park et al., "Extended rotational coherence of polar molecules in an elliptically polarized trap", arXiv:2306.07264 (2023). [A]
- P. D. Gregory et al., "Second-scale rotational coherence and dipolar interactions in a gas of ultracold polar molecules", Nature Phys. (2024); arXiv:2306.02991. [A]
- D. K. Ruttley et al., "Long-lived entanglement of molecules in magic-wavelength optical tweezers", Nature 637, 827 (2025); arXiv:2408.14904. [A]
- F. Seeßelberg et al., "Extending rotational coherence of interacting polar molecules in a spin-decoupled magic trap", Phys. Rev. Lett. 121, 253401 (2018); arXiv:1810.05702. [A]
- R. Bause et al., "Tune-out and magic wavelengths for ground-state ²³Na⁴⁰K molecules", Phys. Rev. Lett. 125, 023201 (2020); arXiv:1912.10452. [A]
- S. Kotochigova, D. DeMille, "Electric-field-dependent dynamic polarizability and state-insensitive conditions for optical trapping of diatomic polar molecules", Phys. Rev. A 82, 063421 (2010); arXiv:1008.3856. [A]
- Optical metasurface traps: arXiv:2407.05918; arXiv:2605.30498; arXiv:2610.19504. [A]

### 11.5 Metasurfaces, slow waves, superconducting films

- O. Luukkonen et al., "Simple and accurate analytical model of planar grids and high-impedance surfaces comprising metal strips or patches", IEEE Trans. Antennas Propag. 56, 1624 (2008); arXiv:0705.3548. [R]
- D. Sievenpiper, L. Zhang, R. Broas, N. Alexopolous, E. Yablonovitch, "High-impedance electromagnetic surfaces with a forbidden frequency band", IEEE Trans. Microw. Theory Tech. 47, 2059 (1999). [S]
- C. L. Holloway et al., "An overview of the theory and applications of metasurfaces", IEEE Antennas Propag. Mag. 54(2), 10 (2012). [S]
- C. L. Holloway, E. F. Kuester, "Generalized sheet transition conditions for a metascreen — a fishnet metasurface", IEEE Trans. Antennas Propag. (2018); arXiv:1710.08002. [R]
- K. Achouri, C. Caloz, "Design, concepts, and applications of electromagnetic metasurfaces", Nanophotonics 7, 1095 (2018); arXiv:1712.00618. [R; journal ref U]
- J. B. Pendry, L. Martín-Moreno, F. J. García-Vidal, "Mimicking surface plasmons with structured surfaces", Science 305, 847 (2004). [S]
- F. J. García de Abajo, J. J. Sáenz, "Electromagnetic surface modes in structured perfect-conductor surfaces", Phys. Rev. Lett. 95, 233901 (2005); arXiv:cond-mat/0506087. [R]
- F. J. Garcia-Vidal et al., "Spoof surface plasmon photonics", Rev. Mod. Phys. 94, 025004 (2022). [A]
- J. Shin, J.-T. Shen, S. Fan, "Three-dimensional metamaterials with an ultrahigh effective refractive index over a broad bandwidth", Phys. Rev. Lett. 102, 093903 (2009); arXiv:0804.2226. [R]
- M. Choi et al., "A terahertz metamaterial with unnaturally high refractive index", Nature 470, 369 (2011). [S]
- L. Singh, R. Singh, W. Zhang, "Ultra-high terahertz index in deep subwavelength coupled bi-layer free-standing flexible metamaterials", arXiv:2204.00053 (2022). [R]
- A. Goban et al., "Atom–light interactions in photonic crystals", Nature Commun. 5, 3808 (2014); arXiv:1312.3446. [R]
- J. D. Hood et al., "Atom–atom interactions around the band edge of a photonic crystal waveguide", Proc. Natl. Acad. Sci. 113, 10507 (2016); arXiv:1603.02771. [R]
- S. M. Anlage, "The physics and applications of superconducting metamaterials", J. Opt. 13, 024001 (2011); arXiv:1004.3226. [R]
- P. Jung, A. V. Ustinov, S. M. Anlage, "Progress in superconducting metamaterials", Supercond. Sci. Technol. 27, 073001 (2014); arXiv:1403.6514. [R]
- M. Ricci, N. Orloff, S. M. Anlage, "Superconducting metamaterials", Appl. Phys. Lett. 87, 034102 (2005); arXiv:cond-mat/0503025. [R]
- C. Kurter, J. Abrahams, S. M. Anlage, "Miniaturized superconducting metamaterials for radio frequencies", Appl. Phys. Lett. 96, 253504 (2010); arXiv:1004.3985. [R]
- G. Scalari, C. Maissen, S. Cibella, R. Leoni, J. Faist, "High quality factor, fully switchable terahertz superconducting metasurface", Appl. Phys. Lett. 105, 261104 (2014); arXiv:1411.3707. [R; page U]
- V. Jouanny et al., "Band engineering and study of disorder using topology in compact high kinetic inductance cavity arrays", arXiv:2403.18150 (2024). [R]
- D. F. Santavicca et al., "Microwave dynamics of high aspect ratio superconducting nanowires studied using self-resonance", Appl. Phys. Lett. (2016); arXiv:1602.06895. [R]
- B. H. Eom, P. K. Day, H. G. LeDuc, J. Zmuidzinas, "A wideband, low-noise superconducting amplifier with high dynamic range", Nature Phys. 8, 623 (2012); arXiv:1201.2392. [R]
- M. Malnou et al., "Three-wave mixing kinetic inductance traveling-wave amplifier with near-quantum-limited noise performance", PRX Quantum 2, 010302 (2021); arXiv:2007.00638. [R]
- N. Klimovich et al., "Demonstration of a quantum noise limited traveling-wave parametric amplifier", arXiv:2306.11028 (2023). [R]
- A. Giachero et al., "Characterization of NbTiN films with thicknesses below 20 nm for low power kinetic inductance amplifiers", arXiv:2402.11720 (2024). [R]
- F. Mantegazzini et al., "High kinetic inductance NbTiN films for quantum limited travelling wave parametric amplifiers", Phys. Scr. (2023); arXiv:2310.11410. [R]
- N. Samkharadze et al., "High-kinetic-inductance superconducting nanowire resonators for circuit QED in a magnetic field", Phys. Rev. Applied 5, 044004 (2016); arXiv:1511.01760. [R]
- D. Niepce, J. Burnett, J. Bylander, "High kinetic inductance NbN nanowire superinductors", Phys. Rev. Applied 11, 044014 (2019); arXiv:1802.01723. [R]
- S. Frasca et al., "Determining the depairing current in superconducting nanowire single-photon detectors", Phys. Rev. B 100, 054520 (2019); arXiv:1904.08596. [R]
- S. Frasca et al., "NbN films with high kinetic inductance for high-quality compact superconducting resonators", Phys. Rev. Applied 20, 044021 (2023); arXiv:2302.13930. [R]
- A. J. Annunziata et al., "Tunable superconducting nanoinductors", Nanotechnology 21, 445202 (2010); arXiv:1007.4187. [R]
- A. Shearrow et al., "Atomic layer deposition of titanium nitride for quantum circuits", Appl. Phys. Lett. 113, 212601 (2018); arXiv:1808.06009. [R]
- R. Barends et al., "Minimal resonator loss for circuit quantum electrodynamics", Appl. Phys. Lett. 97, 023508 (2010); arXiv:1005.0408. [R]
- M. Müller et al., "Magnetic field robust high quality factor NbTiN superconducting microwave resonators", Mater. Quantum Technol. 2, 015002 (2022); arXiv:2112.08296. [R; journal ref U]
- E. Scarano et al., "Temperature dependence of microwave losses in lumped-element resonators made from superconducting nanowires with high kinetic inductance", arXiv:2401.02943 (2024). [R]
- B. Kim, C. G. Yu, P. Mal, Y.-J. Doh, "Field-resilient superconducting coplanar waveguide resonators made of Nb, NbTi, and NbTiN", arXiv:2509.20782 (2025). [R]
- A. Bahr, M. Boselli, B. Huard, A. Bienfait, "Improving magnetic-field resilience of NbTiN planar resonators using a hard-mask fabrication technique", arXiv:2312.13703 (2023). [R]
- J. G. Kroll et al., "Magnetic-field-resilient superconducting coplanar-waveguide resonators for hybrid circuit quantum electrodynamics experiments", Phys. Rev. Applied 11, 064053 (2019); arXiv:1809.03932. [R]
- C. X. Yu et al., "Magnetic field resilient high kinetic inductance superconducting niobium nitride coplanar waveguide resonators", Appl. Phys. Lett. 118, 054001 (2021); arXiv:2012.04366. [R]
- K. Borisov et al., "Superconducting granular aluminum resonators resilient to magnetic fields up to 1 Tesla", Appl. Phys. Lett. 117, 120502 (2020); arXiv:2006.05171. [R]
- S. Roy, S. Frasca, P. Scarlino, "Study of magnetic field resilient high impedance high-kinetic inductance superconducting resonators", arXiv:2503.13321 (2025). [A]
- L. Nulens et al., "Catastrophic magnetic flux avalanches in NbTiN superconducting resonators", arXiv:2305.02418 (2023). [A]
- K. Geerlings et al., "Improving the quality factor of microwave compact resonators by optimizing their geometrical parameters", Appl. Phys. Lett. 100, 192601 (2012); arXiv:1204.0742. [R]
- F. Defrance, A. D. Beyer, S. Shu, J. Sayers, S. R. Golwala, "Characterization of the low electric field and zero-temperature two-level-system loss in hydrogenated amorphous silicon", Phys. Rev. Mater. 8, 035602 (2024); arXiv:2403.03534. [R]
- B. T. Buijtendorp et al., "Hydrogenated amorphous silicon carbide: a low-loss deposited dielectric for microwave to submillimeter-wave superconducting circuits", J. Astron. Telesc. Instrum. Syst. 8, 028006 (2022); arXiv:2012.07692. [R; title U]
- J. Zmuidzinas, "Superconducting microresonators: physics and applications", Annu. Rev. Condens. Matter Phys. 3, 169 (2012). [S]
- AWS Palace documentation, configuration reference (`Materials.LondonDepth`), v0.11–v0.13 (2024–2026). [R]
- pyPalace / Palace validation against cryogenic resonator measurements, arXiv:2511.01220 (2025). [S]

### 11.6 Superconducting chips, surfaces, hybrid proposals

- T. Nirrengarten et al., "Realization of a superconducting atom chip", Phys. Rev. Lett. 97, 200405 (2006); arXiv:quant-ph/0610019. [R]
- T. Mukai et al., "Persistent supercurrent atom chip", Phys. Rev. Lett. 98, 260407 (2007); arXiv:cond-mat/0702142. [R]
- C. Roux et al., "Bose–Einstein condensation on a superconducting atom chip", Europhys. Lett. 81, 56004 (2008); arXiv:0801.3538. [R]
- A. Emmert et al., "Measurement of the trapping lifetime close to a cold metallic surface on a cryogenic atom-chip", Eur. Phys. J. D 51, 173 (2009); arXiv:0901.4331. [R]
- S. Bernon et al., "Manipulation and coherence of ultra-cold atoms on a superconducting atom chip", Nature Commun. 4, 2380 (2013); arXiv:1302.6610. [R]
- H. Hattermann et al., "Coupling ultracold atoms to a superconducting coplanar waveguide resonator", Nature Commun. 8, 2254 (2017); arXiv:1707.02730. [R]
- M. Kaiser et al., "Cavity-driven Rabi oscillations between Rydberg states of atoms trapped on a superconducting atom chip", Phys. Rev. Research 4, 013207 (2022); arXiv:2105.05188. [R]
- S. D. Hogan et al., "Driving Rydberg–Rydberg transitions from a coplanar microwave waveguide", Phys. Rev. Lett. 108, 063004 (2012); arXiv:1110.1256. [R]
- T. Thiele et al., "Manipulating Rydberg atoms close to surfaces at cryogenic temperatures", Phys. Rev. A 90, 013414 (2014); arXiv:1402.7217. [A]
- T. Thiele et al., "Imaging electric fields in the vicinity of cryogenic surfaces using Rydberg atoms", Phys. Rev. A 92, 063425 (2015); arXiv:1509.05450. [R]
- A. A. Morgan, S. D. Hogan, "Coupling Rydberg atoms to microwave fields in a superconducting coplanar waveguide resonator", Phys. Rev. Lett. 124, 193604 (2020); arXiv:1911.05513. [R]
- K. Walker, A. A. Morgan, S. D. Hogan, "Cavity-enhanced Ramsey spectroscopy at a Rydberg-atom–superconducting-circuit interface", Appl. Phys. Lett. 117, 204001 (2020); arXiv:2011.11326. [R]
- A. Brown, K. Bhangoo, S. D. Hogan, "Interfacing Rydberg atoms with a chip-based superconducting microwave resonator using an AC Stark shifted single-photon transition", Phys. Rev. A 113, 013709 (2026); arXiv:2508.20292. [A]
- A. André et al., "A coherent all-electrical interface between polar molecules and mesoscopic superconducting resonators", Nature Phys. 2, 636 (2006); arXiv:quant-ph/0605201. [R]
- P. Rabl et al., "Hybrid quantum processors: molecular ensembles as quantum memory for solid state circuits", Phys. Rev. Lett. 97, 033003 (2006); arXiv:quant-ph/0604140. [R]
- K. Tordrup, K. Mølmer, "Quantum computing with a single molecular ensemble and a Cooper-pair box", Phys. Rev. A 77, 020301(R) (2008); arXiv:0711.0606. [R]
- D. I. Schuster, L. S. Bishop, I. L. Chuang, D. DeMille, R. J. Schoelkopf, "Cavity QED in a molecular ion trap", Phys. Rev. A 83, 012311 (2011); arXiv:0903.3552. [R]
- A. Kanagin et al., "Impurities in cryogenic solids: a new platform for hybrid quantum systems", arXiv:2508.21651 (2025). [R]
- P.-K. Rekdal, B.-S. K. Skagerstam, U. Hohenester, A. Eiguren, "Spin decoherence in superconducting atom chips", Phys. Rev. Lett. 97, 070401 (2006); arXiv:quant-ph/0603229. [R]
- G. Nogues et al., "Effect of vortices on the spin-flip lifetime of atoms in superconducting atom-chips", Europhys. Lett. 87, 13002 (2009); arXiv:0907.3598. [R]
- V. Dikovsky et al., "Superconducting atom chips: advantages and challenges", Eur. Phys. J. D 51, 247 (2009); arXiv:0808.1897. [A]
- B. Kasch et al., "Cold atoms near superconductors: atomic spin coherence beyond the Johnson noise limit", New J. Phys. 12, 065024 (2010); arXiv:0906.1369. [R]
- H. Hattermann et al., "Detrimental adsorbate fields in experiments with cold Rydberg gases near surfaces", Phys. Rev. A 86, 022511 (2012); arXiv:1208.0680. [R]
- H. R. Haakh et al., "Temperature dependence of the magnetic Casimir–Polder interaction", Phys. Rev. A 80, 062905 (2009); arXiv:0910.3133. [A]
- J. M. Obrecht et al., "Measurement of the temperature dependence of the Casimir–Polder force", Phys. Rev. Lett. 98, 063201 (2007); arXiv:physics/0608074. [A]

### 11.7 Funding and facilities (web sources, snippet level; verify on primary pages)

NSF 26-523 (MPS Physics Research Programs; AMO-E), NSF 26-514 (ECCS; EPMQD, CCSS), NSF 27-500
(MRI), NSF 24-523 (ExpandQISE), NSF 23-598 (HBCU-EiR), NSF 26-505 (NQNI); AFOSR
FA9550-26-S-0001; LPS Qubit Collaboratory W911NF-21-S-0009-3 and SQUILL Foundry (MIT LL); ONR
N0001425SB001; DOE DE-FOA-0003665; DARPA HR001126S0015. Equipment benchmarks: Keysight P9375A
26.5 GHz VNA $61 106 list; Copper Mountain C1220 20 GHz $47 495; turnkey 4 K optical cryostat
award $135 064 (Feb 2026); Bluefors LD250 $415 295 (sole-source, 2024). All [S].

---

## Appendix A — key formulas and numbers used above

| Quantity | Expression | CaF baseline value |
|---|---|---|
| Critical index | n* = c d_eff/μ_eff = 107.8 (d_eff/D)/(μ_eff/μ_B) | 190.9 |
| Even TE mode | Z_s = (iωμ₀/2κ)(1 + e^{−κt}); β² = κ² + k₀² | X_s = 4.09 Ω, κ⁻¹ = 48 µm, n_eff = 48.1 |
| High-index limit | n_eff ≈ Z₀(1 + e^{−κt})/(2 X_s) | 48 |
| Patch-sheet capacitance | C_sq = ε₀ε_r a²/(4d) | a = 60 µm, d = 50 nm, ε_r = 11.7 |
| Sheet loss | Z_s = R_metal + X_s tan δ + iX_s; L_att ≈ λ_g/(4π tan δ) | 2.7 m at tan δ = 10⁻⁵ |
| Field ratio at centre | c B_z/E_y = n_eff | 48 |
| Energy ratio | u_B/u_E = 2n_eff² − 1 | 4 600 |
| Dressed shift | U = (ħ/2)(√(Δ² + Ω²) − Δ) | U_E = U_B = 50 µK |
| Balance | Δ_B/Δ_E = (n_eff/n*)² | 12.7 MHz / 200 MHz |
| Sheet current | J_s = 2|E_y(t/2)|/|Z_s| (standing wave) | 1.36 kA/m (limit 15 kA/m) |
| Thermal photons | n̄ = 1/(e^{hf/k_BT} − 1) | 3.5 (4 K), 0.59 (1 K) |
| Two-body lifetime | τ = 1/(β n) | 0.2 s at 10¹⁰ cm⁻³, β = 4.5 × 10⁻¹⁰ cm³/s |

## Appendix B — code map

| File | Role |
|---|---|
| `molecules.py` | molecular data, n*, bias-field helper |
| `metasurface.py` | `SeriesLCSheet` (resonant, historical), `CapacitiveSheet` (non-resonant baseline), `SlotGuide.solve` (complex-κ Newton solver, both parities), `sheet_reactance_for_index` |
| `fields.py` | mode profiles, standing/travelling fields, power normalisation |
| `potentials.py` | dressed-state Stark and Zeeman potentials, balance ratio |
| `trap.py` | `TrapDesign`: sheet → mode → fields → potentials → metrics; accepts a prebuilt sheet |
| `feasibility.py` | sheet-current, depairing, Kerr and bulk-Nb limits |
| `design_space.py` | platform comparison (§4 table) → `results/design_space.json` |
| `design.py` | figures for `DESIGN.md` → `results/` |
| `../tests/test_metatrap.py` | 29 checks |
