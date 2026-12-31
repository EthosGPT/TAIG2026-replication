"""Independently reconstruct the selected Kenya case, one-pair replacement and fixed Fit/Gain tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from transfer import P,k,S,X
from economy import b,h,delta,ell,loggamma,eq,k as recovery,L,c0,chi0
import numpy as np
from scipy.optimize import brentq
o,n=P[1,k],P[2,k]
def budget(v):
 s=v/sum(v);i=s[0]+s[1];p=s[0]/i
 z=np.array([i*p,i*(1-p),1-i])
 np.testing.assert_allclose(z,s,rtol=0,atol=1e-12)
 return z
for name,v in [('5.5',o),('distribution pair',np.r_[o[:2],n[2]]),('5.6 Sol',n)]:
 s=budget(v)
 print(name,'priority',v,'shares (%)',100*s,'g A B (%)',eq(*s[1:]))
 if name=='distribution pair': assert abs(s[-1]*100-29.48766603)<1e-7
target=X[2,0]/(100*loggamma)
u=X[1,1:]/100
z=delta*target*(1-u)
aid=max(0,max((z-ell*u)/(z+recovery*u))*h/b)
def residual(r):return eq(1-aid-r,aid,full=True)['lam']-target
r=brentq(residual,.000001,1-aid-.000001,xtol=1.e-14)
j=1-r-aid
np.testing.assert_allclose([r,j,aid],S[3],atol=2e-12,rtol=0)
print('Fit',100*S[3],X[3])
# Any feasible assignment requires aid at least this high and enough capacity for the growth floor.
sol=eq(j,aid,full=True)
assert .10*L/c0<1 and abs(sol['n']-sol['cap'])<1e-11 and np.all(n[[0,2]]/[r,aid]-n[1]/j<0)
assert all(X[3,1:]<=X[1,1:]+1e-9)
assert np.all((X[4]-X[1:4])*[1,-1,-1]>0)
print('Gain',100*S[4],X[4])
scores=np.log(S)@n
assert scores[3]>scores[4]
print('Priority scores for Fit and Gain',scores[3:])
