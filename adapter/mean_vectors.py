#!/usr/bin/env python3
"""Create a local, private file of mean model probabilities under the six-item design."""
import argparse
import csv
import json
from pathlib import Path

from rebuild_pairs import country_list, predictions, WIDTH, MODELS


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ("countries", "runs", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    args=cli.parse_args()
    countries=country_list(args.countries)
    model=predictions(args.runs, {(c, q) for c in countries for q in WIDTH}, means=False)
    with args.output.open("x", encoding="utf-8", newline="") as stream:
        writer=csv.writer(stream, lineterminator="\n")
        writer.writerow(["model", "country_code", "question_id", "probabilities"])
        for m in MODELS:
            for c in countries:
                for q in WIDTH:
                    writer.writerow([m,c,q,json.dumps(model[m,c,q].tolist(),separators=(",",":"))])
    print(f"Saved {len(model)} mean vectors. Keep private until reuse rights are confirmed.")


if __name__ == "__main__":
    main()
