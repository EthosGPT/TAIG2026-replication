"""Generate Draw.io group/vertex/edge XML and vector print masters from the same placements."""
from pathlib import Path
from lxml import etree as et
from urllib.parse import quote
from html import escape
import re,json,math
from formula import eq
from PIL import ImageFont
from matplotlib.font_manager import FontProperties, findfont
fonts = {b:findfont(FontProperties(family="Liberation Serif", weight="bold" if b else "normal"), fallback_to_default=False) for b in (True,False)}
D=Path('output');D.mkdir(exist_ok=True)
ink='#12344B';gray='#405869';gr='#007D74';pink='#B33B72';gc='#C9DDE3';blue='#3457BD';navy='#174F82';amb='#B0520D';amber='#D28320';lt='#EEF5FB';peach='#FFF5E8';white='#FFFFFF';soft='#EAF6F4'
cols=['#00796E','#1E61AF','#C44B0A','#7351A3','#966205'];W=1500
book=et.Element('mxfile',host='app.diagrams.net',agent='EthosGPT',compressed='false')
def a(e,tag,**attrs):return et.SubElement(e,tag,{k:str(v) for k,v in attrs.items()})
def boxw(v,fs,b):
 f=ImageFont.truetype(fonts[bool(b)],round(fs))
 return f.getlength(v)
