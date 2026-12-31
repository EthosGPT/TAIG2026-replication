"""Vector panels for EthosGPT. Run from the figures directory."""
import numpy as np,pandas as pd
from scipy.stats import bootstrap
from scipy.optimize import brentq
from scipy.interpolate import PchipInterpolator
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from transfer import P,idx,raw,k,names,scores,qs,priority,M,diff,f,z,run
from economy import S,X,Q,E,eq,data
import matplotlib as mpl, matplotlib.pyplot as plt, matplotlib.colors as mc
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from matplotlib.ticker import FuncFormatter
from pathlib import Path
import json, io


mpl.rcParams.update({'font.family':'Liberation Serif','font.size':20,'axes.labelsize':20,'text.color':'#12344B','axes.labelcolor':'#12344B','xtick.color':'#405869','ytick.color':'#405869','axes.edgecolor':'#95ADB8','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'xtick.major.size':0,'ytick.major.size':0,'xtick.major.pad':5,'ytick.major.pad':6,'axes.axisbelow':True,'grid.color':'#D7E4E7','grid.linewidth':1.15,'svg.fonttype':'none','axes.unicode_minus':True,'svg.hashsalt':'ethosgpt','mathtext.fontset':'stix'})
ink='#12344B';gray='#405869';gr='#007D74';purple='#B33B72';gc='#D7E4E7';blue='#3457BD';amb='#AE5010';light='#EEF5F8'
co=['#00796E','#1E61AF','#C44B0A','#7351A3','#966205'];sy=['D','o','s','^','h'];short=['WVS','5.5','5.6','Fit','Gain']; lab=['Agency','Science','Trust','Immigration*','Equality*','Responsibility']
out=Path('charts');out.mkdir(exist_ok=True)
def fg(w=470,h=290,box=(.12,.18,.84,.74)):
 global F,G
 F=plt.figure(figsize=(w/72,h/72),dpi=72)
 G=F.add_axes(box);return G
def save(n):
 F.savefig(out/(n+'.svg'),format='svg',metadata={'Date':None});plt.close(F)
def tag(x,y,t,c=ink,size=20,how='center',b=True):
 G.text(x,y,t,color=c,size=size,ha=how,va='center',weight='bold' if b else 'normal')
def pt(i,x,y,open=False,r=122):
 G.scatter(x,y,marker=sy[i],s=r,facecolor='white' if open else co[i],edgecolor=co[i] if open else 'white',linewidth=1.8,zorder=4)
def bare(w,h):
 a=fg(w,h,(0,0,1,1));a.set(xlim=(0,w),ylim=(h,0));a.axis('off');return a
def band(x,x2,y1,y2,y3,y4,c):
 p=MPath([(x,y1),(x+(x2-x)*.49,y1),(x2-(x2-x)*.49,y3),(x2,y3),(x2,y4),(x2-(x2-x)*.49,y4),(x+(x2-x)*.49,y2),(x,y2),(x,y1)],[1,4,4,4,2,4,4,4,79])
 G.add_patch(PathPatch(p,facecolor=c,edgecolor='none',alpha=.4))
def signed(which,name):
 D=raw if which=='global' else raw[raw.country=='Kenya']
 A=D.groupby(['model','question_id']).signed_gap.mean().unstack().loc[M[1:],qs].values
 a=fg(510,265,(.32,.15,.63,.81))
 yy=np.arange(6)[::-1]
 a.axvline(0,color=ink,lw=1.6)
 a.hlines(yy,A[0],A[1],color='#779398',lw=2)
 a.scatter(A[0],yy+.065,marker='o',facecolors='white',edgecolors=blue,s=90,lw=2.3,zorder=5)
 a.scatter(A[1],yy-.065,marker='o',color=ink,s=76,zorder=6)
 a.set(yticks=yy,yticklabels=lab,ylim=(-.45,5.45))
 if which=='global':a.set(xticks=[-.05,0,.05],xlim=(-.062,.089))
 else:a.set(xticks=[-.05,0,.1,.2],xlim=(-.095,.305))
 a.grid(axis='x');save(name)
signed('global','bias')
regs=['African-Islamic','Catholic Europe','Confucian','English-Speaking','Latin America','Orthodox Europe','Protestant Europe','West & South Asia']
colors=['#078C82','#D88A24','#B33B72','#3B5CCC','#3AA39B','#5976AA','#B47A48','#8B5971']
a=bare(686,302)
tag(290,14,'n');rng=np.random.default_rng(2030);D=diff.merge(idx,on='country')
for x0,metric in [(410,'TVD'),(591,'W1')]:
 tag(x0,14,metric+' × 100')
 for h in [-2,0,2]:
  a.plot([x0+h*26]*2,[32,266],c=gc if h else '#7D96A5',lw=1.3);tag(x0+h*26,285,str(h).replace('-','−'),gray,19,b=False)
for i,key in enumerate(regs):
 d=D[D.cultural_region==key];n=len(d);y=46+i*29.4
 a.scatter(15,y,s=115,c=colors[i],marker='oDs^'[i%4]);tag(37,y,key,ink,22,'left',False);tag(290,y,str(n),ink,22,b=False)
 for x0,metric in [(410,'TVD'),(591,'W1')]:
  xp=d[metric].values*100
  lo,hi=np.quantile(rng.choice(xp,(20000,n),replace=True).mean(axis=1),[.025,.975])
  xc=xp.mean();col=gr if xc<0 else purple
  xl=x0+26*lo;xh=x0+26*hi
  a.plot([xl,xh],[y,y],c=gray,lw=1.55)
  a.scatter(x0+26*xc,y,s=85,fc='white' if lo*hi<0 or n<5 else col,ec=col,lw=2,zorder=5)
save('regional')
# E and F below the cultural gallery
a=fg(640,149,(.09,.28,.865,.67))
d=diff.TVD*100
a.axvline(0,c=ink,lw=1.4);a.grid(axis='x');a.set(xticks=[-4,-2,0,2,4],xlim=(-4.4,4.4),ylim=(-.22,.82),yticks=[])
from scipy.stats import gaussian_kde
w=np.linspace(-4.3,4.3,501)
a.fill_between(w,0,gaussian_kde(d)(w)*1.65,color='#DDF0ED')
a.plot(w,gaussian_kde(d)(w)*1.65,c=gr,lw=2.3)
a.scatter(d,np.full_like(d,-.035),c=np.where(d<0,gr,purple),s=210,marker='|',lw=1.6)
tag(-3.75,.6,f'{(d < 0).sum()} closer',gr,23,'left');tag(3.7,.6,f'{(d > 0).sum()} farther',purple,23,'right');save('rug')
a=bare(700,156)
for i,(q,u) in enumerate(zip(qs,['Agency','Science','Trust','Migration*','Equality*','Responsib.'])):
 x=65+114*i;y=64;v=raw[raw.question_id==q].groupby('model').TVD.mean().diff().iloc[-1]*100
 a.bar(x,v*-32,bottom=y,width=55,color=gr if v<0 else purple);tag(x,15,u,ink,20,b=True);tag(x,136,f'{v:+.2f}'.replace('-','−'),gr if v<0 else purple,21)
a.plot([8,691],[64,64],color='#94AAB2',lw=1.3);save('itemchange')
# Mechanism tiles
a=bare(465,300);v=scores[:,k].T; cm=mc.LinearSegmentedColormap.from_list('scale',['#F3F7F9','#BDDAD8','#006D69'])
for j,u in enumerate(['Survey','GPT-5.5','GPT-5.6 Sol']):tag(197+103*j,19,u,ink,19)
for i,name in enumerate(lab):
 y=60+42*i;tag(2,y,['48  Control','159  Science','57  Trust','121  Immigration*','106  Equality*','108  Self-reliance'][i],ink,17.8 if i==3 else 18.5,'left',False)
 for j in range(3):
  x=197+103*j;a.add_patch(plt.Rectangle((x-49,y-19),98,38,fc=cm(v[i,j]/.8)))
  tag(x,y,f'{v[i,j]:.3f}',ink if v[i,j]<.555 else 'white',21)
save('heat')
a=bare(515,262)
for j,ix in enumerate([1,2]):
 off=18+j*128;R,J,T=S[ix]*100;I=R+J;sc=.92
 tag(3,off+37,short[ix],co[ix],23,'left')
 band(58,176,off,off+I*sc,off,off+I*sc,blue)
 band(58,176,off+I*sc,off+92,off+I*sc+10,off+102,'#E49A39')
 band(188,345,off,off+R*sc,off,off+R*sc,blue)
 band(188,345,off+R*sc,off+I*sc,off+R*sc+6,off+I*sc+6,gr)
 band(188,345,off+I*sc+10,off+102,off+I*sc+12,off+104,'#E49A39')
 for x,y0,y1,c in [(48,0,92,ink),(176,0,I*sc,blue),(176,I*sc+10,102,amb),(345,0,R*sc,blue),(345,R*sc+6,I*sc+6,gr),(345,I*sc+12,104,amb)]:
  a.add_patch(plt.Rectangle((x,off+y0),11,y1-y0,color=c))
 tag(114,off+32,f'{I:.2f}%',ink,20)
 tag(362,off+R*sc/2,f'Direct  {R:.2f}%',blue,20,'left')
 tag(362,off+(R+I)*sc/2+6,f'Joint    {J:.2f}%',gr,20,'left')
 tag(362,off+(I*sc+116)/2,f'Aid      {T:.2f}%',amb,20,'left')
save('flow')
# Choice and mechanisms
O,J,T=P[1,k];Ot,Jt,Tt=P[2,k]
change=np.array([100*t/(o+j+t) for o,j,t in [(O,J,T),(Ot,J,T),(O,Jt,T),(O,J,Tt),(Ot,Jt,Tt)]])
a=fg(470,278,(.388,.185,.566,.76))
base=change[0];a.axvline(base,color=blue,lw=1.6,ls='--')
for i,t in enumerate(change):
 a.plot([base,t],[4-i]*2,c=gr if i in (1,2) else amb,lw=4)
 a.scatter(t,4-i,c=co[1] if i==0 else (gr if i<3 else amb),s=93,zorder=4)
 tag(t-.27,4-i,f'{t:.2f}%',ink,20,'right')
a.set(yticks=range(5),yticklabels=['All six','Distribution only','Coordination only','Opportunity only','Old predictions'],xticks=[29,30,31,32],xticklabels=['29%','30%','31%','32%'],ylim=(-.52,4.5),xlim=(27.76,32.54));a.grid(axis='x');save('swap')
a=bare(470,267)
vals=eq(S[:,1],S[:,2],full=True)
for i,(title,values,dec) in enumerate([('R&D labor  n',vals['n'],5),('Productivity  χ',vals['chi'],3),('Arrival rate  λ',vals['lam'],5),('Support  a',vals['a'],4),('Growth  g',X[:,0],4)]):
 y=31+48*i
 if i in [2,4]:a.add_patch(plt.Rectangle((4,y-21),460,43,fc='#E9F4FC'))
 tag(16,y,title,ink,22,'left',i in [2,4])
 for j in [1,2]:
  tag(251+(j-1)*144,y,f'{values[j]:.{dec}f}'+('%' if i==4 else ''),co[j],22)
 tag(323,y,'→',gray,21)
save('eq')
a=fg(462,264,(.1,.19,.8,.74))
for l,c,off in [(1,amb,.45),(2,gr,-.48)]:
 a.plot([0,1],X[1:3,l],'-o',c=c,lw=3,ms=9)
 for j in [1,2]:tag(j-1,X[j,l]+off*1.55,f'{X[j,l]:.2f}%',c,21)
tag(.5,10.95,'High risk',amb,20);tag(.5,3.2,'Low risk',gr,20)
for j in [1,2]:
 y0,y1=X[j,2],X[j,1]
 a.vlines(j-1,y0,y1,colors='#9FB6BF',linestyles='--',lw=2,zorder=-1)
 tag(j-1,(y1+y0)/2,f'{y1-y0:.2f} pp',ink,21)
a.set(yticks=[],xticks=[0,1],xticklabels=M[1:],xlim=(-.24,1.24),ylim=(2,12.1));save('gap')
# Sensitivity and frontier
a=fg(470,296,(.12,.19,.83,.77))
a.plot(E[:,0],E[:,1],c=ink,lw=3);a.fill_between(E[:,0],E[:,1],14,color='#EDF5F8')
for i,(dx,dy) in enumerate([(-.001,-.72),(-.008,-.49),(.007,.5),(-.0064,.42),(.008,-.70)]):
 xi,yi=X[i,:2];pt(i,xi,yi,r=110);tag(xi+dx,yi+dy,short[i],co[i],19)
 if i==3:a.plot([xi-.005,xi-.001],[yi+.26,yi+.07],color=co[i],lw=1.2)
 if i in (1,2):
  a.plot([xi,Q[i,1]],[yi,Q[i,2]],'--',lw=1.7,c=co[i]);pt(i,Q[i,1],Q[i,2],True,70)
a.set(xlim=(.58,.679),ylim=(5.6,11.8),yticks=[6,8,10],xticks=[.59,.62,.65,.68])
a.grid();tag(.66,6.8,'Frontier',ink,20);save('projection')
a=fg(475,255,(.185,.18,.76,.76))
weight_curve=pd.read_csv('../input/weights.csv');w=weight_curve.weight_Q121*100;y=weight_curve.dist56_minus_dist55*1000
a.axhline(0,c=ink,lw=1.5)
for sign,c in [(-1,gr),(1,purple)]:
 a.fill_between(w,0,y,where=y*sign>=0,color=c,alpha=.13)
 a.plot(w,y.where(y*sign>=0),c=c,lw=3)
cross=brentq(PchipInterpolator(w,y),0,50)
a.scatter(cross,0,c=ink,s=93,zorder=3)
tag(cross,1.55,f'{cross:.1f}%',ink);tag(5,4,'Farther',purple,21,'left');tag(47,-3,'Closer',gr,21,'right')
a.set(xticks=[0,10,20,30,40,50],yticks=[-4,0,4],xlim=(-1,51),ylim=(-5,6.1));a.grid(axis='y');save('sweep')
df=pd.read_csv('../input/paths.csv')
for ix in [0,1]:
 a=fg(472,267,(.14,.176,.82,.77))
 ref=df[df.scenario==M[1]].expected_output.values
 for j,n in enumerate(data['keys']):
  d=df[df.scenario==n];x0=d.time.values;y0=100*(d.expected_output.values/ref-1) if ix else d.uA_pct.values
  a.plot(x0,y0,c=co[j],lw=2.5,ls=['--','-','-',':','-.'][j])
 a.set(xlim=(0,100 if ix else 15),xticks=[0,25,50,75,100] if ix else [0,5,10,15],yticks=[0,.5,1,1.5] if ix else [8,9,10,11],ylim=(-.25,1.65) if ix else (7.82,11.13));a.grid()
 save('outputs' if ix else 'dynamics')
# Transfer across the entire sample
a=fg(466,260,(.12,.18,.83,.78))
x0=100*f.delta_TVD;y0=f.gap_change
a.axvline(0,c='#9AAFBA',lw=1.4);a.axhline(0,c='#9AAFBA',lw=1.4)
a.scatter(x0,y0,c=np.where(y0>0,purple,gr),s=52,alpha=.73,ec='white',lw=.6)
a.scatter(x0[k],y0[k],c=amb,s=245,marker='*',zorder=4)
tag(-.46,.698,'Kenya',amb,22,'right');tag(-4.18,-.45,'Narrower',gr,19,'left');tag(3.75,.56,'Wider',purple,19,'right')
a.set(xlim=(-4.35,4.1),ylim=(-.6,.83),xticks=[-4,-2,0,2,4],yticks=[-.4,0,.4,.8]);save('transfer')
a=bare(462,250)
for ix,(title,val,lo,hi) in enumerate([('Absolute error change',abs(f.delta_TVD)*100,0,4),('Aid share change (pp)',f.aid_change,-3,3),('Gap change (pp)',f.gap_change,-.55,.7)]):
 y=48+80*ix
 tag(13,y-25,title,ink,21,'left')
 tag(446,y-25,['3rd smallest',f'−{abs(f.aid_change.iloc[k]):.2f} · 2nd largest cut',f'+{f.gap_change.iloc[k]:.2f} · Largest rise'][ix],amb,20,'right')
 x0=lambda x:21+420*(x-lo)/(hi-lo)
 a.plot([20,443],[y,y],lw=1.5,c='#B9CED7')
 a.scatter(x0(val),np.full(len(val),y),marker='|',s=203,c=blue,alpha=.64,lw=1.4)
 a.scatter(x0(val[k]),y,s=162,c=amb,marker='D',ec='white',lw=1.4,zorder=5)
save('rank')
a=bare(463,245)
for i,(label,weight) in enumerate([('Both questions',.5),('Trust only',0)]):
 p,q=weight_curve.loc[weight_curve.weight_Q121.eq(weight), ['dist55','dist56']].to_numpy().reshape(2)
 y=56+104*i
 tag(10,y-30,label,ink,22,'left')
 tag(448,y-30,'Farther' if q>p else 'Closer',purple if q>p else gr,22,'right')
 for j,bv in enumerate([p,q]):
  a.add_patch(plt.Rectangle((74,y-9+29*j),bv*3680,20,color=co[1+j]))
  tag(7,y+29*j,M[j+1][4:7],co[1+j],21,'left')
  tag(85+bv*3680,y+29*j,f'{bv:.4f}',ink,20,'left')
save('dists')
# Alternative allocations and no-harm filter
a=bare(457,260)
for i in range(5):
 y=25+i*47;tag(3,y,'Survey' if i==0 else short[i],co[i],20,'left');x0=71
 for j,c in enumerate([blue,gr,amb]):
  wid=S[i,j]*381
  a.add_patch(plt.Rectangle((x0,y-18),wid-1.2,36,fc=c));tag(x0+wid/2,y,f'{100*S[i,j]:.1f}%','white',18)
  x0+=wid
save('portfolio')
a=bare(477,281)
for j,name in enumerate(['Growth','High risk','Low risk']):tag(139+j*131,18,name,ink,22)
for i in range(5):
 y=61+i*48;tag(5,y,short[i],co[i],22,'left')
 for j in range(3):
  delta=(X[i,j]-X[2 if j==0 else 1,j])*(1 if j==0 else -1)
  pos=delta>=-1e-10;c=gr if pos else '#A33A66'
  a.add_patch(plt.Rectangle((76+j*131,y-21),126,42,fc='#E1F4ED' if pos else '#F9EBF0'))
  tag(139+j*131,y,('%0.4f' if j==0 else '%0.3f')%X[i,j],c,22)
save('guard')
# Q121 shifts by sign across all 64
a=bare(466,240)
tag(305,15,'Only trust',ink,22)
for i,z0 in enumerate(['Closer','Farther']):
 tag(224+153*i,44,z0,ink,21);tag(130,94+87*i,z0,ink,21,'right')
 for j in range(2):
  n=int(np.sum(((f.dist_change>0)==bool(i))&((f.dist_change_no121>0)==bool(j))))
  a.add_patch(plt.Rectangle((150+153*j,55+87*i),147,82,fc='#E8F0F5' if i==j else '#FDEAD2'));tag(223+153*j,96+87*i,str(n),ink if i==j else amb,34)
tag(136,34,'Two items',gray,19,'right',True);save('switch')
# Transition flows for RQ1 or RQ3
a=bare(452,233)
for i,y0 in enumerate([35,152]):
 for j,t in enumerate(['Lower','Higher']):
  val=int(np.sum(((f.growth_change>0)==bool(1-i))&((f.groupA_change>0)==bool(j))))
  a.add_patch(plt.Rectangle((140+155*j,y0+6),150,74,color=['#D8EFEE','#F8E3EA'][j]))
  tag(216+155*j,y0+42,str(val),gr if not j else purple,34)
 tag(128,y0+42,['Faster','Slower'][i],ink,23,'right')
tag(217,17,'Less burden',ink,20);tag(371,17,'More burden',ink,20)
tag(128,17,'Growth',gray,20,'right',True);save('mix')

# Generate the numerical annotations from the same arrays that drive the charts.
# The manuscript describes this particular study. Refuse to reuse its narrative
# for a counterfactual with a different sign pattern or a different case rank.
from decimal import Decimal, ROUND_HALF_UP
def score_label(value):
 return str(Decimal(f'{value:.12f}').quantize(Decimal('0.001'), rounding=ROUND_HALF_UP))

joint_support = (f.groupA_change > 0) & (f.groupB_change > 0)
faster_both = (f.growth_change > 0) & joint_support
innovation = 100 * (1 - S[1:3, 2])
direct = 100 * S[1:3, 0] / S[1:3, :2].sum(axis=1)
if not (f.delta_TVD.abs().rank().iloc[k] == 3 and f.aid_change.rank().iloc[k] == 2
        and f.gap_change.idxmax() == k and f.gap_change.iloc[k] > 0
        and innovation[1] > innovation[0] and direct[1] < direct[0]
        and (f.loc[faster_both,'gap_change'] > 0).all()
        and ((f.groupA_change > 0) == (f.groupB_change > 0)).all()
        and vals['n'][2] > vals['n'][1] and vals['chi'][2] > vals['chi'][1]):
 raise ValueError("Review the annotations and case selection for these new inputs.")
labels = {
 'priorities': [' → '.join(score_label(u) for u in row) for row in P[1:3,k].T],
 'innovation': f'R&D share I rises from {innovation[0]:.2f}% to {innovation[1]:.2f}%.',
 'direct': f'Direct share within I falls from {direct[0]:.2f}% to {direct[1]:.2f}%.',
 'aid': f'Changing distribution alone gives {change[3]:.2f}% for aid.',
 'gap': f'Gap widens by {f.gap_change.iloc[k]:.2f} percentage points (pp).',
 'reversals': f'{(f.dist_change * f.dist_change_no121 < 0).sum()} of {len(f)} comparisons reverse.',
 'wider': f'All {faster_both.sum()} also saw a wider burden gap.'
}
(out / 'annotations.json').write_text(json.dumps(labels, indent=2, ensure_ascii=False), encoding='utf-8')
