"""Common innovation and worker-adjustment model. The five demonstration policies use Kenyan survey inputs."""
from pathlib import Path
import numpy as np
import json, csv
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import solve_bvp,simpson,cumulative_simpson
base=Path(__file__).resolve().parent
out=base.parent/'results'
if __name__=='__main__':out.mkdir(exist_ok=True)
data=json.loads((base/'policies.json').read_text())
N=data['keys']
S=np.asarray(data['shares'])
from mechanism import (theta, gamma, rho, K, n_ref, chi0, L, b, h, c0, loss, delta,
                       ell, k, loggamma, burdens, eq, frontier, Z, E, scale, invert,
                       gaps, nearest, dynamics)
X=eq(S[:,1],S[:,2])
G=np.array([gaps(v) for v in X])
Q=np.array([nearest(v) for v in X])
if __name__=='__main__':
 print('g,uA,uB',X,'\nfrontier span',E[0],E[-1])
 print('aid when g fixed, minA, minB, gapA, gapB, aid when u fixed, maxg, A, B, gapg')
 print(G)
 print('nearest',Q)
 for jmin in [0,.01,.05,.10,.15]:
  print('min collab',jmin)
  for v in X[1:3]: print(gaps(v,jmin)[[3,4,9]],nearest(v,scale,jmin)[-1])

def analyze():
    trajectories=np.stack([dynamics(s) for s in S])
    assert np.isfinite(trajectories).all()
    # min cooperation floors, normalized by original three coordinate spans.
    floors=np.arange(16)/100
    zz=np.linspace(1,0,14001)
    fc=eq(floors[:,None],(1-floors[:,None])*zz[None,:])
    diffs=np.linalg.norm((fc[None,:,:,:]-X[:,None,None,:])/scale,axis=-1).min(axis=2)
    assert np.all(diffs[2]>diffs[1])
    assert np.allclose(diffs[:,0],Q[:,-1],atol=1e-6)
    # Validate all 5 projections against a lattice over the original full triangle.
    nn=1000
    J,U=np.triu_indices(nn+1)
    J,U=J/nn,1-U/nn
    V=eq(J,U)
    # For any given growth, the boundary minimizes both u's.
    assert np.min(V[:,0])>=E[0,0]-1e-9 and np.max(V[:,0])<=E[-1,0]+1e-9
    for i in (1,2):
        assert np.min(V[:,i]-np.interp(V[:,0],E[:,0],E[:,i]))>-1.e-5
    for i,v in enumerate(X):
        q=np.linalg.norm((V-v)/scale,axis=1)
        assert q.min()<1e-3
        d=np.min(np.linalg.norm((V[J==0]-v)/scale,axis=1))
        assert abs(d-Q[i,-1])<1e-5
    assert np.all(np.sign([1,-1,-1])*(X[4]-X[1:4])>0)
    assert min(Q[:,1]-X[:,0])>0 and np.all(Q[:,2:4]<X[:,1:3])
    np.savez(out/'calc.npz',trajectories=trajectories,floors=floors,diffs=diffs)
    def write(name,head,rows):
        with (out/name).open('w',newline='',encoding='utf-8') as f:
            csv.writer(f).writerows([head,*rows])
    write('scenarios.csv',('scenario','research_pct','joint_pct','aid_pct','g_pct','uA_pct','uB_pct',
          'equal_g_aid_share','equal_g_min_uA_pct','equal_g_min_uB_pct','removable_uA_pp','removable_uB_pp',
          'protected_aid_share','protected_growth_pct','protected_uA_pct','protected_uB_pct','growth_slack_pp',
          'nearest_aid_share','nearest_g_pct','nearest_uA_pct','nearest_uB_pct','distance'),
          ([name,*row] for name,row in zip(N,np.column_stack([100*S,X,G,Q]))))
    write('frontier.csv',['aid_share','g_pct','uA_pct','uB_pct'],np.column_stack([Z,E]))
    write('floors.csv',['joint_floor_pct']+N,np.column_stack([100*floors,diffs.T]))
    write('paths.csv',['scenario','time','expected_output','uA_pct','uB_pct','g_pct'],
          ([name,*row] for name,tr in zip(N,trajectories) for row in tr[::10]))
    print('QA passed: 501,501 policy checks, paths and outcome coordinates reproduced.')
    print('growth floor sensitivity',diffs[[1,2],:][:,[0,5,10,15]])
    print('path',trajectories[:,-1,:])
if __name__=='__main__':analyze()
def check_items():
    # Recompute only WVS and the two predictions. Fit and Gain are fixed policies in the six-item analysis.
    rows=[]
    for q in ['all','drop106','drop121','drop106+121']:
        for i,name in enumerate(N[:3]):
            x=data['scores'][name]
            O=(x['Q48']+x['Q159'])/2
            C=x['Q57'] if '121' in q else (x['Q57']+x['Q121'])/2
            D=1-x['Q108'] if '106' in q else (x['Q106']+1-x['Q108'])/2
            s=np.array([O,C,D])/(O+C+D)
            if q=='all': assert np.allclose(s,S[i])
            v=eq(*s[1:])
            p=nearest(v)
            z=invert(v[0])
            assert np.isclose(eq(0,z)[0],v[0])
            rows.append([q,name,*s,*v,p[-1],*(v[1:]-eq(0,z)[1:])])
    with (out/'items.csv').open('w',newline='') as f:
        csv.writer(f).writerows([['items','name','research_share','joint_share','aid_share','g_pct','uA_pct','uB_pct','distance','gapA_pp','gapB_pp'],*rows])
    return np.array([r[2:] for r in rows]).reshape(4,3,-1)
if __name__=='__main__':print(check_items()[:,1:,[1,6,7,8]])
def weight_check():
    def evaluate(w,i):
        x=data['scores'][N[i]]
        O=(x['Q48']+x['Q159'])/2
        C=(1-w)*x['Q57']+w*x['Q121']
        D=(x['Q106']+1-x['Q108'])/2
        return eq(C/(O+C+D),D/(O+C+D))
    def gap(w):return nearest(evaluate(w,2))[-1]-nearest(evaluate(w,1))[-1]
    grid=np.linspace(0,.5,251)
    crossing=brentq(gap,0,.5,xtol=1e-11)
    points=np.array([evaluate(grid,i) for i in (1,2)])
    # A sampled curve for visual display. Exact crossing found via continuous minimization.
    dd=np.empty((2,len(grid)))
    for idx,line in enumerate(points):
        for t,y in enumerate(line):
            dd[idx,t]=np.min(np.linalg.norm((E-y)/scale,axis=1))
    assert np.allclose(dd[:,-1],Q[1:3,-1],atol=5e-7)
    assert np.count_nonzero(np.diff(np.sign(dd[1]-dd[0])))==1
    with (out/'weights.csv').open('w',newline='') as f:
        csv.writer(f).writerows([['weight_Q121','dist55','dist56','dist56_minus_dist55'],*np.column_stack([grid,*dd,dd[1]-dd[0]])])
    (out/'critical.txt').write_text(str(crossing))
    return crossing,dd[:,[0,-1]]
if __name__=='__main__': print(weight_check())
