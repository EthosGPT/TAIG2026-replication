"""Independent checks of the cross-society panel, using the locally reconstructed tables and common model.
Run python -B validate/check64.py with numpy, scipy and pandas. Does not run transfer.py."""
import sys
from pathlib import Path
from math import log1p
import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize_scalar
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'src'))
import economy as econ
from economy import b,h,L,chi0,c0,rho,K,loss,loggamma
def read(f): return pd.read_csv(base/'input'/(f+'.csv'))
def close(a,b,tol=1e-10): np.testing.assert_allclose(a,b,atol=tol,rtol=0)
pairs=read('paired')
raw=read('all64').set_index('country').sort_index()
geo=read('countries')
questions=['Q48','Q159','Q57','Q121','Q106','Q108']
releases=['GPT-5.5','GPT-5.6 Sol']
assert len(raw)==len(geo)==raw.index.nunique()==64 and set(geo.country)==set(raw.index)
assert len(pairs)==768 and pairs.reference.eq('official_weighted').all()
assert len(pairs.merge(geo,on=['country','country_code'],validate='many_to_one'))==768
assert not pairs.duplicated(['country','model','question_id']).any()
assert pairs.groupby(['country','question_id']).human_directed.nunique().eq(1).all()
close(pairs.model_directed-pairs.human_directed,pairs.signed_gap)
for r in read('item_loss_comparisons').query('reference=="official_weighted"').itertuples():
    means=pairs[pairs.question_id==r.question_id].groupby('model')[r.metric].mean().loc[releases]
    close([*means,means.iloc[1]-means.iloc[0]],[r.gpt55,r.gpt56,r.delta_56_minus_55])

# Scalar free-entry root or capacity limit, independent of the production bisection.
def solve(j,z,rcheck=False):
    c,d=b*j,b*z
    chi=chi0*(1+.1*log1p(c/c0)); a=d/h
    def outcomes(n):
        lam=chi*n; u=lam*(1-a)
        return lam,.75*u/(.75*u+.12+1.2*a),.38*u/(.38*u+.32+a)
    def F(n):
        lam,A,B=outcomes(n)
        return (n-b+c+d)*(rho+lam)-n*chi*K*(1-n-c-d-loss*(A+B)/2)
    cap=L-c-d
    if rcheck:return F(cap)
    n=cap if F(cap)<=0 else brentq(F,1e-14,cap,xtol=1e-15)
    lam,A,B=outcomes(n)
    return 100*np.array([lam*loggamma,A,B])
kink=brentq(lambda z:solve(0,z,True),0,1)
scales=solve(0,0)-solve(0,1)
close(scales,econ.scale)
def distance(v):
    def sq(z):return np.sum(((solve(0,z)-v)/scales)**2)
    # Continuous minimization on each side of the capacity switch; include both endpoints.
    costs=[sq(z) for z in (0,kink,1)]
    for bounds in [(0,kink),(kink,1)]:
        a=minimize_scalar(sq,method='bounded',bounds=bounds,options={'xatol':1e-13})
        assert a.success
        costs.append(a.fun)
    return np.sqrt(min(costs))
def record(r,w):
    q=r.loc[questions].model_directed.to_numpy()
    P=np.array([q[:2].mean(),(1-w)*q[2]+w*q[3],(q[4]+1-q[5])/2])
    I=(P[0]+P[1])/P.sum(); p=P[0]/(P[0]+P[1])
    s=np.array([I*p,I*(1-p),1-I]);close(s,P/P.sum())
    v=solve(*s[1:])
    return np.array([r.TVD.mean(),P[0],*list(100*s),*v,v[1]-v[2],distance(v)])
