"""Recreate two self-contained vector panels with python -B art/make_surfaces.py.
Requires src/economy.py and src/policies.json from the corresponding Kenya model, NumPy and SciPy.
The axes on the policy panel show the actual shares, not distances from a simplex vertex.
"""
from pathlib import Path
import sys, math, html
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[1]) if len(sys.argv)>1 else root.parents[1]/'src'))
from economy import S,X,E,Z,Q,L,b,c0,chi0,loggamma,h,burdens,eq
ink='#12344B'; muted='#3B5768'; grid='#CEDFE7'; teal='#00796E'; blue='#1E61AF'; orange='#C44B0A'; violet='#7351A3';gold='#966205'
colors=[teal,blue,orange,violet,gold]; names=['WVS','5.5','5.6','Fit','Gain']
def start(name,title):
    global s,prefix
    prefix=name
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="500" height="327" viewBox="0 0 500 327" font-family="Liberation Serif, Times New Roman, serif"><title>{html.escape(title)}</title><rect width="500" height="327" fill="white"/>']
def done():
    (root/(prefix+'.svg')).write_text('\n'.join(s+['</svg>']),encoding='utf-8')
def group(name):s.append(f'<g id="{prefix}-{name}">')
def close():s.append('</g>')
def path(a,stroke=ink,sw=1.4,fill='none',dashed='',cl=False):
    coords=' L'.join(f'{x:.2f} {y:.2f}' for x,y in a)
    s.append(f'<path d="M{coords}{" Z" if cl else ""}" stroke="{stroke}" fill="{fill}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dashed or "none"}"/>')
def t(x,y,txt,size=20,c=ink,bold=False,rot=0,align='middle',halo=False):
    sty='stroke="#FFFFFF" stroke-width="4" stroke-linejoin="round" paint-order="stroke fill"' if halo else ''
    s.append(f'<text transform="translate({x:.2f} {y:.2f}) rotate({rot})" text-anchor="{align}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{c}" {sty}>{html.escape(txt)}</text>')
def pt(i,x,y,r=6.6,ring=False):
    stroke,fill=(colors[i],'white') if ring else ('white',colors[i])
    if i==1:
        s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" stroke="{stroke}" stroke-width="1.7" fill="{fill}"/>')
        return
    v={0:[(0,-1.35),(1.16,0),(0,1.35),(-1.16,0)],2:[(-.96,-.96),(.96,-.96),(.96,.96),(-.96,.96)],3:[(0,-1.35),(1.16,.91),(-1.16,.91)],4:[(1.16*math.sin(a*math.pi/3),-1.16*math.cos(a*math.pi/3)) for a in range(6)]}[i]
    path([(x+r*xx,y+r*yy) for xx,yy in v],stroke,1.7,fill,cl=True)
def ternary():
    start('policy','Local budget simplex. Green marks the plans with growth at least as fast and both burdens no larger than GPT-5.6 Sol.')
    w=282.;x0=62.;y0=257.;hd=w*math.sqrt(3)/2
    def at(j,z):return (x0+w*(j-.14+.5*(z-.28))/.14,y0-hd*(z-.28)/.14)
    v=np.array([at(.14,.28),at(.28,.28),at(.14,.42)])
    group('local-slice'); path(v,'none',0,'#F1F6F9',cl=True)
    j=np.linspace(.14,S[2,1],130);chi=chi0*(1+.1*np.log1p(b*j/c0))
    hi=(L-b*j-X[2,0]/100/loggamma/chi)/b
    assert np.allclose(eq(j,hi)[:,0],X[2,0],atol=1e-9)
    lo=np.full_like(j,.28);u=hi.copy()
    for _ in range(50):
        z=(lo+u)/2
        more=burdens((L-b*j-b*z)*chi,b*z/h)[1]>X[2,2]/100
        lo=np.where(more,z,lo);u=np.where(more,u,z)
    low=(lo+u)*.5
    assert np.max(eq(j,low)[:,1]-X[2,1])<1e-7 and np.allclose(eq(j,low)[:,2],X[2,2])
    assert np.all(hi+1e-9>=low)
    for i,s0 in enumerate(S):
        assert np.all(s0>=[.44,.14,.28])
        expected = (X[i,0]+1.e-9>=X[2,0] and (X[i,1:]<=X[2,1:]+1e-9).all())
        assert expected == (i in [0,2,3,4])
    top,base=[list(zip(*at(j,z))) for z in [hi,low]]
    path(top+base[::-1],'none',0,'#A1DCCB',cl=True)
    for n in range(1,7):
        h0=.02*n
        for xy1,xy2 in [(at(.14,.28+h0),at(.28-h0,.28+h0)),(at(.14+h0,.28),at(.14+h0,.42-h0)),(at(.14,.42-h0),at(.28-h0,.28))]:
            path([xy1,xy2],'#BDD2DB',.85)
        if n%2==1:
            x,y=at(.14,.28+h0);t(x-9,y+5,str(28+2*n),20,muted,align='end')
            x,y=at(.28-h0,.28+h0);t(x+9,y+5,str(28-2*n),20,muted,align='start')
            x,y=at(.14+h0,.28);t(x,y+23,str(58-2*n),20,muted)
    path(v,ink,1.4,cl=True);path(top,teal,2.2);path(base,teal,2.2)
    t(89,115,'Aid (%)',21,ink,True,-60)
    t(310,115,'Joint R&D (%)',21,ink,True,60)
    t(200,311,'Direct R&D (%)',21,ink,True)
    close()
    group('labeled-plans')
    for i,(_,j,z) in enumerate(S):
        x,y=at(j,z)
        dx,dy=[(18,-15),(-24,3),(-24,10),(15,-18),(-34,7)][i]
        pt(i,x,y,7.3)
        t(x+dx,y+dy,names[i],21,colors[i],True,halo=True)
    close()
    group('comparison-rule')
    path([(351,32),(373,32),(373,49),(351,49)],teal,1.35,'#A1DCCB',cl=True)
    t(383,48,'vs. 5.6',21,teal,True,align='start')
    for i,label in enumerate(['Growth holds','or rises.','Neither group','bears more.']):
        t(356,74+i*22,label,20,ink,align='start')
    close();done()