manifest=[];HEAD={}
class Plate:
 def __init__(self,n,slug,h,title,sub):
  self.n=n;self.slug=slug;self.h=h;self.i=0;self.open=False;self.ox=0;self.oy=0;self.g='1';self.w=1500
  self.sheet=a(book,'diagram',id='gallery'+str(n),name='1 Theory comparison' if n==1 else f'{n} {slug}')
  self.root=a(a(self.sheet,'mxGraphModel',dx=W,dy=h,grid=1,gridSize=5,page=1,pageWidth=W,pageHeight=h,math=0,background='#FFFFFF'),'root')
  a(self.root,'mxCell',id='0');a(self.root,'mxCell',id='1',parent=0)
  self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{h}" viewBox="0 0 {W} {h}" font-family="Liberation Serif,Times New Roman,serif">',f'<title>{escape(title)}</title><rect width="100%" height="100%" fill="#fff"/>']
  self.t(17,47,title,40,ink,1);self.t(18,86,sub,26,gray)
  HEAD[n]=[slug,title,sub]
 def uid(self):
  self.i+=1;return 'p%d_%s_%s'%(self.n,self.g,self.i)
 def node(self,x,y,w,h,style,val='',id0=None):
  ident=id0 or self.uid()
  a(a(self.root,'mxCell',id=ident,parent=self.g,value=val,style=style,vertex=1),'mxGeometry',x=round(x,2),y=round(y,2),width=round(w,2),height=round(h,2),**{'as':'geometry'})
  return ident
 def t(self,x,y,v,fs=23,c=ink,b=0,align='left'):
  wid=boxw(v,fs,b)
  left=x-(wid/2 if align=='center' else wid if align=='right' else 0)
  if left<0 or left+wid>self.w+1:print('OVERFLOW',self.n,self.g,round(wid),round(left+wid-self.w),v)
  wid+=4
  xx=x-(wid/2 if align=='center' else wid if align=='right' else 0)
  i=self.node(xx,y-fs*.93,wid,fs*1.2,f'text;html=0;whiteSpace=nowrap;overflow=visible;align={align};verticalAlign=middle;spacing=0;fontFamily=Times New Roman;fontSize={fs};fontColor={c};fontStyle={int(b)};strokeColor=none;fillColor=none;',v)
  aa={'left':'start','center':'middle','right':'end'}[align]
  self.svg.append(f'<text id="{i}" x="{x}" y="{y}" font-size="{fs}" font-weight="{700 if b else 400}" text-anchor="{aa}" fill="{c}">{escape(v)}</text>')
 def box(self,x,y,w,h,border=navy,fill=white,r=9,sw=2,dash=0):
  ident=self.node(x,y,w,h,f'rounded={int(r>0)};absoluteArcSize=1;arcSize={r*2};strokeColor={border};strokeWidth={sw};fillColor={fill};dashed={dash};dashPattern=4 3;')
  self.svg.append(f'<rect id="{ident}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{border}" stroke-width="{sw}" stroke-dasharray="{"8 6" if dash else "none"}" fill="{fill}"/>')
 def ln(self,pts,c=navy,arrow=True,w=2.7,dash=0):
  ident=self.uid()
  e=a(self.root,'mxCell',id=ident,parent=self.g,value='',edge='1',style=f'edgeStyle=none;rounded=0;html=0;strokeColor={c};strokeWidth={w};endArrow={"block" if arrow else "none"};endFill=1;endSize=9;dashed={dash};dashPattern=3 2;')
  g=a(e,'mxGeometry',relative=1,**{'as':'geometry'})
  for k,(x,y) in zip(['sourcePoint','targetPoint'],[pts[0],pts[-1]]):a(g,'mxPoint',x=x,y=y,**{'as':k})
  if len(pts)>2:
   ar=a(g,'Array',**{'as':'points'})
   for x,y in pts[1:-1]:a(ar,'mxPoint',x=x,y=y)
  path=' '.join(str(x)+','+str(y) for x,y in pts)
  self.svg.append(f'<polyline id="{ident}" points="{path}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{"8 5" if dash else "none"}" fill="none"/>')
  if arrow:
   (u,v),(x,y)=pts[-2:];s=math.hypot(x-u,y-v);dx=(x-u)/s;dy=(y-v)/s
   self.svg.append(f'<path d="M{x},{y} L{x-dx*12+dy*5},{y-dy*12-dx*5} L{x-dx*12-dy*5},{y-dy*12+dx*5}Z" fill="{c}"/>')
 def close(self):
  if self.open:self.svg.append('</g>');self.open=False;self.g='1'
 def panel(self,label,x,y,w,h,title,sub='',color=gr,ds=0):
  self.close();self.w=w;self.ph=h
  ident='G'+str(self.n)+label
  self.node(x,y,w,h,'group;container=0;collapsible=0;recursiveResize=1;strokeColor=none;fillColor=none;',id0=ident)
  self.g=ident;self.svg.append(f'<g id="{ident}" transform="translate({x} {y})">');self.open=True
  self.box(0,0,w,h,color,white,18,2.25,ds)
  self.t(21,40,label,30,color,1);self.t(58,40,title,28,ink,1)
  if sub:self.t(21,73,sub,22,gray)
  self.cur={'id':ident,'title':title,'subtitle':sub,'xywh':[x,y,w,h],'marks':[]};manifest.append(self.cur)
 def img(self,key,x,y,w,h,relative=False):
  fn=Path('charts')/(key+'.svg')
  if not fn.exists():fn=Path('art')/(key+'.svg')
  xml=fn.read_text();xml=xml[xml.index('<svg'):];xml=re.sub('<metadata>.*?</metadata>','',xml,flags=re.S)
  _,_,iw,ih=[float(i) for i in re.search('viewBox="([^"]*)"',xml)[1].split()]
  sc=min(1 if key in eq else 1000,w/iw,h/ih);X=x+(w-iw*sc)/2;Y=y+(h-ih*sc)/2
  xml=xml.replace("font-family: 'Liberation Serif'","font-family: 'Liberation Serif','Times New Roman',serif")
  uri='data:image/svg+xml,'+quote(xml,safe='')
  i=self.node(X,Y,iw*sc,ih*sc,'shape=image;aspect=fixed;imageAspect=0;html=0;verticalAlign=bottom;image='+uri+';')
  idnew=i+'Z'
  q=xml[xml.index('>')+1:xml.rfind('</svg>')]
  q=re.sub('<style[^>]*>.*?</style>','',q,flags=re.S)
  q=re.sub(r'(id="|url\(#|xlink:href="#)([^")]+)',lambda m:m.group(1)+idnew+m.group(2),q)
  self.svg.append(f'<g id="{i}" transform="translate({X:.5f} {Y:.5f}) scale({sc:.7f})" stroke-linejoin="round">{q}</g>')
  self.cur['marks'].append([i,str(fn)])
 def body(self,key,top=87,lower=52):
  self.img(key,14,top,self.w-28,self.ph-top-lower)
 def endnote(self,s,c=ink,fs=22):
  self.t(self.w/2,self.ph-18,s,fs,c,0,'center')
 def say(self,x,y,w,h,lab,col=navy,fl=lt,fs=23,dashed=0):
  self.box(x,y,w,h,col,fl,9,1.8,dashed);self.t(x+w/2,y+h/2+fs*.32,lab,fs,col,1,'center')
 def foot(self,s):
  self.close();self.w=W;self.t(18,self.h-15,s,21,gray)
  assert boxw(s,21,0)<1295, s
  self.t(W-20,self.h-15,'ETHOSGPT    /    0'+str(self.n),19,gr,1,'right')
  self.svg.append('</svg>');(D/f'Gallery-{self.n}.svg').write_text('\n'.join(self.svg))
