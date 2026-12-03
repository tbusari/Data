# Verifying LHC results with CMS open data: from the experiment to the inference

Companion to `README.md` (survey and literature) and `tier2/README.md` (methods). This
document tabulates every result obtained and lays them out in increasing depth: the
experiment that produced the data, the detector that recorded it, the measurements made
here, the theory they test, and the calculations that reduce raw events to those
conclusions. All numbers come from the files in `results/`; the commands that regenerate
them are in `tools/run_all.sh` and `tier2/README.md`.

## 0. Results at a glance

| # | Quantity | Measured here | Reference | Agreement |
|---|---|---|---|---|
| 1 | Provenance of the display's Higgs sample | md5 `b247e32e...ce24` | CERN Open Data record 5200, same md5 | identical file |
| 2 | Events in the display sample inside CMS certified lumisections | 211 of 211 | Cert_190456-208686 JSON | all certified |
| 3 | Higgs candidates in display sample, m(4l) window 120-130 GeV | 11 (3 4mu, 6 2e2mu, 2 4e), mean 125.4 GeV | record 5200: 11 (3, 6, 2); official masses within 0.5 GeV | event-for-event |
| 4 | J/psi mass, 24.1 M dimuon pairs | 3.0926 +- 0.0006 GeV | PDG 3.0969 | -0.14 % |
| 5 | psi(2S) mass | 3.6816 +- 0.0005 GeV | PDG 3.6861 | -0.12 % |
| 6 | Upsilon(1S) mass, 2S/3S tied | 9.4464 +- 0.0014 GeV | PDG 9.4604 | -0.15 % |
| 7 | Z pole, dimuons | 90.72 to 90.90 GeV (model range) | PDG 91.1880 | -0.3 to -0.5 % |
| 8 | Dimuon mass resolution | 34 MeV (J/psi), 101 MeV (Upsilon), 1.2-1.6 GeV (Z) | CMS Run 1: 1-2 % | consistent |
| 9 | H -> 4l, 120-130 GeV, 11.6 fb^-1 | 10 observed, 3.06 ZZ expected, 5.51 Higgs expected | open-data example: ~2 sigma; CMS 2012 4l channel: 3.2 sigma | 3.0 sigma observed, 2.6 expected |
| 10 | Z -> 4l control region, 85-97 GeV | 32 observed | 27.9 expected (ZZ/Z gamma*) | 0.8 sigma |
| 11 | Overlap of reanalysis window candidates with the display sample | 9 of 10 | masses identical to 0.01 GeV | explained differences |

## 1. The experiment

**Machine.** The Large Hadron Collider, 2012 proton-proton run at a centre-of-mass energy
of 8 TeV, 50 ns bunch spacing, about 21 inelastic collisions per bunch crossing on
average (pile-up). CMS recorded 21.8 fb^-1 that year; the collaboration's open-data policy
releases 50 % of each year's data after an embargo, so the public 2012 sample used for
the statistical tests is 11.58 fb^-1.

**Data periods in this study.** Run2012B (May-June 2012, runs 193833-196531) and Run2012C
(July-September 2012, runs 198022-203742). The display sample spans runs 194115-202299,
i.e. 14 May to 6 September 2012.

**Trigger streams.** CMS writes events into primary datasets by the trigger that fired.

| Primary dataset | Trigger family | Physics | Used here |
|---|---|---|---|
| DoubleMuParked | two muons (Mu17_Mu8, Mu17_TkMu8), "parked" = reconstructed after the run | Z, quarkonia, H -> 4mu, H -> 2mu2e | dimuon spectrum, 4l |
| DoubleElectron | two electrons (Ele17_Ele8) | Z -> ee, H -> 4e | 4l |
| DoublePhoton | two photons | H -> gamma gamma, diphoton searches | display only |
| JetHT, BJetPlusX | jet H_T, b-tagged jets | QCD, top, dijet searches | display only |
| MET | missing transverse energy | dark matter, SUSY | display only |
| TauParked | hadronic taus | H -> tau tau | display only |
| MinimumBias | random crossings | soft QCD, pile-up | display only |

**Data releases.** The 2012 AOD datasets were released on the CERN Open Data portal in
December 2017 (22Jan2013 legacy re-reconstruction, CMSSW_5_3_32). The NanoAOD-format
derivatives used in section 3 are:

| Record | File | Events | Size | Content |
|---|---|---|---|---|
| 12341 | Run2012BC_DoubleMuParked_Muons.root | 61,540,413 | 2.1 GiB | muon kinematics only, validated runs |
| 12365, 12366 | Run2012B/C_DoubleMuParked.root | 26.1 M + 35.5 M | 3.0 + 4.3 GiB | muons, electrons, IP, isolation |
| 12367, 12368 | Run2012B/C_DoubleElectron.root | 21.5 M + 32.5 M | 1.7 + 2.6 GiB | same |
| 12361 | SMHiggsToZZTo4L.root | 299,973 | 40 MiB | simulation, gg -> H -> ZZ -> 4l (l = e, mu, tau) |
| 12362-12364 | ZZTo4mu, ZZTo4e, ZZTo2e2mu.root | 1.50 M each | 150-180 MiB | simulation, qq -> ZZ -> 4l |
| 5200 | Hto4l_120-130GeV.ig + candidate CSVs | 11 events | 1.1 MiB | the display sample and its official kinematics |

**Data quality.** CMS certifies data per lumisection (about 23 s of running). Every one
of the 211 display events, and by construction every event in the NanoAOD files, lies in
a certified lumisection of the 2012 list (`results/cert_check.txt`).

## 2. The detector

CMS is a 3.8 T solenoidal spectrometer. The quantities used here come from four
subsystems, and the open-data objects map onto them as follows.

| Subsystem | What it measures | Object used | Where it enters |
|---|---|---|---|
| Silicon tracker (pixels + strips, |eta| < 2.5) | charged-particle momenta from curvature in 3.8 T, impact parameters | tracks; the inner part of muons and electrons; dxy, dz and their errors | all masses; impact-parameter cuts |
| Electromagnetic calorimeter (PbWO4 crystals) | electron and photon energies, shower shapes | GSF electrons (track + supercluster), photons | 4e and 2e2mu channels |
| Hadron calorimeter | jet energies, missing energy, isolation sums | PF jets, PF MET, isolation cones | isolation cuts; display files |
| Muon system (DT, CSC, RPC) behind the return yoke | muon identification, standalone momentum | global muons (tracker + muon fit) | dimuon spectrum, 4mu, 2mu2e |

**Detector-level quantities measured in this study.**

| Quantity | Result | Comment |
|---|---|---|
| Reconstructed primary vertices per event (display files, one lumisection each) | 8.6 to 21.2 depending on file | consistent with ~21 pile-up interactions and ~70 % vertex efficiency |
| Reconstructed tracks per event | 75 (MinimumBias) to 226 (JetHT) | |
| ECAL barrel rec-hits per event | 120 to 845 | |
| Muon momentum resolution, p ~ 2-5 GeV (J/psi) | sigma(m)/m = 1.1 % | 34 MeV at 3.1 GeV |
| Muon momentum resolution, p ~ 5-10 GeV (Upsilon) | 1.1 % | 101 MeV at 9.46 GeV |
| Muon momentum resolution, p ~ 45 GeV (Z) | 1.3-1.7 % | 1.2-1.6 GeV at 91 GeV, model dependent |
| Muon momentum scale, uncorrected | low by 0.12-0.15 % (J/psi, psi(2S), Upsilon) | the Rochester-type corrections applied in CMS papers are of this size |
| HLT menu stored per event | 427-440 paths with accept bits | all 11 Higgs events fire a dilepton path |

The resolutions are the Gaussian widths from the fits of section 5. They agree with the
CMS tracker and muon performance papers (JINST 7 (2012) P10002, JINST 9 (2014) P10009),
which quote 1-2 % momentum resolution for muons in this range over the full |eta| coverage.

**What the two data formats contain.** The display's `.ig` files hold reduced rec-hits
of all calorimeters, tracks, vertices, global/tracker/standalone muons, GSF electrons,
photons, AK7 PF jets, PF MET, HPS taus and the trigger record, for 25 events per file.
The outreach NanoAOD holds, per event, run/lumisection/event numbers and the flat lepton
branches `pt, eta, phi, mass, charge, pfRelIso03_all/04_all, dxy, dxyErr, dz, dzErr`
(and for the muon-only file just kinematics and charge). Missing values are stored as
-999, which matters in section 5.

## 3. The measurements

### 3.1 The display sample (211 events, no statistics)