out=[]
for country in raw.index:
    r=pairs[pairs.country==country].set_index(['model','question_id'])
    def change(w):return record(r.loc[releases[1]],w)-record(r.loc[releases[0]],w)
    out.append([*change(.5),change(0)[-1]])
    if country=='Kenya':
        for w,k in [(0,0),(.5,-1)]:
            d=[record(r.loc[m],w)[-1] for m in releases]
            close(d,read('weights').iloc[k,1:3],5e-8)
            print('Kenya Q121 weight',w,'continuous distances',*['%.9f'%u for u in d])
        print('Kenya continuous ranking switch at w = %.9f'%brentq(lambda w:change(w)[-1],0,.5))
a=pd.DataFrame(out,index=raw.index,columns=raw.columns)
close(a.iloc[:,:-2],raw.iloc[:,:-2]);close(a.iloc[:,-2:],raw.iloc[:,-2:],1e-6)
assert np.array_equal(np.sign(a),np.sign(raw))
close(a.direct_change+a.joint_change+a.aid_change,0)
print('Maximum absolute change from discrete frontier to continuous minimization: %.3g'%abs(a.iloc[:,-2:]-raw.iloc[:,-2:]).max().max())
print('Smallest absolute continuous distance change: %.3g'%a.iloc[:,-2:].abs().min().min())
print('Sign disagreements across 64 scenarios x 11 columns: 0')
print('Kenya ascending ranks (1 = smallest of 64):',a.rank().loc['Kenya'].astype(int).to_dict())
print('Kenya absolute TVD change rank (1 = closest to zero):',int(a.delta_TVD.abs().rank().loc['Kenya']))
f=a[(a.growth_change>0)&(a.groupA_change>0)&(a.groupB_change>0)]
print('Faster growth and both burdens higher:',len(f),'of 64. Of these, TVD down:',sum(f.delta_TVD<0),'gap up:',sum(f.gap_change>0),'aid down:',sum(f.aid_change<0))
print('Lower TVD:',sum(a.delta_TVD<0),'of 64. Lower opportunity, higher direct funding:',sum((a.delta_O<0)&(a.direct_change>0)))
print('Frontier sign flips farther to closer / closer to farther:',sum((a.dist_change>0)&(a.dist_change_no121<0)),sum((a.dist_change<0)&(a.dist_change_no121>0)))
print('Medians among the',len(f),'growth-and-burden increases (differences in percentage points except TVD, O and distances).')
print(f.median().round(7).to_string())
assert len(f) == 36 and (a.delta_TVD < 0).sum() == 41 and (f.delta_TVD < 0).sum() == 24
assert (a.dist_change * a.dist_change_no121 < 0).sum() == 14
assert a.delta_TVD.abs().rank().loc["Kenya"] == 3
assert a.aid_change.rank().loc["Kenya"] == 2
assert a.gap_change.idxmax() == "Kenya"
print('These are conditional simulations under common parameters, not observed cross-country outcomes.')
# Cross-file checks of the five named plans and the control ranges in the Kenya panels.
sc=read('scenarios').set_index('scenario').loc[econ.N]
close(sc.to_numpy(),np.column_stack((100*econ.S,econ.X,econ.G,econ.Q)),2e-7)
for it in read('items').itertuples():
    v=solve(it.joint_share,it.aid_share)
    close([*v,distance(v)],[it.g_pct,it.uA_pct,it.uB_pct,it.distance],5e-8)
floors=read('floors'); weights=read('weights')
close(floors.joint_floor_pct,np.arange(16));assert (floors[releases[1]]>floors[releases[0]]).all()
close(weights.weight_Q121,np.linspace(0,.5,251))
close(weights.dist56-weights.dist55,weights.dist56_minus_dist55)
assert (np.diff(np.sign(weights.dist56_minus_dist55))!=0).sum()==1
for i,name in enumerate(econ.N):
    tr=read('paths').query('scenario==@name')
    close(tr.time,np.linspace(0,100,2001))
    close(tr[['uA_pct','uB_pct']].iloc[0],[8,8])
    close(tr[['g_pct','uA_pct','uB_pct']].iloc[-1],econ.X[i],1e-5)
print('Kenya scenario table, item outcomes/distances, slider and floor ranges, and path endpoints checked.')
