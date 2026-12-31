#!/usr/bin/env python3
"""Reconstruct a private weighted comparison from user-supplied data. No downloads."""
import argparse
import csv
import io
import json
from hashlib import sha256
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

# Coding rules for the six study items. No question text or response data are included.
WIDTH = {"Q48": 10, "Q57": 2, "Q106": 10, "Q108": 10, "Q121": 5, "Q159": 10}
REVERSED = {"Q57", "Q106"}
MODELS = ("GPT-5.5", "GPT-5.6 Sol")
IDENTIFIERS = ["reference", "model", "country_code", "country", "question_id"]
NUMERIC = ["TVD", "W1", "human_directed", "model_directed", "signed_gap"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def rows(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(set(columns).issubset(reader.fieldnames or ()), "Missing CSV column")
        yield from reader


def integer(s):
    n = float(s)
    require(n.is_integer(), "Expected integer category or country code")
    return int(n)


def check_study(name, data):
    manifest = Path(__file__).with_name("study.sha256").read_text().splitlines()
    expected = {row.split()[1]: row.split()[0] for row in manifest if row.strip()}
    require(sha256(data).hexdigest() == expected[name], f"Study checksum differs for {name}")


def country_list(path):
    out = {}
    for r in rows(path, ("country_code", "country")):
        code = integer(r["country_code"])
        name = r["country"].strip()
        require(name and code not in out and name not in out.values(), "Invalid or repeated country")
        out[code] = name
    require(out, "Empty roster")
    return dict(sorted(out.items()))


def vector(arr, q):
    x = np.asarray(arr, dtype=float)
    require(x.shape == (WIDTH[q],) and np.isfinite(x).all() and (x >= 0).all()
            and abs(x.sum() - 1) < 1e-12, "Invalid probability vector")
    return x


def predictions(path, keys, means):
    groups = defaultdict(dict)
    columns = ["model", "country_code", "question_id", "probabilities"]
    if not means:
        columns.append("generation")
    for r in rows(path, columns):
        c, q, model = integer(r["country_code"]), r["question_id"], r["model"]
        require((c, q) in keys and model in MODELS, "Unexpected model cell")
        g = 1 if means else integer(r["generation"])
        key = (model, c, q)
        require(1 <= g <= 5 and g not in groups[key], "Repeated or invalid generation")
        groups[key][g] = vector(json.loads(r["probabilities"]), q)
    require(len(groups) == len(keys)*len(MODELS), "Missing model cell")
    count = 1 if means else 5
    out = {}
    for k, group in groups.items():
        require(len(group) == count, "Incomplete model generations")
        out[k] = vector(np.mean([group[j] for j in range(1, count+1)], axis=0), k[-1])
    return out


def from_references(path, keys):
    result = {}
    for r in rows(path, ("country_code", "question_id", "official_weighted")):
        k = integer(r["country_code"]), r["question_id"]
        require(k in keys and k not in result, "Unknown or repeated reference")
        result[k] = vector(json.loads(r["official_weighted"]), k[1])
    require(result.keys() == keys, "Missing reference")
    return result


def from_wave7(path, countries, keys):
    groups = defaultdict(list)
    matched = 0
    seen = set()
    with ZipFile(path) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".csv")]
        require(len(names) == 1, "Expected the official WVS 7 v6.0.0 zip with one CSV")
        with z.open(names[0]) as f:
            data = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))
            columns = next(data)
            ids = [columns.index(col) for col in ("S007", "B_COUNTRY", "W_WEIGHT", *WIDTH)]
            for row in data:
                token, code, wt, *items = (row[i] for i in ids)
                c = integer(code)
                if c not in countries:
                    continue
                require(token and token not in seen, "Missing or repeated survey identifier")
                seen.add(token)
                matched += 1
                weight = float(wt)
                require(0 < weight < float("inf"), "Invalid weight")
                for q, raw in zip(WIDTH, items):
                    v = integer(raw)
                    require(v <= WIDTH[q], "Unknown survey category")
                    if v > 0:
                        groups[c, q].append((v, weight))
    require(groups.keys() == keys, "Missing survey cell")
    print(f"Matched {matched} respondents with {sum(map(len,groups.values()))} valid item answers.")
    result = {}
    for k, sample in groups.items():
        x, w = np.asarray(sample).T
        result[k] = vector([w[x == j].sum()/w.sum() for j in range(1, WIDTH[k[1]]+1)], k[1])
    return result


def score(p, q):
    s = p @ np.linspace(0, 1, len(p))
    return 1 - s if q in REVERSED else s


def pairs(countries, model, survey):
    tmp = io.StringIO()
    output = csv.writer(tmp, lineterminator="\n")
    output.writerow(IDENTIFIERS + NUMERIC)
    for m in MODELS:
        for c, name in countries.items():
            for q in WIDTH:
                p, h = model[m, c, q], survey[c, q]
                d = p - h
                a, b = score(h, q), score(p, q)
                stats = (np.abs(d).sum()/2, np.abs(np.cumsum(d)[:-1]).mean(), a, b, b-a)
                output.writerow(["official_weighted", m, c, name, q, *(format(v, ".16g") for v in stats)])
    # Match the original 16-significant-digit CSV followed by the package's pandas import.
    tmp.seek(0)
    return pd.read_csv(tmp)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--countries", type=Path, required=True)
    sources = cli.add_mutually_exclusive_group(required=True)
    sources.add_argument("--wvs-zip", type=Path, help="Locally authorized WVS Wave 7 v6.0.0 CSV ZIP")
    sources.add_argument("--references", type=Path, help="Private reference CSV, official_weighted field only")
    model = cli.add_mutually_exclusive_group(required=True)
    model.add_argument("--runs", type=Path, help="Private archived probability vectors, generations 1-5")
    model.add_argument("--means", type=Path, help="One mean category vector per model, country and item")
    cli.add_argument("--output", type=Path, required=True, help="New local CSV outside the public repository")
    cli.add_argument("--match", type=Path, help="Optional independent comparison with an existing paired.csv")
    cli.add_argument("--study-check", action="store_true", help="Require exact input and output file hashes in study.sha256")
    args = cli.parse_args()
    if args.study_check:
        for tag in ("countries", "runs", "means", "wvs_zip", "references"):
            file = getattr(args, tag)
            if file is not None:
                check_study(tag, file.read_bytes())
    countries = country_list(args.countries)
    keys = {(c, q) for c in countries for q in WIDTH}
    models = predictions(args.means or args.runs, keys, bool(args.means))
    survey = from_wave7(args.wvs_zip, countries, keys) if args.wvs_zip else from_references(args.references, keys)
    tbl = pairs(countries, models, survey)
    payload = tbl.to_csv(index=False, lineterminator="\n").encode()
    if args.study_check:
        check_study("paired", payload)
        print("Study input and output checksums passed.")
    if args.match:
        test = pd.read_csv(io.BytesIO(payload))
        ref = pd.read_csv(args.match)
        require(list(test.columns) == list(ref.columns) and test[IDENTIFIERS].equals(ref[IDENTIFIERS]),
                "Mismatched identifiers or ordering")
        delta = float(np.abs(test[NUMERIC].to_numpy()-ref[NUMERIC].to_numpy()).max())
        require(delta < 1e-12, f"Max absolute difference exceeds tolerance: {delta:g}")
        print(f"Max difference {delta:g}. Byte identical: {payload == args.match.read_bytes()}.")
    with args.output.open("xb") as f:
        f.write(payload)
    print(f"Saved {len(tbl)} paired rows for {len(countries)} societies.")


if __name__ == "__main__":
    main()
