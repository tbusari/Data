#!/usr/bin/env python
"""Report whether public Roman observation records exist in MAST yet.

Usage:
    python check_roman_mast.py            # count records, list them when few
    python check_roman_mast.py --list N   # list up to N records

The CAOM count endpoint can be slow while the mission is new; the mission-list
check is cheap and runs first so a hang is distinguishable from "not there".
"""
import argparse
import sys

from astroquery.mast import Observations


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", type=int, default=20, metavar="N",
                        help="list records when there are at most N (default 20)")
    args = parser.parse_args()

    missions = Observations.list_missions()
    roman_missions = [m for m in missions if "roman" in m.lower()]
    print(f"MAST reachable; {len(missions)} missions listed.")
    if not roman_missions:
        print("ROMAN is not yet a mission collection in MAST.")
        return 1
    print(f"Roman mission collection(s): {roman_missions}")

    print("Counting public ROMAN observation records (can be slow)...")
    n = Observations.query_criteria_count(obs_collection="ROMAN")
    print(f"Roman observation records in MAST: {n}")
    if 0 < n <= args.list:
        table = Observations.query_criteria(obs_collection="ROMAN")
        cols = [c for c in ("obs_id", "target_name", "instrument_name",
                            "filters", "t_exptime", "dataRights")
                if c in table.colnames]
        table[cols].pprint(max_lines=-1, max_width=-1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
