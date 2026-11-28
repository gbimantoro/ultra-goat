#!/usr/bin/env python3
"""Load yiwen-song/PaperWritingBench and print a summary.

Verified against HF (2026-11): test split, 200 rows,
columns = [venue, id, num_figures, num_tables, paper_dir].

Usage:
  python load_paperwritingbench.py            # summary
  python load_paperwritingbench.py --id ID    # one paper's metadata
"""
import argparse
import json
import sys
from collections import Counter

from datasets import load_dataset

HF_ID = "yiwen-song/PaperWritingBench"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", help="paper id (e.g. cvpr2025_1ca5e1b7d4)")
    args = ap.parse_args()

    ds = load_dataset(HF_ID)
    test = ds["test"]
    rows = list(test)

    venues = Counter(r["venue"] for r in rows)
    print(f"splits: {list(ds.keys())} | rows: {len(rows)}")
    print(f"columns: {test.column_names}")
    print(f"venues: {dict(venues)}")
    figs = [r["num_figures"] for r in rows]
    tabs = [r["num_tables"] for r in rows]
    print(f"figures: min={min(figs)} max={max(figs)} | "
          f"tables: min={min(tabs)} max={max(tabs)}")

    if args.id:
        match = next((r for r in rows if r["id"] == args.id), None)
        if not match:
            print(f"id not found: {args.id}", file=sys.stderr)
            sys.exit(1)
        print(json.dumps(match, indent=2))
        print("\npaper_dir paths point INSIDE datasets.zip "
              "(download separately from the HF dataset page):")
        print(f"  {match['paper_dir']}/")


if __name__ == "__main__":
    main()
