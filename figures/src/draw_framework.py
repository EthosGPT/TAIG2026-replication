"""EthosGPT Figure 1. All labels and connectors are editable below.
Tabler vector coordinates and their MIT notice are included at the end.
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import patches as mp
from matplotlib.path import Path as MplPath
from matplotlib.transforms import Affine2D

def draw_framework():
    """Return the paper's framework as a vector-ready Matplotlib figure."""
    # All positions are expressed in the same top-left coordinate system.
    W,H=1020,972
    ink='#12344B'; teal='#00786F'; blue='#194F87'; amber='#A54B0B'
    quiet='#35536A'; mint='#EBF7F4'; ice='#EFF5FC'; sand='#FFF5E7'
    with mpl.rc_context({'font.family':'STIXGeneral','mathtext.fontset':'stix'}):
        fig=plt.figure(figsize=(W/72,H/72),facecolor='white')
        ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,W),ylim=(H,0));ax.axis('off')
        y_shift=0
        def label(x,y,msg,size=23,color=ink,bold=False,ha='center'):
            return ax.text(x,y+y_shift,msg,ha=ha,va='center',fontsize=size,fontname='STIXGeneral',
                           fontweight='bold' if bold else 'normal',color=color,zorder=8)
        def box(x,y,w,h,fill,edge='none',rad=12,width=1.7,dash=False):
            patch=mp.FancyBboxPatch((x,y+y_shift),w,h,boxstyle=f'round,pad=0,rounding_size={rad}',
                    fc=fill,ec=edge,lw=width,ls=(0,(4,3)) if dash else '-')
            ax.add_patch(patch)
        def connector(points,color=blue,head=True,dash=False,lw=2.5):
            points=[(xx,yy+y_shift) for xx,yy in points]
            x,y=zip(*points)
            ax.plot(x,y,c=color,lw=lw,ls=(0,(3,2)) if dash else '-',solid_capstyle='round',zorder=4)
            if head:
                (a,b),(c,d)=points[-2:]
                mag=((a-c)**2+(b-d)**2)**.5
                u=(c-a)/mag;v=(d-b)/mag
                ax.add_patch(mp.Polygon([(c,d),(c-12*u+5*v,d-12*v-5*u),(c-12*u-5*v,d-12*v+5*u)],
                                         closed=True,fc=color,ec='none',zorder=5))
        def pictogram(name,x,y,size,color,badge=False):
            if badge:
                for offset,fill in [(5,color),(0,'white')]:
                    box(x-size*.68,y-size*.68+offset,size*1.36,size*1.36,fill,color,12,1.7)
            parts=TABLER[name]
            shape=MplPath([(p[1],p[2]) for p in parts],[p[0] for p in parts])
            tr=Affine2D().scale(size/24).translate(x-size/2,y+y_shift-size/2)
            ax.add_patch(mp.PathPatch(shape, transform=tr+ax.transData,fc='none',ec=color,
                lw=size*.067,joinstyle='round',capstyle='round',zorder=6))
        # A. Two sources describe the same six views. Compare before simulating.
        box(3,3,1014,276,'white',teal)
        label(23,32,'A   Whose views does the model represent?',28,teal,True,'left')
        pictogram('users-group',56,95,43,teal,True)
        label(99,80,'Residents',25,ink,True,'left')
        label(99,109,'Survey answers',22,quiet,False,'left')
        label(292,94,'vs.',22,teal,True)
        pictogram('cpu',356,95,42,teal,True)
        label(399,80,'AI predictions',25,ink,True,'left')
        label(399,109,'Two model releases',22,quiet,False,'left')
        connector([(607,63),(607,128)],'#BAD9D6',False,False,1.6)
        pictogram('chart-histogram',655,94,43,teal)
        label(698,80,'Representation error',24,ink,True,'left')
        label(698,109,'Category and ordered errors',22,quiet,False,'left')
        columns=[174,510,846]
        for x,title,desc in zip(columns,['Opportunity','Coordination','Distribution'],
            ['Q48 Control  ·  Q159 Science','Q57 Trust  ·  Q121 Immigration','Q106 Equality  ·  Q108 Self-reliance']):
            box(x-158,146,316,116,mint)
            label(x,170,title,24,teal,True)
            label(x,201,desc,21.0,ink)
            formula=[r'$O=(q_{48}+q_{159})/2$',r'$J=(1-w)q_{57}+wq_{121}$',r'$T=(q_{106}+1-q_{108})/2$'][columns.index(x)]
            label(x,237,formula,23,ink)
            connector([(x,262),(x,299)],amber,dash=True)
        # B. A proposed institution assigns the interpretation, with a shared budget.
        y_shift=38
        box(3,263,1014,232,sand,amber,12,1.9,True)
        pictogram('building-bank',51,313,42,amber,True)
        label(99,291,'B   The fund divides one budget',27,amber,True,'left')
        label(772,291,r'$S=O+J+T$',25,ink)
        label(99,325,r'1   Innovation vs. aid  $(I)$',23,ink,False,'left')
        label(406,325,r'2   Direct vs. joint research within innovation  $(p)$',23,ink,False,'left')
        for x,title,desc,formula,icon in zip(columns,
            [r'R&D subsidy  $\sigma$',r'Joint research  $c$',r'Transition aid  $a$'],
            ['Firms hire researchers','Labs share resources','Workers retrain'],
            [r'$s_R=I\,p=O/S$',r'$s_J=I(1-p)=J/S$',r'$s_A=1-I=T/S$'],
            ['building-factory-2','microscope','school']):
            box(x-158,354,316,125,'white','#E8BF91',10,1.5)
            pictogram(icon,x-120,391,40,amber)
            label(x+21,389,title,24,ink,True)
            label(x,424,desc,22,quiet)
            label(x,456,formula,24,ink)
            connector([(x,479),(x,516)],amber,dash=True)
        # C. Both research inputs affect arrival. Replacement feeds back into hiring.
        box(3,518,663,259,ice,blue)
        label(24,545,'C   Creative destruction',26,blue,True,'left')
        label(649,545,'Aghion & Howitt (1992)',21,blue,False,'right')
        box(42,568,279,52,'white','#BED0E7')
        box(349,568,300,52,'white','#BED0E7')
        label(181,595,r'Research labor  $n$',23,ink)
        label(499,595,r'Productivity  $\chi(c)$',23,ink)
        for x in (181,499):connector([(x,620),(x,636)])
        box(42,637,607,53,'white',blue)
        pictogram('bulb',78,663,38,blue)
        label(345,665,r'Innovation arrives at rate  $\lambda=\chi(c)n$',25,blue,True)
        connector([(181,690),(181,709)])
        pictogram('file-certificate',71,736,38,blue)
        label(104,724,'Patent profits end',22,ink,True,'left')
        label(104,751,'Feedback to R&D',21,blue,False,'left')
        connector([(49,736),(22,736),(22,594),(41,594)])
        label(502,730,r'Quality rises by a factor $\gamma$',22,ink)
        connector([(501,690),(501,708)])
        # D. The same innovations can displace workers. Assistance alters both rates.
        box(680,518,337,259,sand,amber,12,1.9,True)
        label(848,545,'D   Worker transitions',25,amber,True)
        pictogram('user-check',848,591,43,amber)
        label(848,630,'High-risk workers face',22,ink)
        label(848,660,'more displacement.',22,ink)
        connector([(649,663),(701,663)],amber,dash=True)
        label(848,706,'Aid limits disruption',22,amber,True)
        label(848,736,'and speeds recovery.',22,amber,True)
        # E and F. Keep all three outcomes, even when the gap narrows.
        for x in [426,848]:connector([(x,778),(x,797)],blue if x==426 else amber,True,x==848)
        for x,icon,head,eq,txt in [
            (3,'trending-up','E   Efficiency',r'$g=\lambda\,\ln\gamma$','Log quality growth per unit of time'),
            (518,'scale','F   Equity',r'$u_{\rm hi}^*,\ u_{\rm lo}^*,\ u_{\rm hi}^*-u_{\rm lo}^*$','In transition by risk group and gap')]:
            box(x,799,499,132,'white',ink,12,1.9)
            pictogram(icon,x+53,852,48,blue if x==3 else amber,True)
            label(x+110,831,head,27,ink,True,'left')
            label(x+110,871,eq,27,ink,False,'left')
            label(x+249,908,txt,22,quiet)
    return fig