def first():
 p=Plate(1,'Model',1080,'Whose values guide technological change?','Aghion and Howitt explain how innovation sustains growth. EthosGPT asks whose views shape investment and worker support.')
 for n,x0 in enumerate([16,619]):
  p.panel('AB'[n],x0,112,[584,865][n],477,['Aghion & Howitt (1992)','EthosGPT retains the cycle and adds a shared fund'][n],['An innovation ends the previous monopoly.','A shared fund applies the same rule to survey responses or AI predictions.'][n],blue)
  mid=284
  p.say(58,98,450,51,'Expected patent profits and research costs')
  p.box(58,177,450,48,navy,lt);p.img('firm',58,177,450,48)
  p.box(58,253,450,49,navy,'#DDECF8');p.img('rate',58,253,450,49)
  for y in [149,225]:p.ln([(mid,y),(mid,y+28)])
  for j,u in enumerate([['',''],['Patent profits end','Feedback to R&D']]):
   x=58+j*235;c=x+107
   p.ln([(mid,302),(mid,314),(c,314),(c,333)])
   if j:p.say(x,333,215,45,u[0],navy,lt,21)
   else:p.box(x,333,215,45,navy,lt);p.img('quality',x,333,215,45)
   p.ln([(c,378),(c,402)])
   if j:p.say(x,402,215,45,u[1],navy,lt,21)
   else:p.box(x,402,215,45,navy,lt);p.img('growth',x,402,215,45)
  p.ln([(400,447),(400,461),(29,461),(29,123),(58,123)])
  if n:
   p.say(547,98,294,51,'Survey or AI → priorities',amb,peach,21,1)
   for j,(y,v) in enumerate([(177,'Direct R&D subsidy'),(253,'Joint R&D raises productivity'),(330,'Aid speeds recovery')]):
    p.say(547,y,294,48,v,amb,peach,21,1)
    if j<2:p.ln([(547,y+24),(508,y+24)],amber,1,2.35,1)
    p.ln([(841,124),(853,124),(853,y+24),(841,y+24)],amber,1,2.1,1)
   p.ln([(508,288),(526,288),(526,354),(547,354)],amb,1,2.25,1)
   p.ln([(694,378),(694,401)],amb,1,2.25,1)
   p.say(547,401,294,46,'Burden in each group',amb,peach,21,1)
 p.panel('C',16,609,370,413,'Whose views?', '64 societies, six survey items',gr)
 p.img('map',8,118,354,173);p.t(185,325,'The same questions,',24,ink,1,'center');p.t(185,355,'two model releases.',24,ink,1,'center');p.endnote('Compare both with the survey.',gray,21)
 p.panel('D',403,609,399,413,'Two budget choices','Opportunity, joint R&D and aid.',amber,1)
 p.img('choices0',29,113,340,66)
 p.t(199,214,'I  ·  Innovation share',23,navy,1,'center');p.t(199,253,'p  ·  Direct share within R&D',23,navy,1,'center')
 p.img('choices1',10,282,379,52);p.endnote('The three shares total 100%.',gray,21)
 p.panel('E',819,609,318,413,'Economic effects','One innovation process',blue)
 p.img('tech0',13,117,292,47);p.t(159,194,'Technology growth',23,navy,1,'center')
 p.ln([(23,220),(296,220)],gc,False,1.8)
 p.img('transition0',12,245,294,59);p.t(159,341,'Share still in transition',22,amb,1,'center');p.endnote('Compare each group i.',gray,21)
 p.panel('F',1154,609,330,413,'What can change?','Research choices to test',gr)
 for j,v in enumerate(['Survey items and language','Budget allocation rule','Firm and worker responses','Group protections']):
  p.say(16,101+68*j,298,44,v,gr,soft,20)
  if j<3:p.ln([(165,145+68*j),(165,169+68*j)],gr,1,2)
 p.endnote('Rerun the same comparison.',ink,21)
 p.foot('Blue retains the linear research case. Dashed amber denotes assumptions. The fund chooses spending. AI supplies estimates of survey answers.')
