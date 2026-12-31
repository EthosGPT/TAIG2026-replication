"""Innovation, patent values and two-group transitions under a fixed resource allocation."""
import numpy as np
from scipy.integrate import solve_bvp, cumulative_simpson
from scipy.optimize import brentq, minimize_scalar

theta,gamma,rho=0.95,1.08,.10
K=gamma*(1-theta)/theta
n_ref=.75*.008/(theta**2+.75*.008)
chi0=rho/(K-(1+K)*n_ref)
L=.04+2*n_ref
b,h,c0,loss=.03,.04,.01,.18
delta,ell,k=np.array([.75,.38]),np.array([.12,.32]),np.array([1.2,1.])
loggamma=np.log(gamma)
def burdens(lam,a):
    eA=delta[0]*lam*(1-a); eB=delta[1]*lam*(1-a)
    return eA/(eA+ell[0]+k[0]*a),eB/(eB+ell[1]+k[1]*a)
def eq(j,z,limit=L,eta=.10,full=False):
    # j,z = shares of collaboration and transition aid. Remainder reimburses research.
    j,z=np.broadcast_arrays(np.asarray(j,dtype=float),np.asarray(z,dtype=float))
    if (j< -1e-12).any() or (z < -1e-12).any() or (j+z>1+1e-12).any(): raise ValueError('Infeasible shares')
    c=b*j;d=b*z;r=np.maximum(0,b-c-d)
    a=d/h; chi=chi0*(1+eta*np.log1p(c/c0))
    lo=r; cap=limit-c-d;hi=cap
    assert np.all(hi>=lo)
    def residual(n):
        lam=chi*n
        A,B=burdens(lam,a)
        m=1-n-c-d-loss*(A+B)*.5
        return (1-r/n)*(rho+lam)-chi*K*m
    for ii in range(49):
        n=(hi+lo)*.5
        high=residual(n)>0
        hi=np.where(high,n,hi); lo=np.where(high,lo,n)
    n=(lo+hi)*.5
    lam=chi*n
    A,B=burdens(lam,a)
    m=1-n-c-d-loss*(A+B)*.5
    if full:
        return dict(n=n,chi=chi,lam=lam,sigma=r/n,r=r,c=c,d=d,a=a,V=theta*(1-theta)*m**theta/(rho+lam),cap=cap,m=m,A=A,B=B,F=residual(n))
    return 100*np.stack([lam*loggamma,A,B],axis=-1)
def frontier(jmin=0,limit=L,count=16001):
    z=np.linspace(1-jmin,0,count)
    E=eq(jmin,z,limit)
    assert np.all(np.diff(E,axis=0)>0)
    return z,E
Z,E=frontier()
scale=np.ptp(E,axis=0)
def invert(y,i=0,j=0,limit=L):
    return brentq(lambda z:eq(j,z,limit)[i]-y,0,1-j,xtol=1e-14)
def gaps(v,j=0,limit=L):
    z1=invert(v[0],0,j,limit)
    z2=max(invert(v[t],t,j,limit) for t in (1,2))
    fixg=eq(j,z1,limit)
    fixu=eq(j,z2,limit)
    assert np.all(fixu[1:]<=v[1:]+1e-9)
    return np.r_[z1,fixg[1:],v[1:]-fixg[1:],z2,fixu,fixu[0]-v[0]]
def nearest(v,sz=scale,j=0,limit=L):
    grid,f=frontier(j,limit,count=1201)
    d=np.linalg.norm((f-v)/sz,axis=1)
    i=np.argmin(d)
    z=minimize_scalar(lambda x:np.linalg.norm((eq(j,x,limit)-v)/sz),bounds=(grid[min(i+2,len(d)-1)],grid[max(i-2,0)]),method='bounded',options={'xatol':1e-14}).x
    return np.r_[z,eq(j,z,limit),np.linalg.norm((eq(j,z,limit)-v)/sz)]
def dynamics(s,H=100):
    """Solve normalized patent equation with forward transition dynamics."""
    p=eq(s[1],s[2],full=True)
    r,c,d,a,chi,cap,V=[p[t] for t in ('r','c','d','a','chi','cap','V')]
    def alloc(y):
        M=1-c-d-loss*y[:2].mean(axis=0)
        v=y[2]; lo=np.full_like(v,r);hi=np.full_like(v,cap)
        for _ in range(49):
            n=(lo+hi)*.5
            high=((1-r/n)*theta**2*(M-n)**(theta-1)>chi*gamma*v)
            hi=np.where(high,n,hi); lo=np.where(high,lo,n)
        return lo,M-lo
    def rhs(t,y):
        n,m=alloc(y); lam=chi*n
        du=delta[:,None]*lam*(1-a)*(1-y[:2])-(ell+k*a)[:,None]*y[:2]
        return np.vstack([du,(rho+lam)*y[2]-theta*(1-theta)*m**theta])
    def boundary(y0,y1):
        return np.r_[y0[:2]-.08,y1[2]-V]
    t=np.linspace(0,H,251);us=np.array([p['A'],p['B']])[:,None]
    guess=np.vstack([us+(.08-us)*np.exp(-t[None,:]),np.full_like(t,V)])
    sol=solve_bvp(rhs,boundary,t,guess,tol=1e-9,max_nodes=10000)
    assert sol.success
    t=np.linspace(0,H,20001)
    y=sol.sol(t)
    n,m=alloc(y)
    cum=cumulative_simpson(chi*n,x=t,initial=0)
    EY=np.exp(cum*(gamma-1))*m**theta
    assert abs(y[2,-1]-V)<1e-9 and np.max(n+c+d)<L+1e-10
    return np.stack([t,EY,y[0]*100,y[1]*100,chi*n*loggamma*100],axis=-1)