def surface():
    start('solid','A local view of feasible steady states. The dark edge is the three-objective frontier. Dashed segments lead to nearest outcomes in normalized three-dimensional space.')
    origin=np.array([186.,269.]);axes=np.array([[284.,-49.],[0.,-138.],[-126.,-48.]])
    ref=np.array([.58,5.,2.25]);span=np.array([.10,7.,2.50])
    def proj(v):return origin+((v-ref)/span)@axes
    def corner(i,j,k):return origin+np.array([i,j,k])@axes
    group('axes')
    for panel in [[(0,0,0),(1,0,0),(1,0,1),(0,0,1)],[(0,0,1),(0,1,1),(1,1,1),(1,0,1)],[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]]:
        path([corner(*a) for a in panel],grid,1,'#F4F8FB',cl=True)
    for i in [0,.25,.5,.75,1]:
        path([corner(i,0,0),corner(i,0,1),corner(i,1,1)],grid,.9)
        if i in [0,.5,1]:
            x,y=corner(i,0,0);t(x+6,y+23,f'{.58+.1*i:.2f}',20,muted)
    for j in [1,3,5,7]:
        path([corner(0,j/7,1),corner(1,j/7,1),corner(1,j/7,0)],grid,.9)
        x,y=corner(0,j/7,1);t(x-8,y+6,str(j+5),20,muted,align='end')
    for k in [3.0,4.0]:
        f=(k-2.25)/2.5
        path([corner(0,0,f),corner(1,0,f),corner(1,1,f)],grid,.9)
        x,y=corner(0,0,f);t(x-10,y+19,str(k),20,muted)
    path([corner(0,1,1),corner(0,0,1),corner(0,0,0),corner(1,0,0)],muted,1.4)
    t(18,152,'High-risk burden (%)',20,ink,True,-90)
    t(93,295,'Low-risk burden (%)',20,ink,True,21)
    t(337,296,'Growth (%)',21,ink,True,-9.8)
    close()
    group('feasible-mesh')
    gs=np.linspace(.58,.68,81); zs=np.interp(gs,E[:,0],Z)
    z=.286+(zs[:,None]-.286)*np.linspace(0,1,17)
    lam=gs[:,None]/(100*loggamma)
    ua,ub=burdens(lam,z*b/h)
    m=np.stack([np.broadcast_to(gs[:,None],ua.shape),100*ua,100*ub],axis=2)
    assert np.all(eq(1-z,z)[:,:,0]<=gs[:,None]+1e-9)
    assert np.all(eq(0,z)[:,:,0]>=gs[:,None]-1e-6)
    planes=proj(m)
    for i in range(16):
        p=np.concatenate([planes[:,i],planes[::-1,i+1]])
        f=i/15;c='#%02x%02x%02x'%tuple(np.round(np.array([217,237,245])*(1-f)+np.array([140,208,211])*f).astype(int))
        path(p,c,.6,c,cl=True)
    for i in range(0,17,2):path(planes[:,i],'#74ADB9',.75)
    for i in range(0,81,5):path(planes[i,:],'#74ADB9',.75)
    path(planes[:,-1],ink,3.4)
    close()
    group('nearest')
    for i in [1,2]:
        path([proj(X[i]),proj(Q[i,1:4])],colors[i],2.2,dashed='5 4')
        pt(i,*proj(Q[i,1:4]),5.6,True)
    close()
    group('plans')
    for i,(x,y) in enumerate(proj(X)):
        dx,dy=[(20,26),(-24,5),(-8,-14),(-22,27),(36,0)][i]
        pt(i,x,y,6.4)
        t(x+dx,y+dy,names[i],20,colors[i],True,halo=True)
    close()
    group('key')
    path([(18,17),(46,17)],ink,3.5)
    t(57,23,'Frontier',20,ink,True,align='start')
    path([(152,17),(187,17)],muted,2,dashed='6 4')
    t(195,23,'Nearest point',20,ink,align='start')
    close();done()
if __name__=='__main__':
    ternary();surface()