| Measurement | Result |
|---|---|
| Z candidates among leading opposite-sign same-flavour pairs | 7 (ee: 90.8, 92.4, 93.3, 86.5, 87.1; mumu: 93.9, 88.1 GeV), mean 90.3 GeV, scatter 3.0 GeV |
| J/psi candidate | one opposite-sign dimuon at 3.08 GeV |
| Four-lepton candidates (file `Hto4l_120-130GeV.ig`) | 11, masses 121.5-129.9 GeV, mean 125.4 GeV, sample spread 2.6 GeV |

The eleven candidates, with the CMS pairing (Z1 = opposite-sign same-flavour pair closest
to m_Z):

| Run | Event | Channel | m(Z1) | m(Z2) | m(4l), display objects | m(4l), official (record 5200) | m(4l), NanoAOD reanalysis |
|---|---|---|---|---|---|---|---|
| 195099 | 137440354 | 2e2mu | 75.8 | 29.2 | 126.69 | 126.48 | 126.48 |
| 198213 | 27000461 | 2e2mu | 67.7 | 39.0 | 121.50 | 121.56 | 121.56 |
| 199319 | 1203594102 | 4mu | 58.4 | 45.7 | 125.64 | 125.34 | 125.34 |
| 200091 | 1605749984 | 2e2mu | 92.2 | 34.3 | 129.88 | 129.91 | 129.91 |
| 200466 | 153791279 | 2e2mu | 90.3 | 34.8 | 126.47 | 126.29 | 126.29 |
| 201174 | 216745941 | 2e2mu | 86.9 | 19.9 | 124.93 | 124.63 | 124.63 |
| 201191 | 1357605031 | 2e2mu | 80.8 | 14.5 | 128.58 | 128.58 | not selected (two extra non-isolated electrons) |
| 201707 | 635670564 | 4mu | 88.4 | 25.0 | 122.35 | 121.81 | 121.80 |
| 201707 | 805047482 | 4e | 74.2 | 14.0 | 125.37 | 125.37 | 125.37 |
| 202178 | 1430970868 | 4mu | 77.4 | 24.6 | 122.49 | 122.00 | not selected (fifth muon, 4.9 GeV) |
| 202299 | 421267699 | 4e | 93.7 | 28.7 | 125.16 | 125.16 | 125.16 |

Three independent determinations of each mass agree: the display's uncorrected objects
to within 0.5 GeV, and the official and NanoAOD values to 0.01 GeV (same inputs).

### 3.2 Dimuon spectrum (24,067,843 opposite-sign pairs)

| Resonance | Fit window [GeV] | Fitted mass [GeV] | PDG [GeV] | Offset | Resolution sigma |
|---|---|---|---|---|---|
| J/psi | 2.6-3.5 | 3.0926 +- 0.0006 | 3.0969 | -4.3 MeV (-0.14 %) | 34.2 +- 0.5 MeV |
| psi(2S) | 3.45-3.95 | 3.6816 +- 0.0005 | 3.6861 | -4.5 MeV (-0.12 %) | 36.2 +- 0.5 MeV |
| Upsilon(1S) | 8.6-11.2 | 9.4464 +- 0.0014 | 9.4604 | -14.0 MeV (-0.15 %) | 100.8 +- 1.2 MeV |
| Upsilon(2S) | tied | 10.0093 | 10.0233 | -14.0 MeV | scaled |
| Upsilon(3S) | tied | 10.3412 | 10.3552 | -14.0 MeV | scaled |
| Z, Voigt + exponential | 70-112 | 90.721 +- 0.035 | 91.1880 | -467 MeV (-0.51 %) | 1.585 +- 0.044 GeV |
| Z, Voigt + linear | 88-95 | 90.895 | 91.1880 | -293 MeV (-0.32 %) | 1.19 GeV |
| Z, model-free peak | | 90.870 | 91.1880 | -318 MeV (-0.35 %) | |

Also visible without fitting: eta (0.55), rho/omega (0.78), phi (1.02) and the
trigger-threshold shoulder near 30 GeV (`results/tier2/dimuon/dimuon_spectrum.png`).

### 3.3 H -> ZZ* -> 4l (11.58 fb^-1, three channels)

Yields in the 3 GeV-binned four-lepton mass spectrum, 70-181 GeV:

