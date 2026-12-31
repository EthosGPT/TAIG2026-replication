"""Render poster-style vector panels from the locally rebuilt map table."""
import argparse
import csv
import html
import itertools
import json
import math
import os
import re
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import ndtr, ndtri
HERE = Path(__file__).resolve().parent
with (HERE / 'societies.csv').open(encoding='utf-8') as src:
    roster = sorted(csv.DictReader(src), key=lambda r: int(r['country_code']))
world = json.loads((HERE / 'world.json').read_text(encoding='utf-8'))
land = world['paths']
REGIONS = world['palette']
pts = {r['country']: (float(r['map_x']), float(r['map_y']), r['region']) for r in roster}
names = sorted(pts)
items = ('Q48', 'Q159', 'Q57', 'Q121', 'Q106', 'Q108')
deltas = np.array([[float(r[x]) for x in items] for r in roster])
vals = {r['country']: value for r, value in zip(roster, deltas.mean(axis=1))}
assert len(pts) == 64 and deltas.shape == (64, 6)
assert np.isfinite(deltas).all()
ink = '#12344B'
lower = '#007C78'
higher = '#B34D20'

def init(w, h, title, desc):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Times New Roman, Liberation Serif, serif"><title>{html.escape(title)}</title><desc>{html.escape(desc)}</desc><rect width="{w}" height="{h}" fill="#FFFFFF"/>']

