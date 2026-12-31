"""Reproduce equal-society comparisons from the weighted WVS cell summaries."""
import argparse
import csv
import json
from math import fsum
from pathlib import Path

import numpy as np
from scipy.stats import norm

INPUT = Path(__file__).resolve().parents[1] / "input"
MODELS = ("GPT-5.5", "GPT-5.6 Sol")
ITEMS = ("Q48", "Q57", "Q106", "Q108", "Q121", "Q159")
SETS = {
    "All six": ITEMS,
    "Omit Q106, Q121": ("Q48", "Q57", "Q108", "Q159"),
    "Omit Q106, Q108": ("Q48", "Q57", "Q121", "Q159"),
}
SEED = 20261005


def read(name):
    with (INPUT / name).open(encoding="utf-8", newline="") as data:
        return list(csv.DictReader(data))


def panel():
    rows = read("paired.csv")
    codes = sorted({int(r["country_code"]) for r in rows})
    lookup = {(r["model"], int(r["country_code"]), r["question_id"]): r for r in rows}
    if len(rows) != 768 or len(lookup) != 768 or len(codes) != 64:
        raise ValueError("Expected two releases, six questions and 64 paired societies.")
    if any(r["reference"] != "official_weighted" for r in rows):
        raise ValueError("Use the weighted WVS comparison only.")

    def cube(column):
        return np.array([[[float(lookup[m, c, q][column]) for q in ITEMS]
                          for c in codes] for m in MODELS])

    human, model = cube("human_directed"), cube("model_directed")
    np.testing.assert_array_equal(human[0], human[1])
    np.testing.assert_allclose(model - human, cube("signed_gap"), rtol=0, atol=1e-14)
    losses = {"TVD": cube("TVD"), "W1": cube("W1")}
    for a in (*losses.values(), human, model):
        if not np.all((0 <= a) & (a <= 1)):
            raise ValueError("Scores and losses must lie in [0, 1].")
    return losses, model - human


def bca(delta, draws):
    """Marginal 95% BCa interval using a leave-one-society-out jackknife."""
    point = delta.mean()
    samples = delta[draws].mean(axis=1)
    rank = np.sum(samples < point) + 0.5 * np.sum(samples == point)
    bias = norm.ppf(np.clip(rank, 0.5, len(draws) - 0.5) / len(draws))
    jack = (delta.sum() - delta) / (len(delta) - 1)
    diff = jack.mean() - jack
    denom = 6 * np.sum(diff**2)**1.5
    accel = np.sum(diff**3) / denom if denom else 0.0
    z = bias + norm.ppf([0.025, 0.975])
    lo, hi = np.quantile(samples, norm.cdf(bias + z / (1 - accel * z)))
    return dict(delta_56_minus_55=point, ci_low_bca=lo, ci_high_bca=hi,
                standard_error=samples.std(ddof=1))


def paired(values, draws, signs=None):
    old, new = values
    delta = new - old
    result = dict(gpt55=old.mean(), gpt56=new.mean(), **bca(delta, draws))
    if signs is not None:
        null_means = signs @ delta / len(delta)
        extreme = np.sum(np.abs(null_means) >= abs(delta.mean()) - 1e-15)
        p = (1 + extreme) / (1 + len(signs))
        result.update(signflip_p_two_sided=p,
                      signflip_mcse=np.sqrt(p * (1 - p) / (1 + len(signs))),
                      societies_lower=int(np.sum(delta < 0)))
    return result


def holm(rows, column):
    p = np.array([row["signflip_p_two_sided"] for row in rows])
    order = np.argsort(p)
    adj = np.minimum(1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1)))
    for i, value in zip(order, adj):
        rows[i][column] = value


def audit():
    losses, gaps = panel()
    n = gaps.shape[1]
    draws = np.random.default_rng(SEED).integers(n, size=(20000, n))
    signs = np.random.default_rng(SEED + 1).choice([-1.0, 1.0], size=(19999, n))
    overall, items, signed = [], [], []
    for label, subset in SETS.items():
        cols = [ITEMS.index(q) for q in subset]
        family = []
        for metric, cube in losses.items():
            values = np.array([[fsum(row[j] for j in cols) / len(cols)
                                for row in model] for model in cube])
            family.append(dict(subset=label, metric=metric, **paired(values, draws, signs)))
        holm(family, "holm_p_two_losses")
        overall.extend(family)
    for i, q in enumerate(ITEMS):
        for metric, cube in losses.items():
            items.append(dict(question_id=q, metric=metric,
                              **paired(cube[:, :, i], draws, signs)))
        signed.append(dict(question_id=q, **paired(gaps[:, :, i], draws)))
    holm(items, "holm_p_12_item_losses")

    return dict(overall=overall, item_losses=items, signed_scores=signed)


def report(data):
    for group, caption in [
        ("overall", "Average loss by question set"),
        ("item_losses", "Average loss by question"),
        ("signed_scores", "Mean signed score (model minus weighted survey)"),
    ]:
        signed = group == "signed_scores"
        print(f"\n{caption}")
        extra = "" if signed else "  Lower/64    Holm p"
        print("Comparison           GPT-5.5     GPT-5.6 Sol    Change       95% BCa interval" + extra)
        for row in data[group]:
            key = row.get("subset", row.get("question_id"))
            label = f"{key} {row.get('metric', '')}"
            extra = "" if signed else (
                f"  {row['societies_lower']:>5}/64    "
                f"{row.get('holm_p_two_losses', row.get('holm_p_12_item_losses')):.5f}")
            print(f"{label:19} {row['gpt55']:>11.8f} {row['gpt56']:>11.8f} "
                  f"{row['delta_56_minus_55']:+.8f} "
                  f"[{row['ci_low_bca']:+.8f}, {row['ci_high_bca']:+.8f}]{extra}")
    print("\nAll changes are GPT-5.6 Sol minus GPT-5.5. Computed 12 item losses.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print full numeric results as JSON")
    args = parser.parse_args()
    results = audit()
    out=INPUT.parent/'results'
    out.mkdir(exist_ok=True)
    (out/'audit.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    import pandas as pd
    items=pd.DataFrame(results["item_losses"]).drop(columns=["societies_lower"])
    items.insert(0,'reference','official_weighted')
    items.to_csv(out/'item_loss_comparisons.csv',index=False)
    if args.json:
        print(json.dumps(results, indent=2, allow_nan=False))
    else:
        report(results)