| Region | Channel | Data | ZZ / Z gamma* expected | SM Higgs (125) expected |
|---|---|---|---|---|
| Signal window 120-130 GeV | 4mu | 2 | 1.10 | 2.07 |
| | 2mu2e | 5 | 1.39 | 2.37 |
| | 4e | 3 | 0.57 | 1.08 |
| | **all** | **10** | **3.06** | **5.51** |
| Z -> 4l control, 85-97 GeV | all | 32 | 27.9 | ~0 |
| High-mass ZZ, 130-181 GeV | all | 25 | 18.6 | 0.17 |
| Full range 70-181 GeV | all | 74 | 58.9 | 6.50 |

Data per 3 GeV bin across the window: 118-121: 2 (edge, outside), 121-124: 2, 124-127: 7,
127-130: 1. The 7-event bin at 124-127 GeV is the peak.

| Statistic | Value |
|---|---|
| Background-only probability P(N >= 10 given B = 3.06) | 0.00127 |
| Equivalent one-sided Gaussian significance | 3.02 sigma |
| Expected (Asimov) significance for S = 5.51, B = 3.06 | 2.58 sigma |
| Probability of N >= 10 under signal + background (8.57) | 0.36 |

### 3.4 Comparison with the published literature

| Published result | Value | This study |
|---|---|---|
| CMS discovery, gamma gamma + 4l (PLB 716 (2012) 30) | m_H = 125.3 +- 0.4 +- 0.5 GeV, 5.0 sigma; 4l channel alone 3.2 sigma | display events: mean 125.4 GeV; 4l counting 3.0 sigma on 50 % of the data |
| CMS H -> 4l Run 1 (PRD 89 (2014) 092007) | 125.6 +- 0.4 +- 0.2 GeV, window 121.5-130.5 | peak bin 124-127 GeV |
| ATLAS + CMS Run 1 (PRL 114 (2015) 191803) | 125.09 +- 0.24 GeV | consistent |
| ATLAS Run 1+2 (PRL 131 (2023) 251802); CMS 4l Run 2 (PRD 111 (2025) 092014); PDG 2025 | 125.11 +- 0.11; 125.04 +- 0.12; 125.20 +- 0.11 GeV | consistent; the public sample cannot resolve 0.1 GeV |
| Open-data H -> 4l example (record 5500, Jomhari et al. 2017) | "about 2 sigma", 11 window events | 10 window events, 3.0 sigma counting |
| CMS dimuon spectrum (record 12342) | all resonances eta to Z, 30 GeV trigger bump | reproduced |
| PDG quarkonium and Z masses | see table 3.2 | 0.12-0.15 % low (quarkonia), 0.3-0.5 % low (Z) |

## 4. The theory being tested

**Resonances as mass peaks.** A particle of mass M decaying to two muons produces a peak
in the invariant mass m = sqrt((E1+E2)^2 - |p1+p2|^2) at M, with intrinsic width Gamma
(natural line shape a Breit-Wigner) convolved with the detector resolution. The quarkonia
have Gamma of keV to 100 keV, far below resolution, so their observed widths measure the
detector. The Z has Gamma = 2.4955 GeV, comparable to resolution, so its line shape is
a Voigt profile (Breit-Wigner convolved with a Gaussian), and the muon pair also radiates
photons (final-state radiation) which pulls the dimuon peak below the pole by a few
hundred MeV when the photon is not added back. That is why the Z shows a larger and
model-dependent offset (0.3-0.5 %) than the quarkonia (0.15 %).

**Quarkonium spectroscopy.** J/psi and psi(2S) are the 1S and 2S c cbar states;
Upsilon(1S, 2S, 3S) the b bbar states. Their splittings (562.6 MeV between 1S and 2S of
the Upsilon, 894.8 MeV to the 3S) are fixed by QCD and are used here as constraints: the
three-peak fit floats only the 1S mass and one resolution parameter and still describes
all three peaks, a non-trivial check of both the physics and the momentum scale.

**The Higgs boson in four leptons.** In the Standard Model a 125 GeV Higgs is produced
at 8 TeV mainly by gluon fusion (sigma about 19 pb, 22 pb for all modes). It decays to
ZZ with branching fraction 2.6 %; since m_H < 2 m_Z one Z is on shell and the other far
off shell, giving the Z1 ~ 90 GeV, Z2 ~ 15-45 GeV pattern of the table in 3.1. Each Z
decays to e e, mu mu or tau tau with 3.4 % each, so BR(H -> ZZ -> 4l) is 1.24 x 10^-4
for l = e, mu and about 2.8 x 10^-4 including taus. The simulation cross section used,
0.0065 pb, is sigma(H) x BR(4l, l = e, mu, tau). The Higgs width (4.1 MeV) is negligible,
so the four-lepton peak width is pure resolution, here about 1.5 GeV (the 7 events in one
3 GeV bin).