def text(x, y, label, size=23, c=ink, weight='bold', anchor='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{c}">{html.escape(label)}</text>'

def marker(x, y, v, scale=1):
    if v < 0:
        return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{5.4 * scale:.2f}" fill="{lower}" stroke="#FFFFFF" stroke-width="1.15"/>'
    return f'<path d="M{x:.2f} {y - 6.9 * scale:.2f}L{x + 6.75 * scale:.2f} {y + 5.0 * scale:.2f}H{x - 6.75 * scale:.2f}Z" fill="{higher}" stroke="#FFFFFF" stroke-width="1.1" stroke-linejoin="round"/>'

def star(x, y, r=13):
    pts = [(x + math.cos(math.pi * i / 5 - math.pi / 2) * r * f, y + math.sin(math.pi * i / 5 - math.pi / 2) * r * f) for i, f in enumerate([1, 0.44] * 5)]
    d = 'M' + 'L'.join((f'{x:.2f} {y:.2f}' for x, y in pts)) + 'Z'
    return f'<path d="{d}" fill="#FFFFFF" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round"/>'

def line(a, b, style):
    return f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" {style}/>'

def background(s, by_region):
    """Project the land paths at the same scale as the roster.
    Omit Antarctica in the change map to leave space for a legend.
    """
    scale = 3.58 if by_region else 3.71

    def trans(x, y):
        return (360 + scale * (x - 135.412992), 3.6 + scale * (y - 130.717113))
    for p in land:
        nums = [float(x) for x in re.findall('-?\\d+(?:\\.\\d+)?', p)]
        if not by_region and min(nums[1::2]) > 210:
            continue
        pairs = [trans(x, y) for x, y in zip(nums[::2], nums[1::2])]
        d = 'M' + ' '.join((f'{x:.1f},{y:.1f}' for x, y in pairs)) + 'Z'
        s.append(f'<path d="{d}"/>')
    s.append('</g>')
    coords = np.array([trans(*pts[k][:2]) for k in names])
    target = np.full(64, 5.65) if by_region else np.array([5.64 if vals[k] < 0 else 6.41 for k in names])
    return (coords, separate(coords, target))

def separate(coords, target):
    """Move overlapping symbols as little as possible while preserving the original coordinates in metadata."""
    idx = np.array([(a, b) for a, b in itertools.combinations(range(64), 2) if np.linalg.norm(coords[a] - coords[b]) < 32])
    i, j = idx.T

    def objective(z):
        d = z.reshape(-1, 2) - coords
        return ((d * d).sum(), 2 * d.ravel())

    def cond(z):
        c = z.reshape(-1, 2)
        return ((c[i] - c[j]) ** 2).sum(axis=1) - (target[i] + target[j] + 0.15) ** 2

    def jac(z):
        c = z.reshape(-1, 2)
        mat = np.zeros((len(idx), 64, 2))
        mat[np.arange(len(idx)), i, :] = 2 * (c[i] - c[j])
        mat[np.arange(len(idx)), j, :] = -2 * (c[i] - c[j])
        return mat.reshape(len(idx), -1)
    res = minimize(objective, coords.ravel(), method='SLSQP', jac=True, constraints={'type': 'ineq', 'fun': cond, 'jac': jac}, tol=1e-08)
    assert res.success, res.message
    coords2 = res.x.reshape(-1, 2)
    assert np.linalg.norm(coords2 - coords, axis=1).max() < 7
    return coords2

def change_map(out):
    """Mean signed TVD changes for equal question weights."""
    s = init(720, 335, 'Change in mean total variation distance across 64 societies', 'New release minus earlier release. Dots mark lower error and triangles mark higher error. Survey responses are weighted within each society. Locations are approximate. Nearby marks are gently separated for readability. Natural Earth 1:110m outlines, public domain. Historical geography retained, no boundary interpretation intended.')
    s.append('<g id="world_110m" fill="#E3EBF1" stroke="#B4C5D0" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round" fill-rule="evenodd">')
    coords, coords2 = background(s, False)
    s.append('<g id="societies-weighted">')
    for k, (x, y), (tx, ty) in zip(names, coords2, coords):
        slug = re.sub('[^a-z0-9]+', '-', k.lower()).strip('-')
        v = vals[k]
        s.append(f'<g id="sample-{slug}" data-x="{tx:.2f}" data-y="{ty:.2f}" data-delta-tvd="{v / 100:.10f}"><title>{html.escape(k)} · Δ TVD {v / 100:+.5f}</title>{marker(x, y, v)}</g>')
    s.append('</g>')
    nl = sum((x < 0 for x in vals.values()))
    nh = sum((x > 0 for x in vals.values()))
    assert nl == 41 and nh == 23
    s.append('<g id="direction-key">')
    s.extend([marker(148, 316, -1, 1.61), text(168, 324, f'Lower error ({nl})', 23, lower, anchor='start'), marker(390, 316, 1, 1.53), text(410, 324, f'Higher error ({nh})', 23, higher, anchor='start')])
    s.append('</g></svg>')
    (out / 'map.svg').write_bytes('\n'.join(s).encode('utf-8'))

def region_map(out):
    """Use the exact eight category labels and marker key."""
    s = init(720, 335, 'Sixty-four sampled societies across eight descriptive cultural groupings', 'Natural Earth 1:110m base shapes, public domain. Nearby symbols are separated slightly for readability. The symbols refer to sample locations, not political claims or territorial boundaries.')
    s.append('<g id="regions-110m" fill="#EDF2F6" stroke="#C0CDD6" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round" fill-rule="evenodd">')
    coords, coords2 = background(s, True)
    rlist = {k: (c, m) for k, c, m in REGIONS}
    assert set(rlist) == set((r[2] for r in pts.values()))
    s.append('<g id="locations-by-group">')
    for k, (x, y), (tx, ty) in zip(names, coords2, coords):
        slug = re.sub('[^a-z0-9]+', '-', k.lower()).strip('-')
        region = pts[k][2]
        c, m = rlist[region]
        if m == 'circle':
            path = f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5.78"/>'
        elif m == 'triangle':
            path = f'<path d="M{x:.2f} {y - 7.2:.2f}L{x + 6.82:.2f} {y + 5.4:.2f}H{x - 6.82:.2f}Z"/>'
        elif m == 'square':
            path = f'<rect x="{x - 5.44:.2f}" y="{y - 5.44:.2f}" width="10.88" height="10.88" rx="1.44"/>'
        elif m == 'diamond':
            path = f'<path d="M{x:.2f} {y - 7:.2f}l7 7-7 7-7 -7Z"/>'
        s.append(f'<g id="region-{slug}" data-x="{tx:.2f}" data-y="{ty:.2f}" fill="{c}" stroke="#FFFFFF" stroke-width="0.86" stroke-linejoin="round"><title>{html.escape(k)} · {html.escape(region)}</title>{path}</g>')
    s.append('</g></svg>')
    (out / 'regions.svg').write_bytes('\n'.join(s).encode('utf-8'))

def ternary(out):
    """Trace the mean and BCa upper-zero contours of a linear mixture of the three bundles."""
    V = deltas.reshape(64, 3, 2).mean(axis=2)
    v = V.mean(axis=0)
    assert v[0] < 0 and v[1] > 0 and (v[2] < 0)
    assert np.isclose(v.mean(), deltas.mean())
    p = np.array([[87.0, 254.0], [270.0, 61.0], [453.0, 254.0]])
    beta = np.linalg.solve(np.column_stack([p, np.ones(3)]), v)

    def inter(a, b):
        return p[a] + (p[b] - p[a]) * -v[a] / (v[b] - v[a])
    l, r = (inter(0, 1), inter(1, 2))
    gradient = beta[:2] / (beta[:2] @ beta[:2])
    start = r + gradient * np.min(v)
    end = r + gradient * np.max(v)
    samples = np.random.default_rng(20261005).integers(64, size=(20000, 64))
    D = V[samples].mean(axis=1)

    def ci(w):
        """Pointwise BCa interval in TVD times 100. Keep both models and all six questions paired."""
        d = V @ w
        b = D @ w
        center = d.mean()
        bias = ndtri(np.clip((b < center).sum() + 0.5 * (b == center).sum(), 0.5, len(b) - 0.5) / len(b))
        dev = d - center
        acc = (dev ** 3).sum() / (6 * (dev ** 2).sum() ** 1.5)
        z = bias + ndtri([0.025, 0.975])
        return np.quantile(b, ndtr(bias + z / (1 - acc * z)))
    print('CI equal', ci(np.ones(3) / 3))
    lo, hi = ci(np.ones(3) / 3)
    assert lo < v.mean() < hi < 0
    assert all((ci(w)[1] > 0 for w in np.eye(3)[:2])) and ci(np.eye(3)[2])[1] < 0
    # Trace one zero per ray from the Opportunity–Coordination edge to Distribution.
    cross = []
    for t in np.linspace(0.0, 1.0, 75):
        wbase = np.array([1 - t, t, 0])

        def fx(wh):
            return ci((1 - wh) * wbase + wh * np.array([0, 0, 1]))[1]
        dh = brentq(fx, 0, 1, xtol=1e-05)
        wp = (1 - dh) * wbase + dh * np.array([0, 0, 1])
        cross.append(wp @ p)
    lower = '#078C82'
    higher = '#B33B72'
    ink = '#12344B'
    slate = '#415B6D'
    amber = '#CA7413'
    s = init(540, 320, 'Sensitivity to how the three question pairs are weighted', 'New minus old mean total variation distance (TVD) with official WVS respondent weights and equal weights for societies. Bundle means in TVD times 100 are ' + f'{v[0]:+.6f} for Opportunity, {v[1]:+.6f} for Coordination and {v[2]:+.6f} for Distribution. Bundle weights sum to one. White star denotes equal weights. The dashed line shows equal mean TVD. The solid line shows where the pointwise upper 95% BCa confidence limit reaches zero. 20,000 paired society resamples, sorted by numeric society code, NumPy default_rng seed 20261005. Each replicate keeps the six questions and both model releases together.')
    bound = max(abs(v))
    end = r + gradient * bound
    stops = f'<stop offset="0" stop-color="{lower}"/><stop offset=".5" stop-color="#FAFBFC"/><stop offset="1" stop-color="{higher}"/>'
    s.append(f'<defs><linearGradient id="bundle-error-direction" gradientUnits="userSpaceOnUse" x1="{start[0]:.3f}" y1="{start[1]:.3f}" x2="{end[0]:.3f}" y2="{end[1]:.3f}">{stops}</linearGradient><linearGradient id="bundle-key" x1="0%" y1="0%" x2="100%" y2="0%">{stops}</linearGradient></defs>')
    tri = 'M' + 'L'.join((f'{x:.2f} {y:.2f}' for x, y in p)) + 'Z'
    s.append(f'<path d="{tri}" fill="url(#bundle-error-direction)"/>')
    d = 'M' + 'L'.join((f'{x:.2f} {y:.2f}' for x, y in cross))
    s.append(f'<path id="bca-upper-95-zero" d="{d}" fill="none" stroke="{ink}" stroke-width="2.9" stroke-linejoin="round"/>')
    s.append(line(l, r, f'stroke="{amber}" stroke-width="2.65" stroke-dasharray="9 5"'))
    s.append(f'<path d="{tri}" stroke="{ink}" stroke-width="2.4" stroke-linejoin="round" fill="none"/>')
    s.extend([text(270, 21, 'Coordination (Q57, Q121)', 22.5), text(270, 48, 'trust · immigration', 21.5, slate, 'normal')])
    s.extend([text(7, 279, 'Opportunity (Q48, Q159)', 21.5, ink, 'bold', 'start'), text(533, 279, 'Distribution (Q106, Q108)', 21.5, ink, 'bold', 'end')])
    s.extend([text(7, 307, 'agency · science', 21, slate, 'normal', 'start'), text(533, 307, 'equality · responsibility', 21, slate, 'normal', 'end')])
    s.append(star(*p.mean(axis=0), 8.3).replace('stroke-width="2.5"', 'stroke-width="1.9"'))
    s.extend([star(19, 54, 11.3), text(39, 61, 'equal weights', 21.5, ink, 'normal', 'start'), line((7, 107), (32, 107), f'stroke="{ink}" stroke-width="3.3"'), text(40, 114, '95% CI', 21.5, ink, 'normal', 'start'), line((7, 149), (33, 149), f'stroke="{amber}" stroke-width="3.2" stroke-dasharray="7 4"'), text(40, 156, 'equal loss', 21.5, ink, 'normal', 'start')])
    s.append(f'<rect x="395" y="81" width="135" height="12" fill="url(#bundle-key)"/>')
    s.extend([text(395, 65, 'lower', 21, slate, 'normal', 'start'), text(530, 65, 'higher', 21, slate, 'normal', 'end'), text(462.5, 118, '0', 21, slate, 'normal')])
    s.append('</svg>')
    (out / 'ternary.svg').write_bytes('\n'.join(s).encode('utf-8'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE / 'rebuilt', help='New or existing destination for map.svg, regions.svg and ternary.svg')
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    change_map(out)
    region_map(out)
    ternary(out)
    print('Rendered three vector panels in', out)
if __name__ == '__main__':
    main()
