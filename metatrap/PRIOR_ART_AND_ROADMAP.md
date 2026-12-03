# Precedent, state of the art, and a data roadmap for a proposal

> **Status (3 December 2026).** This is the first-pass survey, written from
> abstracts and search results. It has been superseded by `RESEARCH_THRUST.md`,
> which is based on full-text reading of about 200 papers and corrects three
> statements made here: (1) the thin-film NbTiN cell technology of §1.4 and
> stage 1b cannot carry the required sheet current or reach Q ≥ 10⁵ at 4 K; the
> baseline is now a non-resonant Nb/a-Si:H/Nb patch sheet at n_eff ≈ 50 in a
> 150 µm slot with ~50 mW/mm for 100 µK; (2) the suggestion in §2 that a
> microwave trap with no optical field addresses the shielding limit is wrong
> in the sense that matters: linearly polarised far-detuned dressing does not
> shield collisions at all, and the trap is two-body limited; (3) the
> precedent list is extended by the November 2026 optical E1 + M1 trapping
> proposal (arXiv:2611.14607), the Aubin-group AC Zeeman traps, and the
> Bliokh transverse-spin papers, which confirm the slot-mode field structure.
> Where the two documents differ, `RESEARCH_THRUST.md` is authoritative.

Companion to `DESIGN.md`. Section 1 lists what has already been done, strand
by strand, and what in this design is new. Section 2 summarises where the
field stands in late 2026. Section 3 is a staged plan for producing
preliminary data, starting with experiments that cost almost nothing.
Citations marked (verify) are from memory and should be checked before they
go into a proposal; the others were confirmed online on 2026-12-02.

## 1. Precedent: the five strands this design joins

### 1.1 Microwave traps for polar molecules (the direct ancestor)

* DeMille, Glenn and Petricka, "Microwave traps for cold polar molecules",
  Eur. Phys. J. D 31, 375 (2004). Proposed trapping and collisionally cooling
  molecules in the strong electric field of a microwave cavity.
  https://link.springer.com/article/10.1140/epjd/e2004-00163-6
* Dunseith et al., "A high quality, efficiently coupled microwave cavity for
  trapping cold molecules", J. Phys. B 48, 045001 (2015). The Imperial
  Fabry-Perot cavity: 30 kV/cm at 14.5 GHz, predicted depth 400 mK for CaF.
  https://iopscience.iop.org/article/10.1088/0953-4075/48/4/045001
* Wright, Wall and Tarbutt, "Microwave trap for atoms and molecules",
  Phys. Rev. Research 1, 033035 (2019). The only demonstration to date:
  lithium atoms held at the antinode of a standing wave in a 10 cm^3
  water-cooled copper cavity at 610 W input. Predicted CaF depth 0.48 K.
  https://arxiv.org/abs/1906.05380
* Williams et al., "Magnetic trapping and coherent control of laser-cooled
  molecules", PRL 120, 163201 (2018). Microwave control of rotational,
  hyperfine and Zeeman states of trapped CaF (5000 molecules, 65 uK, 2 s).
  Shows the state manipulation our scheme relies on is routine.
  https://arxiv.org/abs/1711.07355

What is the same: a blue- or red-detuned microwave field near the N=0->1
rotational line as the trapping force. What is different here: the
magnetic half of the same wave does equal work, the field lives in a 25 um
slot instead of a 10 cm^3 cavity, and the power is ~50 mW/mm rather than 610 W
(revised; see status note).
Nobody has used the magnetic component of a microwave trap for molecules.

### 1.2 AC Zeeman and microwave-dressed potentials (the magnetic half)

* Bohi et al., "Coherent manipulation of Bose-Einstein condensates with
  state-dependent microwave potentials on an atom chip", Nature Physics 5,
  592 (2009) (verify). Microwave near-field potentials for atoms.
* Fancher, Pyle, Rotunno and Aubin, "Microwave ac Zeeman force for ultracold
  atoms", Phys. Rev. A 97, 043430 (2018). Measured the AC Zeeman force on Rb
  near the 6.8 GHz hyperfine line from an atom-chip near field: resonant,
  bipolar, spin-selective, more than three times gravity, fitted by a
  two-level model identical to the one in `potentials.py`.
  https://link.aps.org/accepted/10.1103/PhysRevA.97.043430
