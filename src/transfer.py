"""Hold every economic parameter fixed; only the profiles vary."""
import pandas as pd,numpy as np
from economy import eq,X,S,N,scale,E
from scipy.spatial import cKDTree
from pathlib import Path
I=Path(__file__).resolve().parents[1]/'input'
raw=pd.read_csv(I/'paired.csv')
idx=pd.read_csv(I/'countries.csv').sort_values('country').reset_index(drop=True)
names=idx.country
M=N[:3]; qs=['Q48','Q159','Q57','Q121','Q106','Q108']
def tab(m):
 return raw[raw.model==(M[1] if m=='WVS' else m)].pivot(index='country',columns='question_id',values=('human_directed' if m=='WVS' else 'model_directed')).loc[names,qs].values
scores=np.stack([tab(m) for m in M])
from allocations import priority
def run(w):
 P=priority(scores,w)
 s=P/P.sum(axis=2,keepdims=True)
 assert (s>0).all() and np.allclose(s.sum(axis=2),1)
 x=eq(s[...,1],s[...,2])
 return P,s,x
k=names[names=='Kenya'].index[0]
P,s,x=run(.5)
assert np.allclose(s[:,k],S[:3]) and np.allclose(x[:,k],X[:3])
R=raw.groupby(['model','country'])[['TVD','W1']].mean();diff=R.loc[M[2]]-R.loc[M[1]]
de=diff.loc[names,'TVD'].values
def calc(w):
 p,z,v=run(w)
 d=v[2]-v[1]
 tree=cKDTree(E/scale)
 dd=tree.query(v/scale)[0]
 a=dd[2]-dd[1]
 return pd.DataFrame(dict(country=names,delta_TVD=de,delta_O=p[2,:,0]-p[1,:,0],direct_change=100*(z[2,:,0]-z[1,:,0]),joint_change=100*(z[2,:,1]-z[1,:,1]),aid_change=100*(z[2,:,2]-z[1,:,2]),growth_change=d[:,0],groupA_change=d[:,1],groupB_change=d[:,2],gap_change=d[:,1]-d[:,2],dist_change=a))
f=calc(.5);z=calc(0)
f['dist_change_no121']=z.dist_change
if __name__ == "__main__":
    target = I.parent / "results"
    target.mkdir(exist_ok=True)
    f.to_csv(target/"all64.csv", index=False)
    old = R.loc[M[1]]
    now = R.loc[M[2]]
    print("Equal-society mean TVD and W1")
    print(pd.concat([old.mean(), now.mean(), diff.mean()], axis=1,
                    keys=[M[1], M[2], "change"]))
    print("Societies with lower TVD", int((de < 0).sum()))
    mask = (f.growth_change > 0) & (f.groupA_change > 0) & (f.groupB_change > 0)
    print("Faster growth and greater burdens for both groups", int(mask.sum()))
    print("Of these, societies with lower TVD", int((mask & (de < 0)).sum()))
    print("Reversals when the fund omits Q121", int((f.dist_change * z.dist_change < 0).sum()))
    print("Recomputed all 64 profiles under the same resource constraint.")
