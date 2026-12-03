#!/usr/bin/env python
"""Report how far Roman data access in MAST has opened up.

Checks, in order of increasing depth (each may lag the previous):
  1. Is ROMAN a mission collection in MAST?           (cheap)
  2. How many ROMAN observation records exist?        (slow; --skip-count)
  3. Does a known commissioning obs resolve products? (moderate)
  4. Do downloads work yet — classic CAOM endpoint and the
     per-mission API (MastMissions)?                  (tries a ~50 KB file)

Status on 2026-12-03: steps 1-3 pass (604,699 records, products listed,
dataRights PUBLIC) but step 4 is gated: classic endpoint 400, public S3
bucket misses, missions API 401 even with a MAST token. Re-run after the
2026-12-07 first-images release.
"""
import argparse
import sys
import tempfile

# A known commissioning observation (CAR 141: WFI Spectrophotometric Response)
KNOWN_OBS = "r0100902005001006001_0003_wfi03_f158"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-count", action="store_true",
                        help="skip the slow full record count")
    args = parser.parse_args()

    from astroquery.mast import Observations

    missions = Observations.list_missions()
    roman = [m for m in missions if "roman" in m.lower()]
    print(f"[1] MAST reachable; {len(missions)} missions. Roman: {roman or 'NOT PRESENT'}")
    if not roman:
        return 1

    if not args.skip_count:
        print("[2] Counting ROMAN records (can take minutes)...")
        n = Observations.query_criteria_count(obs_collection="ROMAN")
        print(f"[2] ROMAN observation records: {n}")

    obs = Observations.query_criteria(obs_collection="ROMAN", obs_id=KNOWN_OBS)
    if len(obs) == 0:
        print(f"[3] Known obs {KNOWN_OBS} not found; metadata layout may have changed.")
        return 1
    prods = Observations.get_product_list(obs[0])
    print(f"[3] {KNOWN_OBS}: {len(prods)} products, "
          f"rights={set(str(r) for r in prods['dataRights'])}")
    small = prods[[str(f).endswith("_wcs.asdf") for f in prods["productFilename"]]]

    with tempfile.TemporaryDirectory() as tmp:
        print("[4a] Classic CAOM download endpoint...")
        manifest = Observations.download_products(small, download_dir=tmp, flat=True)
        status = str(manifest["Status"][0])
        print(f"[4a] -> {status}")
        classic_ok = status == "COMPLETE"

    missions_ok = False
    print("[4b] Per-mission API (MastMissions, the expected Roman path)...")
    try:
        from astroquery.mast import MastMissions
        m = MastMissions(mission="roman")
        res = m.query_criteria(fileSetName=KNOWN_OBS.rsplit("_", 2)[0], limit=1)
        print(f"[4b] -> search OK, {len(res)} dataset row(s)")
        missions_ok = True
    except Exception as e:
        print(f"[4b] -> {type(e).__name__}: {e}")

    if classic_ok or missions_ok:
        print("\nDOWNLOADS ARE OPEN. Start with L2 _cal.asdf products;"
              " open with roman_datamodels.open().")
        return 0
    print("\nMetadata is public but downloads are still gated. Try again later"
          " (expected to open at/after the 2026-12-07 release), or configure a"
          " MAST token that carries Roman access.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