* Du, Ziltz, Miyahira and Aubin, Phys. Rev. A (2022): AC Zeeman traps
  suppress chip-wire potential roughness by orders of magnitude relative to
  DC traps. https://par.nsf.gov/servlets/purl/10347239

What is the same: an off-resonant microwave magnetic field acting on a
spin transition, blue-detuned for a repulsive wall. What is different: the
transition is the electron-spin flip of a molecule Zeeman-tuned to the
rotational frequency, and the AC magnetic field comes from a propagating
slow wave rather than the near field of a wire. AC Zeeman forces on
molecules have not been demonstrated.

### 1.3 Superconducting chips with atoms and molecules (the platform)

* Andre et al., "A coherent all-electrical interface between polar
  molecules and mesoscopic superconducting resonators", Nature Physics 2,
  636 (2006). The founding proposal for molecules near cryogenic microwave
  striplines, including trapping at sub-micron distances.
  https://doi.org/10.1038/nphys386
* Hattermann et al., "Coupling ultracold atoms to a superconducting
  coplanar waveguide resonator", Nature Communications 8, 2254 (2017). Rb
  atoms magnetically trapped near a superconducting resonator, Rabi
  oscillations driven through the cavity field. Proves atoms can be held
  tens of microns from cold superconducting microwave circuits.
  https://www.nature.com/articles/s41467-017-02439-7
* TU Wien (2025, talk and ERC project page): strong coupling of sodium
  atoms in neon crystals to superconducting resonators, with an extension to
  polar molecules in progress; no peer-reviewed molecule result yet.
  https://repositum.tuwien.at/handle/20.500.12708/221072

What is different here: the molecules are in free vacuum in a slot, not in
a solid matrix, and the circuit's job is to slow a travelling wave rather
than to be a resonator the molecule couples to.

### 1.4 Slow-wave and high-index metamaterials (the "speed of light" knob)