**The background.** Continuum qq -> ZZ and Z gamma* -> 4l produce the same final state
with a smooth mass spectrum plus the Z -> 4l peak near 91 GeV (a single Z decaying with
an internal conversion). The simulation cross sections (0.077 pb for ZZ -> 4mu and 4e,
0.18 pb for 2e2mu) are NLO values scaled by 1.386 to account for the gg -> ZZ
contribution. The 85-97 GeV control region tests this normalisation independently of
the signal window: 32 observed vs 27.9 expected.

**Expected yields.** L x sigma x BR = 11580 pb^-1 x 0.0065 pb = 75 Higgs -> 4l (e, mu,
tau) events produced in the public sample; 44 % of them are in e/mu-only final states;
the selection keeps 5.51, i.e. an acceptance times efficiency of 16.5 % for e/mu final
states. The CMS discovery analysis expected 7.6 signal events in 110-160 GeV in the full
2012 sample with its more efficient identification, consistent with 5.5 in 120-130 GeV
from half the data.

**Statistical model.** A counting experiment: N ~ Poisson(B) under the background-only
hypothesis. p = P(N >= 10 | 3.06) = 0.0013 converts to Z = 3.0 sigma through the standard
normal quantile. The expected significance uses the Asimov formula
Z = sqrt(2((S+B) ln(1+S/B) - S)) = 2.58 sigma. No systematic uncertainties (luminosity,
cross sections, efficiencies, momentum scale) are included; with them the significance
would drop somewhat. The discovery paper's 3.2 sigma in this channel used the full sample
and a matrix-element kinematic discriminant, not a plain count.

## 5. The calculations, from raw data to inference

### 5.1 Reading the data

* `.ig` display files are zip archives of one JSON document per event. The JSON is
  non-standard (parentheses for vectors, single quotes, bare `nan`); it is repaired by
  the same substitutions the display applies (`tools/iglib.py`). Each collection comes
  with a `Types` header naming its columns; objects are rows.
* NanoAOD files are ROOT TTrees read with `uproot` in 200 MB chunks into `awkward`
  jagged arrays, so the 14 GiB are processed in under 1 GB of memory and about ten
  minutes per pass.

### 5.2 Four-vectors and masses

From the stored (pT, eta, phi) and the lepton mass m:

    px = pT cos(phi),  py = pT sin(phi),  pz = pT sinh(eta),  E = sqrt(px^2 + py^2 + pz^2 + m^2)

with m_mu = 105.66 MeV, m_e = 0.511 MeV. For any set of leptons
m = sqrt((sum E)^2 - |sum p|^2). For two massless particles this reduces to
m^2 = 2 pT1 pT2 (cosh(eta1 - eta2) - cos(phi1 - phi2)), which is what the unit tests use
to construct events with a chosen mass.

### 5.3 Selection and pairing (H -> 4l)

Transcribed from the reference skim (record 12360):

| Step | 4mu | 4e | 2mu2e |
|---|---|---|---|
| Multiplicity | exactly 4 muons, 2 positive and 2 negative | exactly 4 electrons, 2 + 2 | exactly 2 muons and 2 electrons, net charge 0 per flavour |
| Kinematics | pT > 5 GeV, abs(eta) < 2.4 | pT > 7 GeV, abs(eta) < 2.5 | both |
| Isolation | abs(pfRelIso04) < 0.40 | abs(pfRelIso03) < 0.40 | both |
| Impact parameter | abs(dxy) < 0.5 cm, abs(dz) < 1 cm, sqrt(dxy^2+dz^2)/sqrt(dxyErr^2+dzErr^2) < 4 | same | same |
| pT threshold | none beyond the above | none | one flavour pair with pT > 20 and > 10 GeV |
| Pairing | Z1 = opposite-sign pair closest to 91.2 GeV; Z2 = the other two | same | Z1 = flavour pair closer to 91.2 GeV |
| Separation | dR > 0.02 within each Z pair | same | same |
| Mass windows | 40 < m(Z1) < 120, 12 < m(Z2) < 120 GeV | same | same |

