"""Recompose vector panels for the 122 mm LNCS text block."""
from compose import Plate,gr,gray,blue,ink,navy,peach,amber,amb,lt,gc,boxw
from pathlib import Path
from lxml import etree as et
from copy import deepcopy
import json
D=Path('output')
def page(n,w,h):
 q=et.Element('{http://www.w3.org/2000/svg}svg',nsmap={None:'http://www.w3.org/2000/svg','xlink':'http://www.w3.org/1999/xlink'},width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
 q.set('font-family','Liberation Serif,Times New Roman,serif')
 return q
def finish(n,q):
 (D/f'Print-{n}.svg').write_bytes(et.tostring(q,encoding='utf-8'))
def draw(n,w,h,p):
 p.close()
 q=page(n,w,h)
 x=et.fromstring(''.join(p.svg+['</svg>']).encode())
 for e in x.xpath('./*[local-name()="g"]'):q.append(e)
 finish(n,q)
def first():
 p=Plate(1,'Model',540,'','')
 for i,x in enumerate([4,437]):
  p.panel('AB'[i],x,4,[416,666][i],475,['Aghion and Howitt (1992)','EthosGPT adds a shared fund'][i],['A cycle of innovation and replacement','One budget covers research and worker support.'][i],blue)
  p.say(40,97,357,53,'Patent profits and research costs',fs=23)
  p.box(40,177,357,50,navy,lt);p.img('firm',40,177,357,50)
  p.box(40,253,357,50,navy,'#DDECF8');p.img('rate',40,253,357,50)
  for j in [150,227]:p.ln([(218,j),(218,j+26)])
  for j in [0,1]:
   xx=35+j*187;mid=xx+88
   p.ln([(218,303),(218,315),(mid,315),(mid,332)])
   if j:
    p.say(xx,332,176,46,'Patent profits end',fs=20)
    p.say(xx,401,176,46,'Feedback to R&D',fs=20)
   else:
    p.box(xx,332,176,46,navy,lt);p.img('quality',xx,332,176,46)
    p.box(xx,401,176,46,navy,lt);p.img('growth',xx,401,176,46)
   p.ln([(mid,378),(mid,401)])
  p.ln([(310,447),(310,460),(16,460),(16,123),(40,123)])
  if i:
   p.say(431,97,210,53,'Funding priorities',amb,peach,22,1)
   for j,lab in enumerate(['R&D subsidies','Joint research','Transition aid']):
    y=[177,253,332][j]
    p.say(431,y,210,48,lab,amb,peach,21,1)
    p.ln([(641,123),(653,123),(653,y+24),(641,y+24)],amb,1,2.2,1)
    if j<2:p.ln([(431,y+24),(397,y+24)],amb,1,2.35,1)
   p.ln([(397,289),(415,289),(415,357),(431,357)],amb,1,2.3,1)
   p.ln([(536,380),(536,401)],amb,1,2.25,1)
   p.say(431,401,210,46,'Group burdens',amb,peach,21,1)
 draw(1,1107,483,p)
def audit():
 p=Plate(2,'Audit',1010,'','')
 for j,(t,u,asset) in enumerate([
 ('Which societies are included?','Symbols match the regional groups in B.','regions'),
 ('Where did errors change?','New minus old, × 100. Teal means less error.','regional'),
 ('Which views differ?','Mean predicted score minus survey score.','bias'),
 ('Do priorities matter?','Each vertex emphasizes one pair of items.','ternary'),
 ('How large are the changes?','Change in category error by society, × 100.','rug'),
 ('Which items drive the change?','Mean change in category error by item, × 100.','itemchange')]):
  h=[334,334,375,375,217,217][j];p.panel('ABCDEF'[j],4+(j%2)*564,[4,355,747][j//2],548,h,t,u,[gr,blue][j%2])
  p.img(asset,9,84,530,h-92-(42 if j==2 else 0))
  if j==2:p.endnote('○ GPT-5.5      ● GPT-5.6 Sol      * Wording mismatch',ink,21)
 draw(2,1120,968,p)
first()
audit()
dims={r['id']:r['xywh'] for r in json.loads(Path('layout.json').read_text())['panels']}
for n in [3,4,5]:
 x=et.parse(str(D/f'Gallery-{n}.svg'))
 q=page(n,1044,1600);y=4
 for j in range(0,6,2):
  dy=0
  for k in [0,1]:
   key=f'G{n}{"ABCDEF"[j+k]}';g=deepcopy(x.xpath(f'//*[@id="{key}"]')[0])
   _,_,w,h=dims[key];s=510/w
   g.set('transform',f'translate({4+k*526} {y}) scale({s:.7f})');q.append(g)
   dy=max(dy,h*s)
  y+=dy+16
 h=round(y-12);q.set('height',str(h));q.set('viewBox',f'0 0 1044 {h}');finish(n,q)