* Kinetic-inductance travelling-wave parametric amplifiers (Eom et al.,
  Nature Physics 8, 623 (2012), verify) and NbTiN slow-wave microstrips
  with v_phase < 0.01 c (https://arxiv.org/abs/2103.00656). These are the
  existence proof that superconducting kinetic inductance delivers phase
  velocities below c/100 at GHz frequencies with acceptable loss.
* Kurter, Abrahams and Anlage, "Miniaturized superconducting metamaterials
  for radio frequencies" (2010), and the Anlage group's superconducting
  spiral metamaterials (https://arxiv.org/abs/1004.3985,
  https://arxiv.org/abs/1008.2020): deeply sub-wavelength superconducting
  resonator arrays with high Q, the cell technology assumed in `DESIGN.md`.
* High kinetic inductance NbTiN films for TWPAs
  (https://arxiv.org/abs/2310.11410): film properties (T_c about 13 K,
  sheet inductances of tens of pH per square for thin films) consistent with
  the 50 to 100 pH/sq used in `metasurface.py`.
* Choi et al., "A terahertz metamaterial with unnaturally high refractive
  index", Nature 470, 369 (2011) (verify): n = 38.6 at 0.5 THz with
  strongly capacitive I-shaped cells. Shin, Shen and Fan, PRL 102, 093903
  (2009) (verify): route to ultrahigh index via capacitive coupling. Both
  are the bulk-medium analogue of the capacitive sheet used here.
* Sievenpiper et al., "High-impedance electromagnetic surfaces" (1999)
  (verify): the textbook result that capacitive sheets carry TE surface
  waves and inductive sheets TM, which `test_inductive_sheet_has_no_te_mode`
  reproduces.

What is different: these works slow the wave for amplifiers, filters or
imaging. None uses the slow wave's altered E-to-B ratio to act on a
particle.

### 1.5 Transverse spin of evanescent waves and metasurface atom traps

* Bliokh and Nori, "Transverse and longitudinal angular momenta of light",
  Physics Reports 592, 1 (2015) (verify); Bliokh, Smirnova and Nori, Science
  348, 1448 (2015) (verify). The rotating magnetic field of a TE evanescent
  wave, whose sense flips with propagation direction, is the effect that
  drove the choice of bias-field direction in `DESIGN.md` section 4.
* Optical metasurfaces for atom trapping: in-vacuum metasurface tweezer
  arrays (https://arxiv.org/abs/2407.05918, journal version Dec 2025),
  silicon-on-sapphire bottle-beam arrays (https://arxiv.org/html/2605.30498),
  a metasurface MOT chip (https://arxiv.org/abs/2610.19504). These
  establish "metasurface as the trap optics" at optical frequencies; the
  microwave analogue for molecules is open.

### 1.6 The gap, in one paragraph

Each ingredient exists: microwave Stark traps for molecules (atoms
trapped, molecules predicted), AC Zeeman traps for atoms, atoms held next to
superconducting microwave circuits, superconducting slow-wave lines with
v_phase < c/100, and capacitive metasurfaces carrying TE surface waves. No
one has combined them, and in particular no one has pointed out that a
phase velocity of c/n* with n* = c d_eff/mu_eff (191 for CaF) puts the
electric and magnetic forces on a molecule on an equal footing, or used
that balance to switch a lattice on and off. That is the claim a proposal
can own.

## 2. Where the field is in late 2026

* **Microwave shielding is the dominant use of microwaves on molecules.**
  Anderegg et al., Science 373, 779 (2021) observed it with CaF in tweezers
  (https://www.science.org/doi/10.1126/science.abg9502); Schindewolf et al.,
  Nature 607, 677 (2022) evaporated microwave-shielded NaK to degeneracy;
  Bigagli et al., Nature 631, 289 (2024) reported a Bose-Einstein condensate
  of NaCs (verify). Karman et al., PRL 137, 113402 (2026) propose
  low-entropy tweezer arrays loaded by interaction blockade
  (https://pubmed.ncbi.nlm.nih.gov/42789910/). A 2026 preprint combines
  static electric and microwave fields for shielding
  (https://arxiv.org/abs/2603.00400). The community therefore already has
  microwave sources, antennas and the two-level dressed-state language in
  every molecule lab; our trap uses the same hardware class.
* **Trapping is still optical.** Tweezer arrays and optical lattices hold
  the molecules; the tensor AC Stark shift of the tweezer is a known limit
  on shielding. A microwave trap with no optical field at the trap bottom
  removes that tensor shift, but (correction, see status note) its own
  linearly polarised dressing does not shield collisions; shielding in this
  geometry is an open theory problem (`RESEARCH_THRUST.md`, Aim 1).
* **Superconducting-circuit simulation is mature.** AWS Palace (open
  source, finite element, eigenmode and driven solvers) and the pyPalace
  workflow report resonator frequencies within 0.3 % of cryogenic
  measurements (https://arxiv.org/abs/2511.01220). Palace includes a
  London-depth material model for superconductors (verify in the docs).
  This is the tool for replacing the series-LC sheet model with a
  full-wave unit cell.
* **Metasurface trap optics are scaling fast** (hundreds of thousands of
  optical tweezer sites from one chip). A microwave metasurface that is the
  trap itself, not just the optics, is a natural next sentence in that
  story.

## 3. How to start getting data

The proposal needs three kinds of preliminary evidence: (a) that the slow
TE slot mode exists and has cB/E = n_eff, (b) that the superconducting cell
reaches the required Q and reactance, and (c) that the molecular side is
credible. Stage 0 and Stage 1 can be done in months with a vector network
analyser and a printed circuit board; they produce the first two.

### Stage 0: full-wave validation of the sheet model (0 to 3 months, no cost)

1. Build the unit cell (NbTiN meander inductor in series with an
   interdigital capacitor, 15 um pitch, on sapphire) in Palace or openEMS
   with periodic boundaries; extract the sheet impedance Z_s(f) and compare
   with `SeriesLCSheet.Z`. Include inter-strip capacitance and the
   meander's magnetic response, both neglected in the analytic model.
2. Solve the two-sheet slot (25 um) as an eigenmode problem and compare
   n_eff, 1/kappa and the cB/E profile with `SlotGuide.solve` and
   `fields.py`. Agreement within 10 % validates the whole design chain.
3. Run the fabrication-tolerance Monte Carlo: scatter L and C by 1 to 5 %
   and show that the bias-field compensation in `TrapDesign` recovers the
   balance. This answers the reviewer's first objection.
4. Post the design and the code as a preprint (the repository is already
   structured for it). A citable preprint is itself preliminary data.

### Stage 1a: room-temperature benchtop demonstration (3 to 6 months, about 5 k$)

The sheet-impedance physics does not need a superconductor; it needs
X_s << Z_0. A copper PCB with surface-mount series LC cells demonstrates
the slow TE slot mode and the cB/E ratio directly. Parameters from the same
code (`SeriesLCSheet.design`, SMD inductor Q about 60):

| f (GHz) | target n_eff | slot (mm) | L (nH) | C (pF) | X_s (ohm) | lambda_g (mm) | 1/kappa (mm) | L_att (mm) |
|---|---|---|---|---|---|---|---|---|
| 2.0 | 5  | 4 | 10 | 0.44 | 55 | 30 | 4.9 | 69 |
| 2.0 | 8  | 4 | 10 | 0.51 | 30 | 19 | 3.0 | 25 (62 with Q = 150) |
| 1.0 | 10 | 6 | 22 | 0.98 | 24 | 30 | 4.8 | 40 |

Measurements, all with a two-port VNA, an electric-field stub probe and a
shielded loop (magnetic) probe on a translation stage:

* S21 along the slot versus frequency: phase slope gives n_eff(f), the
  magnitude slope gives L_att. Compare with `SlotGuide.sweep`.
* Probe scans across the slot: E_y(z) and B_z(z) profiles, cosh shape,
  decay length 1/kappa, and the ratio c|B_z|/|E_y| at the centre, which
  should equal n_eff. Calibrate the two probes against a known plane wave
  (a section of empty parallel plate) so the ratio is absolute.
* Standing wave with a shorted end: the E and B antinodes a quarter
  wavelength apart. This is the figure that explains the lattice
  cancellation to a reviewer.

A measured cB/E of 5 to 10 at the slot centre, matching the predicted
n_eff within 10 %, is the headline preliminary result for the proposal.

### Stage 1b: superconducting cell characterisation (6 to 12 months, 30 to 80 k$ with cryostat access)

* Fabricate NbTiN test chips (single resonators, then a 2 x 2 mm sheet,
  then two sheets flip-chip bonded with 25 um spacers). University
  cleanrooms in the NNCI network or a superconducting-circuit foundry can
  make 0.3 um NbTiN features.
* Measure at 4 K (NbTiN) or 1 K: cell resonance and internal Q (need
  >= 1e5), sheet reactance versus frequency, and the slot-guide
  transmission. The mode spacing of a finite-length guide,
  delta f = c/(2 n_eff L), gives n_eff without a probe.
* Record Q versus in-plane field up to 0.8 T to show vortex loss stays
  acceptable, and measure the DC-current tuning of the kinetic inductance.
* Deliverable: measured n_eff(f), L_att and the (n_eff, Q) point placed on
  `results/fig_power.png`.

### Stage 2: molecules (the funded project)

* Partner with a CaF, SrF or YO laser-cooling group (Imperial, Harvard,
  Caltech, JILA, Columbia) for a collaboration letter; the molecular part
  of the design uses states and microwave transitions they already drive.
  A first molecular test that needs no slot: measure the AC Zeeman shift
  of magnetically trapped CaF under a 20 GHz field with the bias field
  set near resonance, replicating Fancher et al. on a molecule.
* Loading: transport a tweezer or lattice-held cloud into the slot with
  an optical conveyor (the slot is open along its 1 mm edges), or taper
  the slot in from 200 um to 25 um.
* Observables that distinguish the scheme: trap lifetime versus bias field
  (the magnetic contribution switches on only near Zeeman resonance), and
  lattice depth versus the balance parameter delta_B/delta_E, which should
  pass through zero.

### Funding programmes to check (deadlines move; confirm before writing)

* NSF ExpandQISE (NSF 24-523): Track 1 individual awards up to 800 k$ over
  three years, Track 2 team awards up to 5 M$ over five years, aimed at
  institutions building quantum capacity, with HBCUs among past awardees.
  https://www.nsf.gov/funding/opportunities/expandqise-expanding-capacity-quantum-information-science-engineering/nsf24-523/solicitation
* NSF PHY, Atomic, Molecular and Optical Physics (experimental), for the
  molecular physics; NSF ECCS for the superconducting metasurface.
* AFOSR Atomic and Molecular Physics and Quantum Information Science
  portfolios; DoD HBCU/MI research and equipment programmes (not confirmed
  online during this search; check the program office pages).

### What to put in the proposal from this repository now

* `results/fig_fields.png` and `fig_potentials.png`: the mechanism.
* `results/fig_lattice.png`: the switchable lattice, the novel observable.
* `results/fig_power.png`: depth versus power and the Q requirement, which
  frames the Stage 1b milestone.
* `results/design.json`: the parameter table.
* The test suite, as evidence the model's limits are checked.