def audit():
 p=Plate(2,'Representation',1255,'Whose survey responses does a model update represent more closely?','Weighted World Values Survey   •   64 societies × 6 questions × 2 releases × 5 predictions = 3,840 response distributions')
 p.panel('A',16,112,758,437,'Where are the sampled societies?','Map symbols match the eight descriptive groupings in B.',gr)
 p.img('regions',14,78,730,320);p.endnote('Locations identify samples. Nearby marks are separated for visibility.',gray,21)
 p.panel('B',793,112,691,437,'Which regions changed?', 'Mean change in category (TVD) and ordered (W1) error.',blue)
 p.img('regional',18,80,655,288);p.t(22,391,'Lower error in teal, higher in magenta. Bars show 95% intervals.',21,ink);p.endnote('Open marks indicate an interval containing zero or fewer than five societies.',gray,20)
 p.panel('C',16,568,659,410,'Which views differ from the survey?','Signed score gap, averaged equally across societies.',gr)
 p.img('bias',23,77,611,278);p.endnote('○ GPT-5.5      ● GPT-5.6 Sol      * Wording mismatch.',ink)
 p.panel('D',694,568,790,410,'Does the choice of weights affect the verdict?','Each vertex puts all the weight on one pair of questions.',blue)
 p.img('ternary',38,81,714,319)
 p.panel('E',16,996,705,203,'How widely do the changes vary?',color=gr)
 p.img('rug',7,45,691,154)
 p.panel('F',741,996,743,203,'Which questions drive the mean change?',color=blue)
 p.img('itemchange',10,45,722,150)
 p.foot('E–F show ΔTVD × 100, newer minus older. In D, the solid line marks an upper 95% confidence limit of zero. The star gives equal weights.')
def budget():
 p=Plate(3,'Transmission',1030,'Why can research funding rise when the innovation score barely changes?','Kenya stress test   •   The third-smallest absolute change in error coincides with the largest increase in the simulated burden gap.')
 p.panel('A',16,110,460,429,'What did the AI predict?','Kenya. Item scores run from 0 to 1.',gr);p.body('heat',80,49);p.endnote('* Wording differs from the survey.',gray,20)
 p.panel('B',495,110,457,429,'Which priorities change?','GPT-5.5 → GPT-5.6 Sol.',amber,1)
 for i,(t,st) in enumerate(zip(['Opportunity','Coordination','Worker support'], labels['priorities'], strict=True)):
  y=117+93*i;p.t(19,y,t,23,amb,1);p.t(433,y,st,23,ink,1,'right');p.img('priorities'+str(i),30,y+12,397,33)
  if i<2:p.ln([(19,y+61),(436,y+61)],gc,0,1.3)
 p.endnote('q = mean item score. Equal weights, w = ½.',gray,21)
 p.panel('C',971,110,513,429,'How is the budget split?','Budget shares total 100% for each model.',amber,1)
 p.img('flow',10,84,493,255)
 p.t(256,363,labels['innovation'],22,ink,1,'center');p.endnote(labels['direct'],gray,21)
 p.panel('D',16,558,505,415,'Which answers move funding?','Aid share (%) after replacing predictions.',gr)
 p.body('swap',87,49);p.endnote(labels['aid'],gr,21)
 p.panel('E',540,558,469,415,'How do firms respond?','GPT-5.5 → GPT-5.6 Sol.',blue)
 p.img('eq',15,88,437,260);p.endnote('More R&D labor and higher research productivity.',ink,20)
 p.panel('F',1028,558,456,415,'Who is still in transition?','Share of each worker group in transition.',blue);p.body('gap',91,60);p.endnote(labels['gap'],amb,20)
 p.foot('Scores compare GPT-5.5 and GPT-5.6 Sol with the World Values Survey. High-risk workers face more displacement and slower unaided recovery.')
def plan_key(p,y):
 # Samples have the same line patterns as the paths, including dotted Fit and dash-dot Gain.
 def sample(i,x0,x1,h):
  d=['9 4',None,None,'2.6 4.2','15 4 2.6 4'][i]
  p.ln([(x0,h),(x1,h)],cols[i],0,3.0,int(bool(d)))
  if d:
   p.svg[-1]=p.svg[-1].replace('8 5',d)
   node=p.root[-1]
   node.set('style',node.get('style').replace('dashPattern=3 2','dashPattern='+d))
 for i,x,t in [(0,16,'Survey'),(1,145,'GPT-5.5'),(2,283,'GPT-5.6 Sol')]:
  sample(i,x,x+38,y-6)
  p.t(x+45,y,t,20.5,cols[i],1)
 for i,dy,tag,desc in [(3,33,'Fit','5.6 growth with 5.5 burden limits'),(4,65,'Gain','Faster growth, less burden vs. Fit')]:
  sample(i,16,59,y+dy-6)
  p.t(68,y+dy,tag,21,cols[i],1)
  p.t(130,y+dy,desc,20,ink)
