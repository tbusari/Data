# ITC Paper Review Package: COTS IRIG-106 PCM Telemetry, Configuration Consistency and Stream Security

Review and proposed rewrite of the Morgan State University / RIT student paper
*"Closing the Configuration Consistency Gap in a COTS IRIG-106 PCM Telemetry System"*
for the International Telemetering Conference, plus a reference implementation of the
security layer the rewrite proposes.

## Contents

| Path | What it is |
|---|---|
| `review/REVIEW.md` | Reviewer report: technical findings ordered by severity, editorial findings, recommendation |
| `review/REWRITE_PLAN.md` | Section-by-section rationale for the rewrite, with `[VERIFY]` items for the team |
| `paper/original/` | The submitted manuscript, untouched |
| `paper/revised/` | Proposed rewrite (`main.tex`, `references.bib`, figures). Red `\needsverify{}` text marks facts the team must confirm |
| `docs/SECURITY_DESIGN.md` | Threat model, frame layout, profiles A and B, ground software path, interaction with the paper's checks |
| `pcmsec/` | Python reference implementation (Ascon-AEAD128 per NIST SP 800-232, frame model, encryptor/decryptor, configuration hash, counter check, link budget, simulator) |
| `tests/` | pytest suite, including the 1089 official Ascon known-answer vectors |
| `results/` | Simulation outputs quoted in the revised manuscript (`tools/run_simulations.sh` regenerates them) |
| `hardware/` | Vendor survey, the encryptor as synthesisable RTL (Amaranth, verified against `pcmsec`, iCE40 numbers), and the carrier board as code (KiCad netlist, stack-up, board skeleton, BOM) |

## Quick start

```bash
pip install cryptography pytest
python -m pytest -q tests
python -m pcmsec.simulate --seconds 2 --profile A --ber 1e-6
python -c "from pcmsec.linkbudget import paper_numbers; print(paper_numbers())"
```

## Building the revised paper

```bash
cd paper/revised && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The revised source uses the same packages as the original plus `tikz` for the frame-layout
figure. No TeX distribution was available in the review environment, so the source was
checked for brace and environment balance (`tools/check_tex.py`) but not compiled; expect
to resolve minor spacing issues on first build.

## Hardware

`hardware/VENDOR_SURVEY.md` records what can be bought (a Curtiss-Wright MESP-100-2 does
this job as a product) and what cannot (a small FPGA module with RS-422 I/O). `hardware/rtl`
holds the encryptor as RTL, simulated bit-exact against the Python reference and
decrypted by the ground software; `hardware/pcb` holds the carrier board as code. See
`hardware/README.md`.

## Status of the security layer

Software-verified: algorithm correctness against official test vectors, round-trip
exactness, rejection of forged/tampered/replayed frames, continuity across dropouts
including a 16-bit counter wrap, detection of ground-side layout skew, overhead and
transition-density figures. RTL for the encryptor
exists and is simulated against the reference (`hardware/rtl`); the carrier board has a
netlist, stack-up and board skeleton but no layout; the TMoIP re-emission path on the
ground PC is not yet written.

## Metamaterial molecule trap (`metatrap/`)

Design study for trapping neutral polar molecules (CaF baseline) in a vacuum
slot between two superconducting capacitive metasurfaces that guide a slow
TE wave. At the critical index n* = c·d_eff/μ_eff (191 for CaF) the AC Stark
and AC Zeeman couplings of one microwave tone are equal; at smaller n_eff the
same balance is set by the detuning ratio, and the balance switches the
standing-wave lattice on and off.

* `metatrap/RESEARCH_THRUST.md` — formal research thrust (claim, literature
  findings from a full-text read of ~200 papers, corrected design basis,
  platform table, three specific aims, risk register, milestones, funding
  calendar, bibliography); `metatrap/references.bib` — BibTeX.
* `metatrap/DESIGN.md` — physics and the first worked design, with a revision
  note giving the corrected baseline (non-resonant Nb/a-Si:H/Nb patch sheet,
  150 µm slot, 51 mW/mm → 100 µK).
* `metatrap/PRIOR_ART_AND_ROADMAP.md` — first-pass survey and staged data plan
  (superseded where it differs from the thrust document).
* `python -m metatrap.design` regenerates `metatrap/results/` figures and
  `design.json`; `python -m metatrap.design_space` regenerates the platform
  comparison `design_space.json`; `tests/test_metatrap.py` has 29 checks.

```bash
pip install numpy scipy matplotlib pytest
python -m pytest -q tests/test_metatrap.py
python -m metatrap.design
python -m metatrap.design_space
```
