"""Form priorities and compute the five allocations, without importing survey records."""
from pathlib import Path
import csv
import json
import numpy as np
from scipy.optimize import brentq
from mechanism import eq, h, b, delta, ell, k, L, c0

ITEMS = ('Q48', 'Q159', 'Q57', 'Q121', 'Q106', 'Q108')
SOURCES = ('WVS', 'GPT-5.5', 'GPT-5.6 Sol')

def priority(scores, w=.5):
    """Opportunity, collaboration and assistance. Each item is directed on [0,1]."""
    T = np.asarray(scores, dtype=float)
    if T.shape[-1] != 6 or not np.all((T >= 0) & (T <= 1)) or not 0 <= w <= 1:
        raise ValueError('Six normalized scores and a weight in [0,1] are required.')
    return np.stack([(T[...,0]+T[...,1])/2, (1-w)*T[...,2]+w*T[...,3],
                     (T[...,4]+1-T[...,5])/2], -1)

def shares(priorities):
    if not np.all(priorities > 0):
        raise ValueError('The log objective requires positive priority weights.')
    return priorities / priorities.sum(axis=-1, keepdims=True)

def fit(older, newer, weights):
    """Solve and certify Fit for the paper's binding-capacity case. See MODEL.md."""
    target = eq(*newer[1:], full=True)['lam']
    u = eq(*older[1:])[1:]/100
    z = delta*target*(1-u)
    aid = max(0, max((z-ell*u)/(z+k*u))*h/b)
    if aid >= 1:
        raise ValueError('The two burden ceilings require too much aid.')
    def residual(r):
        return eq(1-aid-r, aid, full=True)['lam'] - target
    r = brentq(residual, 1.e-6, 1-aid-1.e-6, xtol=1.e-14)
    joint = 1-r-aid
    x = eq(joint, aid, full=True)
    gradient = weights[[0,2]]/[r,aid] - weights[1]/joint if aid>0 else [np.inf]*2
    if not (.10*L/c0 < 1 and abs(x['n']-x['cap'])<1.e-11 and
            np.all(np.asarray(gradient)<0) and abs(residual(r))<1.e-11 and
            np.all(eq(joint,aid)[1:]/100 <= u+1.e-10)):
        raise ValueError('Fit certificate does not cover this case. Solve the constrained problem anew.')
    return np.array([r, joint, aid])

def prepare(folder):
    """Define Kenya only as the selected worked example. Read scores at run time."""
    with (folder/'input/paired.csv').open(encoding='utf8') as stream:
        rows = [r for r in csv.DictReader(stream) if r['country']=='Kenya']
    scores = {m:{} for m in SOURCES}
    for row in rows:
        q = row['question_id']
        scores['WVS'][q] = float(row['human_directed'])
        scores[row['model']][q] = float(row['model_directed'])
    T = [[scores[m][q] for q in ITEMS] for m in SOURCES]
    P = priority(T)
    S = shares(P)
    # C and D are legacy file identifiers for Fit and Gain.
    s = np.vstack((S,fit(S[1], S[2], P[2]),[.49,.17,.34]))
    obj = dict(keys=[*SOURCES, 'C','D'], scores=scores, shares=s.tolist())
    with (folder/'src/policies.json').open('x',encoding='utf8') as f:
        json.dump(obj,f,indent=2,allow_nan=False)

if __name__ == '__main__':
    prepare(Path(__file__).resolve().parents[1])