# Tabler Icons, https://github.com/tabler/tabler-icons. Converted from SVG to Matplotlib paths.
# MIT License
#
# Copyright (c) 2020-2026 Paweł Kuna
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
TABLER = {
    'users-group': [[1,10.0,13.0],[4,10.0,14.105],[4,10.895,15.0],[4,12.0,15.0],[4,13.105,15.0],[4,14.0,14.105],[4,14.0,13.0],[4,14.0,11.895],[4,13.105,11.0],[4,12.0,11.0],[4,10.895,11.0],[4,10.0,11.895],[4,10.0,13.0],[1,8.0,20.0],[4,8.0,18.895],[4,8.895,18.0],[4,10.0,18.0],[2,14.0,18.0],[4,15.105,18.0],[4,16.0,18.895],[4,16.0,20.0],[4,16.0,20.552],[4,15.552,21.0],[4,15.0,21.0],[2,9.0,21.0],[4,8.448,21.0],[4,8.0,20.552],[4,8.0,20.0],[1,15.0,5.0],[4,15.0,6.105],[4,15.895,7.0],[4,17.0,7.0],[4,18.105,7.0],[4,19.0,6.105],[4,19.0,5.0],[4,19.0,3.895],[4,18.105,3.0],[4,17.0,3.0],[4,15.895,3.0],[4,15.0,3.895],[4,15.0,5.0],[1,17.0,10.0],[2,19.0,10.0],[4,20.105,10.0],[4,21.0,10.895],[4,21.0,12.0],[4,21.0,12.552],[4,20.552,13.0],[4,20.0,13.0],[2,18.0,13.0],[1,5.0,5.0],[4,5.0,6.105],[4,5.895,7.0],[4,7.0,7.0],[4,8.105,7.0],[4,9.0,6.105],[4,9.0,5.0],[4,9.0,3.895],[4,8.105,3.0],[4,7.0,3.0],[4,5.895,3.0],[4,5.0,3.895],[4,5.0,5.0],[1,6.0,13.0],[2,4.0,13.0],[4,3.448,13.0],[4,3.0,12.552],[4,3.0,12.0],[4,3.0,10.895],[4,3.895,10.0],[4,5.0,10.0],[2,7.0,10.0]],
    'cpu': [[1,5.0,6.0],[4,5.0,5.448],[4,5.448,5.0],[4,6.0,5.0],[2,18.0,5.0],[4,18.552,5.0],[4,19.0,5.448],[4,19.0,6.0],[2,19.0,18.0],[4,19.0,18.552],[4,18.552,19.0],[4,18.0,19.0],[2,6.0,19.0],[4,5.448,19.0],[4,5.0,18.552],[4,5.0,18.0],[2,5.0,6.0],[1,9.0,9.0],[2,15.0,9.0],[2,15.0,15.0],[2,9.0,15.0],[2,9.0,9.0],[1,3.0,10.0],[2,5.0,10.0],[1,3.0,14.0],[2,5.0,14.0],[1,10.0,3.0],[2,10.0,5.0],[1,14.0,3.0],[2,14.0,5.0],[1,21.0,10.0],[2,19.0,10.0],[1,21.0,14.0],[2,19.0,14.0],[1,14.0,21.0],[2,14.0,19.0],[1,10.0,21.0],[2,10.0,19.0]],
    'chart-histogram': [[1,3.0,3.0],[2,3.0,21.0],[2,21.0,21.0],[1,20.0,18.0],[2,20.0,21.0],[1,16.0,16.0],[2,16.0,21.0],[1,12.0,13.0],[2,12.0,21.0],[1,8.0,16.0],[2,8.0,21.0],[1,3.0,11.0],[4,9.0,11.0],[4,8.0,6.0],[4,12.0,6.0],[4,16.0,6.0],[4,15.0,11.0],[4,21.0,11.0]],
    'building-bank': [[1,3.0,21.0],[2,21.0,21.0],[1,3.0,10.0],[2,21.0,10.0],[1,5.0,6.0],[2,12.0,3.0],[2,19.0,6.0],[1,4.0,10.0],[2,4.0,21.0],[1,20.0,10.0],[2,20.0,21.0],[1,8.0,14.0],[2,8.0,17.0],[1,12.0,14.0],[2,12.0,17.0],[1,16.0,14.0],[2,16.0,17.0]],
    'building-factory-2': [[1,3.0,21.0],[2,21.0,21.0],[1,5.0,21.0],[2,5.0,9.0],[2,10.0,13.0],[2,10.0,9.0],[2,15.0,13.0],[2,19.0,13.0],[1,19.0,21.0],[2,19.0,13.0],[2,17.564,3.426],[4,17.527,3.181],[4,17.317,3.0],[4,17.069,3.0],[2,15.924,3.0],[4,15.679,3.0],[4,15.47,3.177],[4,15.43,3.418],[2,14.0,12.0],[1,9.0,17.0],[2,10.0,17.0],[1,14.0,17.0],[2,15.0,17.0]],
    'microscope': [[1,5.0,21.0],[2,19.0,21.0],[1,6.0,18.0],[2,8.0,18.0],[1,7.0,18.0],[2,7.0,21.0],[1,9.0,11.0],[2,12.0,14.0],[2,18.0,8.0],[2,15.0,5.0],[2,9.0,11.0],[1,10.5,12.5],[2,9.0,14.0],[1,17.0,3.0],[2,20.0,6.0],[1,12.0,21.0],[4,14.556,21.0],[4,16.832,19.381],[4,17.669,16.966],[4,18.507,14.551],[4,17.722,11.87],[4,15.715,10.288]],
    'school': [[1,22.0,9.0],[2,12.0,5.0],[2,2.0,9.0],[2,12.0,13.0],[2,22.0,9.0],[2,22.0,15.0],[1,6.0,10.6],[2,6.0,16.0],[4,6.0,17.657],[4,8.686,19.0],[4,12.0,19.0],[4,15.314,19.0],[4,18.0,17.657],[4,18.0,16.0],[2,18.0,10.6]],
    'trending-up': [[1,3.0,17.0],[2,9.0,11.0],[2,13.0,15.0],[2,21.0,7.0],[1,14.0,7.0],[2,21.0,7.0],[2,21.0,14.0]],
    'scale': [[1,7.0,20.0],[2,17.0,20.0],[1,6.0,6.0],[2,12.0,5.0],[2,18.0,6.0],[1,12.0,3.0],[2,12.0,20.0],[1,9.0,12.0],[2,6.0,6.0],[2,3.0,12.0],[4,3.0,13.657],[4,4.343,15.0],[4,6.0,15.0],[4,7.657,15.0],[4,9.0,13.657],[4,9.0,12.0],[1,21.0,12.0],[2,18.0,6.0],[2,15.0,12.0],[4,15.0,13.657],[4,16.343,15.0],[4,18.0,15.0],[4,19.657,15.0],[4,21.0,13.657],[4,21.0,12.0]],
    'bulb': [[1,3.0,12.0],[2,4.0,12.0],[1,12.0,3.0],[2,12.0,4.0],[1,20.0,12.0],[2,21.0,12.0],[1,5.6,5.6],[2,6.3,6.3],[1,18.4,5.6],[2,17.7,6.3],[1,9.0,16.0],[4,7.278,14.709],[4,6.576,12.461],[4,7.257,10.419],[4,7.937,8.377],[4,9.848,7.0],[4,12.0,7.0],[4,14.152,7.0],[4,16.063,8.377],[4,16.743,10.419],[4,17.424,12.461],[4,16.722,14.709],[4,15.0,16.0],[4,14.208,16.784],[4,13.837,17.898],[4,14.0,19.0],[4,14.0,20.105],[4,13.105,21.0],[4,12.0,21.0],[4,10.895,21.0],[4,10.0,20.105],[4,10.0,19.0],[4,10.163,17.898],[4,9.792,16.784],[4,9.0,16.0],[1,9.7,17.0],[2,14.3,17.0]],
    'file-certificate': [[1,14.0,3.0],[2,14.0,7.0],[4,14.0,7.552],[4,14.448,8.0],[4,15.0,8.0],[2,19.0,8.0],[1,5.0,8.0],[2,5.0,5.0],[4,5.0,3.895],[4,5.895,3.0],[4,7.0,3.0],[2,14.0,3.0],[2,19.0,8.0],[2,19.0,19.0],[4,19.0,20.105],[4,18.105,21.0],[4,17.0,21.0],[2,12.0,21.0],[1,3.0,14.0],[4,3.0,15.657],[4,4.343,17.0],[4,6.0,17.0],[4,7.657,17.0],[4,9.0,15.657],[4,9.0,14.0],[4,9.0,12.343],[4,7.657,11.0],[4,6.0,11.0],[4,4.343,11.0],[4,3.0,12.343],[4,3.0,14.0],[1,4.5,17.0],[2,3.0,22.0],[2,6.0,20.5],[2,9.0,22.0],[2,7.5,17.0]],
    'user-check': [[1,8.0,7.0],[4,8.0,9.209],[4,9.791,11.0],[4,12.0,11.0],[4,14.209,11.0],[4,16.0,9.209],[4,16.0,7.0],[4,16.0,4.791],[4,14.209,3.0],[4,12.0,3.0],[4,9.791,3.0],[4,8.0,4.791],[4,8.0,7.0],[1,11.537,21.0],[2,7.0,21.0],[4,5.895,21.0],[4,5.0,20.105],[4,5.0,19.0],[4,5.0,16.791],[4,6.791,15.0],[4,9.0,15.0],[2,15.0,15.0],[4,15.678,15.0],[4,16.317,15.169],[4,16.877,15.467],[1,15.0,19.0],[2,17.0,21.0],[2,21.0,17.0]],
}
