# Roman (NGR) Observatory — Research Preparation

Preparation package for working with data from NASA's **Nancy Grace Roman Space
Telescope**, ahead of its first-images reveal and the start of science operations.

Facts below were verified against NASA/STScI sources on 2026-12-03.

## Mission status and key dates

| Date | Event |
|---|---|
| 2026-08-30 | Launched on a SpaceX Falcon Heavy from LC-39A, Kennedy Space Center |
| ~early Dec 2026 | Arrival at Sun–Earth L2 (~100 days after launch); commissioning in progress |
| **2026-12-07, 3:30 p.m. EST** | **First images revealed** live from the AGU26 meeting (San Francisco). Streamed via nasa.gov/live; details: [Roman's First Images to be Revealed](https://science.nasa.gov/astrophysics/programs/physics-of-the-cosmos/community/romans-first-images-to-be-revealed/). Media embargo preview at 12 p.m. EST. Images also posted to the Roman website after the event. |
| 2026-12-08 | Roman community forum; commissioning continues |
| 2027-01-01 | Science operations formally begin; first science datasets expected early 2027 |

## Where the data will live

- **MAST** (Barbara A. Mikulski Archive for Space Telescopes, STScI) — the Roman
  archive. Calibrated Level 2 images are produced promptly after downlink
  ("prompt products") and served from MAST soon after observation.
  Docs: [The Roman Archive in MAST](https://roman-docs.stsci.edu/data-handbook/accessing-wfi-data/the-roman-archive-in-mast).
  As of 2026-12-03, `ROMAN` already appears as a mission collection in the MAST
  CAOM service (verified with `astroquery`; see `tools/check_roman_mast.py`).
- **Roman Research Nexus (RRN)** — STScI's cloud platform with Roman software
  pre-installed (`romancal`, Pandeia ETC) and data co-located; the intended way
  to work at survey scale without downloading.
  [Overview](https://www.stsci.edu/contents/newsletters/2026-volume-43-issue-01/join-the-roman-research-nexus-plug-into-a-full-suite-of-resources-and-simulated-data).
- **CaSSI** — MAST's search interface for Roman calibration reference files
  (CRDS copies) and engineering data.
- **IRSA (IPAC)** — hosts the OpenUniverse 2024 simulated Roman + Rubin images
  (also mirrored on AWS S3 under `openuniverse2024/roman/preview/`).

## Data formats and tooling

Roman WFI data are **ASDF** files (not FITS), with data levels L1 (uncalibrated
ramps) → L2 (calibrated rate images, the prompt product) → L3/L4 (mosaics,
catalogs). The Python stack:

| Package | Role |
|---|---|
| `asdf` | File format reader/writer |
| `roman_datamodels` | Schemas and datamodels for WFI products |
| `romancal` | The calibration pipeline (L1→L2); heavy, usually run on the RRN |
| `astroquery.mast` | Programmatic archive queries and downloads |
| STIPS / Pandeia | Scene simulation and exposure-time calculation |

`pip install -r requirements.txt` installs the light client stack
(verified working in this repo's environment: asdf 6.0.0,
roman_datamodels 1.2.0, astroquery 0.4.12).

## Practice data available today

Real data isn't public yet, but format-identical simulations are:

1. **Roman I-Sim practice files** — ASDF products whose metadata and structure
   are *identical to operational Roman data*, conforming to the released WFI
   science-product schemas. Example set: four full-focal-plane exposures
   (18 detectors each), box dither, NGC 6535 field, F106 filter.
   See [Simulated data on the RRN](https://spacetelescope.github.io/roman_notebooks/markdown/simulated-data.html).
2. **OpenUniverse 2024** — simulated Roman (and Rubin) imaging of shared sky
   patches; truth tables, "true" and "calibrated" images, coadds.
   [IRSA overview](https://irsa.ipac.caltech.edu/data/theory/openuniverse2024/overview.html)
   · [paper (arXiv:2501.05632)](https://arxiv.org/abs/2501.05632) — cite if used.

## Day-one checklist (when images/data drop)

1. Run `python tools/check_roman_mast.py` — reports whether public `ROMAN`
   observation records exist in MAST and lists them when few.
2. First images will appear on the Roman website / NASA image galleries before
   archive products do; commissioning data may remain non-public.
3. For real analysis, start from L2 prompt products in MAST; open with
   `roman_datamodels.open()`; validate assumptions against an I-Sim practice
   file first so the code is ready before the download.
4. Consider requesting an RRN account for anything at survey scale.

## Environment note (cloud sessions)

This repo's cloud environment allowlist includes `mast.stsci.edu` and
`irsa.ipac.caltech.edu` (added 2026-12-03) so archive queries and downloads
work from cloud sessions. PyPI is allowed by default.
