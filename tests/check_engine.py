"""Run from the repository root, using Node and the research requirements.

    python -B tests/check_engine.py space/engine.js

The only example scores used are the three fictional communities already in
the offline teaching tool. No licensed inputs or private study files are read.
"""
from pathlib import Path
import json
import os
import subprocess
import sys

import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
from mechanism import eq, nearest, dynamics
from allocations import ITEMS, fit, priority, shares

JS = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const context = {};
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), context);
const {analyze, path, frontier, communities, items} = context.Ethos;
const teaching = fs.readFileSync('EthosGPT-Lab.html', 'utf8');
const literal = teaching.split('const EXAMPLES=')[1].split(';')[0];
const original = vm.runInNewContext(literal);
assert.equal(JSON.stringify(communities), JSON.stringify(original));
assert.equal(communities.length, 3);
assert.equal(frontier.length, 201);
assert.throws(() => analyze(-1));
assert.throws(() => analyze(0, -1));
assert.throws(() => analyze(1, 1.01));
assert.throws(() => analyze(0, NaN));
for (const bad of [[0,0,0],[1,1,1],[.2,.8],[-.1,.1,1],[.4,NaN,.6]]) {
  assert.throws(() => analyze(0, .5, bad));
}
const cases = [];
for (const i of [0,1,2]) {
  for (const w of [0,.5,1]) {
    const a = analyze(i,w,[.36,.18,.46]);
    if (w === .5 && i === 0) assert.ok(a.fit);
    if (w === .5 && i !== 0) assert.equal(a.fit,null);
    assert.equal(JSON.stringify(analyze(i,w).custom), JSON.stringify(a.new));
    cases.push(a);
  }
}
const curves = [];
const recorded = new Set();
function sample(p) {
  if (recorded.has(p.shares.join(','))) return;
  recorded.add(p.shares.join(','));
  const samples = path(p);
  assert.equal(samples.length,101);
  assert.equal(samples[0].hi,8);
  assert.equal(samples[0].lo,8);
  assert.ok(samples.every(({t,hi,lo,growth,output},i) =>
    t === i && hi >= 0 && hi <= 100 && lo >= 0 && lo <= 100 &&
    growth >= 0 && output > 0 && Number.isFinite(output)));
  curves.push([p.shares,samples.map(u=>[u.t,u.output,u.hi,u.lo,u.growth])]);
}
for (const i of [0,1,2]) {
  const a = analyze(i,.5,[.36,.18,.46]);
  for (const name of ['old','new','survey','fit','gain','custom','pair']) {
    if (a[name]) sample(a[name]);
  }
}
for (const s of [[0,0,1],[0,1,0],[1,0,0],[.01,.01,.98]]) {
  sample(analyze(0,.5,s).custom);
}
const frontierPoints = frontier.map(p => [...p.shares, ...p.y, p.gap]);
process.stdout.write(JSON.stringify({communities,items,cases,curves,frontierPoints}));
"""


def main(file):
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise ValueError("Run this check with Python assertions enabled.")
    result = json.loads(subprocess.check_output(["node", "-e", JS, str(file)], text=True))
    verify_results(result)


def verify_results(result):
    """Compare results from Node or the live browser with the same Python reference."""
    assert tuple(result["items"]) == ITEMS
    plans = 0
    for case in result["cases"]:
        scores = np.asarray(result["communities"][case["index"]]["scores"])
        weight = case["weight"]
        prior = priority(scores, weight)
        s = shares(prior)
        two_items = np.r_[scores[1, :4], scores[2, 4:]]
        correct = {
            "survey": s[0], "old": s[1], "new": s[2], "custom": [.36, .18, .46],
            "pair": shares(priority(two_items, weight)), "gain": [.49, .17, .34],
        }
        try:
            correct["fit"] = fit(s[1], s[2], prior[2])
        except ValueError:
            assert case["fit"] is None
        for key, budget in correct.items():
            p = case[key]
            assert p is not None
            estimates = {"survey": scores[0], "old": scores[1], "pair": two_items}.get(key, scores[2])
            np.testing.assert_allclose(p["scores"], estimates, atol=1e-14, rtol=0)
            np.testing.assert_allclose(p["priorities"], priority(estimates, weight), atol=1e-14, rtol=0)
            assert abs(p["error"] - abs(estimates - scores[0]).mean()) < 1e-14
            np.testing.assert_allclose(p["shares"], budget, atol=1e-11, rtol=0)
            expected = eq(*budget[1:])
            np.testing.assert_allclose(p["y"], expected, atol=1e-10, rtol=0)
            assert abs(p["gap"] - (expected[1] - expected[2])) < 1e-10
            full = eq(*budget[1:], full=True)
            for field in ("n", "chi", "lam", "sigma", "a", "cap", "m", "V"):
                assert abs(p[field] - full[field]) < 1e-10
            assert abs(nearest(expected)[-1] - p["dist"]) < 2e-7
            foot = p["nearestShares"]
            assert foot[1] == 0 and abs(sum(foot) - 1) < 1e-12
            np.testing.assert_allclose(p["nearest"], eq(*foot[1:]), atol=1e-10, rtol=0)
            plans += 1
    edge = np.asarray(result["frontierPoints"])
    np.testing.assert_allclose(edge[:, 0], np.linspace(0, 1, len(edge)), atol=1e-12, rtol=0)
    np.testing.assert_allclose(edge[:, 1], 0, atol=1e-12, rtol=0)
    np.testing.assert_allclose(edge[:, :3].sum(axis=1), 1, atol=1e-12, rtol=0)
    expected = eq(edge[:, 1], edge[:, 2])
    np.testing.assert_allclose(edge[:, 3:6], expected, atol=1e-10, rtol=0)
    np.testing.assert_allclose(edge[:, 6], expected[:, 1] - expected[:, 2], atol=1e-10, rtol=0)
    print(f"PASS. {plans} plans and {len(edge)} frontier points agree with Python.")
    largest_error = np.zeros(5)
    for s, path in result["curves"]:
        expected = dynamics(s)[::200]
        largest_error = np.maximum(largest_error, abs(expected - path).max(axis=0))
        np.testing.assert_allclose(path, expected, atol=2e-5, rtol=0)
    print(f"PASS. {len(result['curves'])} transition paths at 101 dates checked against SciPy.")
    print("Maximum absolute error in time, output, high risk, low risk and growth:", largest_error)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "space" / "engine.js")