def frontier():
 p=Plate(4,'Redesign',1080,'Can the same budget protect both groups while sustaining innovation?','Kenya stress test   •   Compare the survey, two AI releases and two alternative allocations under identical economic constraints.')
 p.panel('A',16,112,494,437,'What can the budget achieve?','Kenya. Growth and two transition burdens.',blue);p.body('solid',79,34);p.endnote('Open marks show nearest frontier points.',gray,21)
 p.panel('B',529,112,445,437,'Where are the five plans?','High-risk workers in transition (%)',gr)
 p.body('projection',78,63);p.endnote('Technology growth per model time unit (%)',gray,20)
 p.panel('C',993,112,491,437,'Which plans improve on 5.6?','Growth holds or rises. Neither burden rises.',amber,1);p.body('policy',80,37);p.endnote('Green marks feasible improvements and ties.',gray,21)
 p.panel('D',16,568,510,454,'Can one indicator flip the verdict?','Frontier distance (5.6 − 5.5) × 1,000.',gr)
 p.img('sweep',8,87,494,251);p.t(255,366,'Q121 weight in the coordination index (%)',21,gray,0,'center');p.endnote('Q121 asks how immigration affects society.',gr,21)
 p.panel('E',545,568,448,454,'How does adjustment unfold?','High-risk workers in transition (%)',blue)
 p.img('dynamics',8,83,432,207);p.t(224,312,'Model time, starting at 8% in transition',20,gray,0,'center')
 plan_key(p,352)
 p.panel('F',1012,568,472,454,'Can both groups be protected?','Green meets a threshold. All values in %.',amber,1)
 p.img('guard',10,86,451,273);p.t(236,380,'Growth must reach the GPT-5.6 Sol rate.',21,ink,1,'center');p.endnote('Burden caps use each group’s GPT-5.5 rate.',gray,21)
 p.foot('WVS = World Values Survey. Fit best meets priorities under the limits. Gain funds subsidies, joint work and aid at 49%, 17% and 34%.')
def impacts():
 p=Plate(5,'Use',1060,'Which decisions should researchers and communities revisit before deployment?','SDG 8   /   Decent work and economic growth      •      SDG 10   /   Reduced inequalities      •      64 profiles under shared assumptions')
 p.panel('A',16,112,484,425,'AI teams  /  Look past accuracy','Change in the burden gap (percentage points)',gr)
 p.img('transfer',8,87,469,244);p.t(242,350,'Change in category error (TVD × 100)',21,gray,0,'center');p.endnote('Replay decisions when a model changes.',gr,22)
 p.panel('B',519,112,473,425,'Researchers  /  Explain case choice','Each tick is a society. Kenya is the diamond.',blue)
 p.img('rank',12,91,448,259);p.endnote('pp = percentage points.',gr,22)
 p.panel('C',1011,112,473,425,'Communities  /  Test the proxy','Closer to the frontier after the update?',gr)
 p.img('switch',10,93,452,230);p.t(236,352,labels['reversals'],21,amb,1,'center');p.endnote('Two items = trust and immigration.',gr,22)
 p.panel('D',16,557,484,443,'Policy teams  /  Set safeguards','How often did both burdens rise as growth rose?',blue)
 p.img('mix',12,95,459,239);p.t(242,365,labels['wider'],22,ink,1,'center');p.endnote('Set a ceiling for each group before rollout.',gr,22)
 p.panel('E',519,557,473,443,'Investment committees  /  Replay','Kenya. Shares total 100% before rounding.',amber,1)
 p.img('portfolio',11,85,450,247)
 for x,t,c in [(79,'Direct R&D',blue),(236,'Joint R&D',gr),(387,'Aid',amb)]:p.t(x,364,t,22,c,1,'center')
 p.endnote('Fit best reflects priorities under limits.',gr,22)
 p.panel('F',1011,557,473,443,'Growth researchers  /  Output','Kenya. Expected output vs. GPT-5.5 (%)',blue)
 p.img('outputs',10,83,453,205);p.t(236,306,'Model time',20,gray,0,'center')
 plan_key(p,347)
 p.foot('Survey = World Values Survey. Fit meets the safeguards. Gain spends 49% on subsidies, 17% on joint work and 34% on aid.')
if __name__=="__main__":
 labels = json.loads(Path('charts/annotations.json').read_text(encoding='utf-8'))
 for fun in [first,audit,budget,frontier,impacts]:fun()
 Path('EthosGPT-Galleries.drawio').write_bytes(et.tostring(book,encoding='UTF-8',pretty_print=True))
 Path('layout.json').write_text(json.dumps({'headers':HEAD,'panels':manifest},indent=2,ensure_ascii=False))