The `abs()` on the isolation is essential: the files encode "no value" as -999, which
passes a one-sided cut. Without it the 2mu2e channel contained 111 window events (Z ->
mumu with two fake electrons) instead of 5. The unit test `tier2/test_h4l_selection.py`
now covers nine such cases.

### 5.4 Normalisation of simulation

    w = L x sigma x k / N_generated

| Sample | sigma [pb] | k | N_generated | w per event |
|---|---|---|---|---|
| SMHiggsToZZTo4L | 0.0065 | 1.0 | 299,973 | 2.509 x 10^-4 |
| ZZTo4mu | 0.077 | 1.386 | 1,499,064 | 8.244 x 10^-4 |
| ZZTo4e | 0.077 | 1.386 | 1,499,093 | 8.244 x 10^-4 |
| ZZTo2e2mu | 0.18 | 1.386 | 1,497,445 | 1.929 x 10^-3 |

with L = 11,580 pb^-1. Expected yields are the weighted sums of selected simulated events
in the same bins as the data.

### 5.5 Fitting the dimuon resonances

Each fine histogram is converted to a density (counts per GeV) with Poisson errors and
fitted by least squares (scipy `curve_fit`):

| Peak | Signal model | Background | Free parameters |
|---|---|---|---|
| J/psi, psi(2S) | Gaussian | linear | yield, mass, sigma, 2 background |
| Upsilon triplet | three Gaussians; m(2S) = m(1S) + 562.6 MeV, m(3S) = m(1S) + 894.8 MeV; sigma scales with mass | linear | three yields, m(1S), sigma, 2 background |
| Z | Voigt profile: Breit-Wigner of fixed width 2.4955 GeV convolved with a Gaussian | exponential (or linear) | yield, pole, sigma, 2 background |

The Z pole is reported with its spread over four windows and two background models
(174 MeV) because the fit function has no component for final-state radiation; the
model-free peak position (parabola through the three highest bins, 90.87 GeV) lies inside
that spread.

### 5.6 From yields to inference

1. Count data in 120-130 GeV: N = 10.
2. Sum weighted ZZ simulation in the same bins: B = 3.06; sum Higgs simulation: S = 5.51.
3. Check B where there is no signal: 85-97 GeV gives 32 vs 27.9 (Poisson probability of
   >= 32 given 27.9 is 0.24); 130-181 GeV gives 25 vs 18.6.
4. p-value: P(N >= 10 | Poisson(3.06)) = 1.27 x 10^-3, Z = 3.02 sigma; expected 2.58 sigma.
5. Identify the candidates: 9 of the 10 are the display's events with identical masses;
   the one new 4e event (run 194912, event 1149504856, 124.81 GeV) and the two display
   events lost are explained by the absence of lepton identification in the NanoAOD skim.

### 5.7 Validation of the code path

| Test | Result |
|---|---|
| Hand-built events (clean 4mu, 2mu2e vs 4mu routing, Z2 < 12 GeV, wrong charge, pT rule, isolation 0.6, isolation -999, mass value) | 9 of 9 pass |
| Synthetic NanoAOD with Gaussian resonances at PDG masses | J/psi recovered to 0.1 MeV, Upsilon to 0.4 MeV, Z to 7 MeV |
| Real Higgs simulation alone | 5.96 expected events in window before the isolation fix, 5.51 after; peak bin 124-127 GeV |
| Real data, 2mu2e before the isolation fix | 111 window events (rejected as unphysical, traced to -999 values) |
| Reference package's own plots (record 12360) | about a dozen window events in three channels, 2mu2e largest; consistent with 10 |

## 6. What is and is not established

Established by this study with the public data:

* The CMS 2012 dimuon spectrum and all its resonances, with masses at the 0.15 % level
  and resolutions matching the detector papers.
* A Higgs-like excess in four leptons at 124-127 GeV of 3.0 sigma (counting) on 50 % of
  the 2012 data, with a background model validated in two control regions, and the
  identity of the excess events with those CMS placed in its public event display.
* The display's Higgs file is the CERN Open Data record 5200 file, byte for byte.

Not established here, and not establishable with this data at this scale:

* A mass measurement better than about 1 GeV (needs calibration, full statistics and a
  fit rather than a count).
* The 5 sigma discovery (needs the full 2011+2012 sample, the diphoton channel and
  kinematic discriminants), spin-parity, couplings, width.
* Any statement about H -> gamma gamma, Bs -> mu mu, top or W properties, or exotics from
  the display files; those need the full AOD datasets and the CMSSW tool-chain.
