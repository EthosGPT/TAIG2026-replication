"""Rebuild and check six local TVD changes per society from the authorized table."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
GEO = ROOT / "figures" / "art" / "geo"
OUTPUT = GEO / "societies.csv"
ITEMS = ["Q48", "Q159", "Q57", "Q121", "Q106", "Q108"]
RELEASES = ["GPT-5.5", "GPT-5.6 Sol"]


def derive():
    """Join public map positions to locally supplied observations by society ID."""
    inputs = ROOT / "input"
    d = pd.read_csv(inputs / "paired.csv", float_precision="round_trip")
    c = pd.read_csv(inputs / "countries.csv", usecols=["country_code", "country", "cultural_region"])
    xy = pd.read_csv(GEO / "positions.csv", float_precision="round_trip")
    if len(d) != 768 or len(c) != 64 or len(xy) != 64:
        raise ValueError("Expected a complete six-item, 64-society paired study.")
    if (set(d.model) != set(RELEASES) or set(d.question_id) != set(ITEMS)
            or not d.reference.eq("official_weighted").all() or not d.TVD.between(0, 1).all()):
        raise ValueError("Check model names, questions, survey reference and distances.")
    m = c.merge(xy, on="country_code", validate="one_to_one").sort_values("country_code")
    m = m.rename(columns={"cultural_region": "region"})
    if len(m) != 64 or m.country.nunique() != 64 or m.isna().any().any():
        raise ValueError("Incomplete or duplicated society information.")
    x = d.pivot(index=["country_code", "country"], columns=["model", "question_id"], values="TVD")
    delta = 100 * (x[RELEASES[1]] - x[RELEASES[0]])
    out = m.merge(delta.reset_index(), on=["country_code", "country"], validate="one_to_one")
    if len(out) != 64 or not np.isfinite(out[ITEMS].to_numpy()).all():
        raise ValueError("Incomplete or mismatched map inputs.")
    return out[["country_code", "country", "map_x", "map_y", "region", *ITEMS]]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="Create or refresh a private map input.")
    args = cli.parse_args()
    data = derive()
    if args.write:
        data.to_csv(OUTPUT, index=False)
    if OUTPUT.exists():
        mapped = pd.read_csv(OUTPUT)
        pd.testing.assert_frame_equal(data, mapped, rtol=0, atol=1e-11)
        print("Verified all map locations, groups and changes against the paired table.")
    else:
        print("Validated map inputs. Use --write to materialize the local table.")


if __name__ == "__main__":
    main()
