/* Local, fictional examples. All calculations use engine.js. */
(() => {
'use strict';
const $=id=>document.getElementById(id);
const many=(s)=>Array.from(document.querySelectorAll(s));
const C=['#65efd1','#92c3ff','#ffcc80','#e4b3fa','#f0f7ff'];
let picked=-1;
let zh=false,tab=0,site=0,weight=.5,choice='new',manual=null,plans,active,split=.65,inv=.7;
const say=(a,b)=>zh?b:a;
const pct=(v,d=1)=>v.toFixed(d)+'%';
const unsigned=(v,d=2)=>Math.abs(v).toFixed(d);
function sign(x,d){
 if(Math.abs(x)<.5*10**(-d))return (0).toFixed(d);
 return (x<0?'−':'+')+unsigned(x,d)
}
const names=()=>say({old:'Earlier AI',new:'Updated AI',survey:'Survey',fit:'Fit',gain:'Gain',custom:'Your plan'},
 {old:'旧版 AI',new:'新版 AI',survey:'调查',fit:'约束方案 Fit',gain:'示例方案 Gain',custom:'你的方案'});
const rows=()=>['survey','old','new','fit','gain','custom'].filter(k=>plans[k]&&(k!=='custom'||manual));
const icon=n=>'<svg aria-hidden="true"><use href="#'+n+'"/></svg>';
function label(id,value){$(id).title=value;$(id).setAttribute('aria-label',value)}
function motion(){
 $('motionIcon').setAttribute('href',City.paused?'#playIcon':'#stopIcon');
 label('motion',City.paused?say('Play lights','播放灯光'):say('Pause lights','暂停灯光'))
}
function language(){
 document.documentElement.lang=zh?'zh-CN':'en';
 document.title=say('EthosGPT · The innovation trade-off','EthosGPT · 创新与转型');
 many('[data-t]').forEach(el=>{el.innerHTML=el.dataset.t.split('|')[zh?1:0]});
 $('site').replaceChildren(...Ethos.communities.map((x,i)=>new Option(zh?x.zh:x.name,String(i))));
 label('site',say('Select a fictional community','选择虚构社区'));
 label('guide',say('How it works','使用指南'));label('home',say('Reset view','还原视角'));label('close',say('Close','关闭'));
 label('city',say('Drag or use the arrow keys to rotate. Select a district or its label to follow the money. Home resets the view.','拖动或按方向键旋转，点选园区或标签追踪资金去向。Home 键恢复视角。'));
 $('walk').innerHTML=say([
  'Select Earlier AI and then Updated AI. Both advisers describe the same fictional community. Compare their six estimates with the survey under Cultural values.',
  'Notice which share of the fund moves from worker assistance to innovation. Do more workers remain in transition?',
  'Try Fit protections. The fund must keep the updated growth rate and respect a long-run burden limit for each group. Compare Gain or drag either slider to make your own plan.',
  'Test how much the result depends on your assumptions. Under Cultural values, set the weight on immigration attitudes to zero. Only trust now represents cooperation.'
 ],[
  '选择旧版 AI，再切换到新版 AI。两个版本描述同一个虚构社区。在「文化价值观」中，将两版预测与调查的六项分数进行对比。',
  '观察从转型援助转到创新的资金占比。仍在转型中的劳动者是否更多？',
  '选择约束方案 Fit。资金分配需要保持新版的增长速度，同时限制各组的长期转型负担。再试试 Gain，或拖动滑块自行分配。',
  '在「文化价值观」中将移民态度权重调为零。此时只用信任衡量协作意愿。原先的结论是否仍然成立？'
 ]).map(t=>'<li>'+t+'</li>').join('');
 $('methodBody').innerHTML=methods();motion()
}
function methods(){
 const blocks=say([
  ['What changes when the adviser updates?',
   'Public agencies, investors and worker representatives can use the same fund to support new technology and to help people adapt. Six invented scores on a scale from zero to one describe each community. The mock survey stays fixed. Two fictional advisers estimate the same six scores differently. No live language model runs here.',
   'The scores describe perceived control over life, opportunity through science, trust, attitudes to immigration, income equality and personal responsibility. Which scores could stand for cooperation in your community?'],
  ['How do the six scores become three spending shares?',
   'Opportunity O = (control + science) / 2. Cooperation J = (1 − w) × trust + w × immigration. Support T = (equality + 1 − personal responsibility) / 2. The weight w is an assumption about which attitudes matter.',
   'Divide each priority by O + J + T. The resulting shares fund research hiring, joint projects and worker assistance. Hiring and joint projects together form the innovation budget. The second slider divides only the innovation budget. All three shares divide the same fund, fixed at 0.03 of normalized labor.'],
  ['Why might a better prediction leave more people in transition?',
   'In Aghion and Howitt’s growth mechanism, a new invention replaces a technology and ends incumbent profits. EthosGPT adds the funding decision and two worker groups. Subsidies reduce the cost of hiring, and joint projects improve research productivity. Innovation arrives at rate λ = productivity × researchers. Growth is 100 × λ × ln(1.08) per model time unit.',
   'In each group, the long-run share in transition equals entry divided by entry plus recovery. Innovation increases entry. Assistance reduces entry and accelerates recovery. The loss of workers in transition affects production, expected profits and research hiring. A smaller gap alone need not improve conditions for either group.'],
  ['What do Fit, Gain and the frontier mean?',
   'Fit gives the highest weighted log score for the updated priorities under a growth floor from Updated AI and two separate long-run burden ceilings from Earlier AI. Temporary increases remain possible during adjustment. It appears only when the capacity-bound solution is certified. A disabled button leaves feasibility unresolved. Gain tests a fixed 49%, 17%, 34% split. Its name is a scenario label, not a promise.',
   'For the default technology we trace the zero-joint-spending edge of the allocation set. Distance is the shortest Euclidean distance across growth and both burdens, with each dimension divided by its feasible range. A new technology would require a new frontier.'],
  ['How can I reproduce the calculation?',
   'Read six scores → form three priorities → normalize the shares or apply your plan → solve research hiring by bisection → compute innovation and both transition shares → compare with Earlier AI at the same weight. Dynamic paths also solve the patent equation with a long-run terminal value. The table reports steady states.',
   'Only three fictional communities are available. The examples illustrate a mechanism. They make no forecasts about countries. The paper compares response distributions across 64 societies with separately licensed inputs. Rebuild the empirical study using the GitHub guide.']
 ],[
  ['AI 更新改变了什么？','公共部门、投资机构和劳动者代表可以用同一笔资金支持新技术并帮助劳动者转型。每个虚构社区有六项取值为 0 到 1 的虚构分数。模拟调查保持不变，两个虚构 AI 顾问给出不同估计。应用不调用语言模型。','六项分数分别衡量个人掌控感、科学带来的机会、信任、移民态度、收入平等和个人责任。在你的社区，哪些问题更能反映合作意愿？'],
  ['六项分数如何影响三笔支出？','机会 O =（掌控感 + 科学机会）/ 2。协作 J =（1 − w）× 信任 + w × 移民态度。转型支持 T =（收入平等 + 1 − 个人责任）/ 2。移民态度的权重 w 是可以检验的假设。','三项分数分别除以 O + J + T，得到研发招聘补贴、联合研究和转型援助占总资金的比例。前两者合计为创新投资，第二个滑块只调整创新投资的内部分配。资金总量设为归一化劳动资源的 0.03。'],
  ['为什么预测更准确，仍在转型的劳动者却可能更多？','在阿吉翁和豪伊特的创造性毁灭模型中，创新替代旧技术并终止原有专利利润。EthosGPT 加入了资金分配和两组劳动者。补贴降低研发人员的招聘成本，联合项目提升研发生产率。创新到达强度 λ = 研发生产率 × 研发人员投入。每单位模型时间内技术增长率为 100 × λ × ln(1.08)。','各组长期转型占比等于进入率除以进入率与恢复率之和。创新加快会提高进入率，援助降低进入率并加快恢复。转型中的劳动者影响生产、预期利润和研发招聘。组间差距缩小也可能伴随两组负担上升。'],
  ['Fit、Gain 和前沿的含义是什么？','Fit 在不低于新版增长率且不超过旧版两组长期负担上限的约束下，最大化新版优先度加权的对数得分。转型过程中，负担仍可能短暂上升。仅当能验证产能约束下的最优解时才可选用，无法验证不代表无解。Gain 用固定的 49%、17%、34% 做对比，名称不保证改善。','在当前技术假设下，程序沿联合研究为零的边界寻找前沿。距离采用增长及两组转型负担的欧氏距离，每一项均除以其可行范围。改变技术参数后需重新计算前沿。'],
  ['如何复现？','读取六项分数 → 合并为三项优先度 → 归一化分配或使用自定义方案 → 用二分法求解研发招聘 → 计算创新与两组转型占比 → 与相同权重下的旧版 AI 对比。动态路径还需在给定期末专利价值的条件下求解专利方程。表中为长期均衡。','这里仅提供三个虚构社区，演示模型机制，不预测各国发展。论文在 64 个社会中比较回答分布。真实数据需要另行授权，请按 GitHub 指南在本地复现。']
 ]);
 return blocks.map(([title,...paras])=>'<h3>'+title+'</h3>'+paras.map(p=>'<p>'+p+'</p>').join('')).join('')
}
function slider(id,x){
 const el=$(id);el.value=(100*x).toFixed(3);el.style.setProperty('--p',100*x+'%');el.setAttribute('aria-valuetext',pct(100*x))
}
function controls(){
 $('site').value=String(site);
 many('[data-plan]').forEach(el=>{el.setAttribute('aria-pressed',el.dataset.plan===choice);el.disabled=el.dataset.plan==='fit'&&!plans.fit});
 if(choice!=='custom'){
  inv=active.shares[0]+active.shares[1];split=active.shares[0]/inv
 }
 slider('innov',inv);slider('split',split);slider('weight',weight);
 $('split').disabled=!inv;
 $('mode').textContent=choice==='custom'?names().custom:'';
 $('inv').textContent=pct(100*inv);$('assist').textContent=pct(100*(1-inv));
 $('hire').textContent=inv?pct(100*split):'—';$('joint').textContent=inv?pct(100*(1-split)):'—';
 $('qpc').textContent=pct(100*weight,0);
 const msg=choice==='fit'?say('Fit keeps updated growth and limits each group’s long-run burden to its earlier level.','Fit 保持新版增长率，两组长期负担分别不超过旧版。'):
 choice==='gain'?say('Gain tests a fixed split of 49% hiring, 17% joint work and 34% assistance.','Gain 固定分配为招聘 49%、联合研究 17%、援助 34%。'):
 !plans.fit?say('Fit is unverified here. Try Harbor at a 50% weight on immigration attitudes.','当前未验证 Fit，请尝试港湾社区和 50% 的移民态度权重。'):
 choice==='custom'?say('Your sliders override the AI allocation. Select an adviser to restore its plan.','已采用手动分配。选择任一顾问可恢复对应方案。'):
 say('Move the sliders to test your plan. Try Fit to protect both groups at the new growth rate.','拖动两个滑块设计方案，或试试 Fit 如何保持增长并保护两组劳动者。');
 $('planNote').textContent=msg;
 active.shares.forEach((v,i)=>$('label'+i).querySelector('b').textContent=pct(v*100));
 City.update(active.shares)
}
function results(){
 let labels=say(['Technology growth','Higher-risk workers','Lower-risk workers'],['技术增长','高风险组劳动者','低风险组劳动者']);
 const dx=active.y.map((x,i)=>x-plans.old.y[i]);
 $('outcomes').innerHTML=labels.map((name,i)=>{
  const delta=dx[i],d=i===0?4:2;
  const dir=(i===0?delta:-delta);
  const style=Math.abs(dir)<.5*10**(-d)?'':dir>0?'better':'worse';
  return '<article class="metric"><div class="name"><span class="'+['mint','gold','blue'][i]+'">'+icon(i?'people':'chart')+'</span>'+name+'</div><strong>'+pct(active.y[i],d)+'</strong><span class="delta '+style+'">'+sign(delta,d)+say(' pp',' 个百分点')+'</span><small>'+(i?say('Equity · share still in transition','公平 · 仍处于转型中的劳动者占比'):say('Efficiency · log growth per model time unit','效率 · 单位模型时间内的对数增长'))+'</small></article>'
 }).join('');
 const earns=active.y[0]>=plans.new.y[0]-1e-10,protect=dx[1]<=1e-9&&dx[2]<=1e-9;
 const story=choice==='old'?say('This is the baseline. Select Updated AI to see what changes when the adviser revises its estimates.','这是对照组。选择新版 AI，观察估计改变后的影响。'):
 earns&&protect?say('The plan matches or exceeds updated growth and keeps both groups at or below their earlier burdens.','这一方案达到或超过新版增长率，两组负担均未高于旧版。'):
 dx[0]>1e-9&&dx[1]>1e-9&&dx[2]>1e-9?say('Innovation accelerates, but a larger share of each group remains in transition.','创新加快，但两组仍在转型的劳动者占比都上升了。'):
 protect?say('Both groups meet the earlier burden limits. Growth falls short of the updated plan.','两组均满足旧版负担上限，增长未达到新版水平。'):
 say('At least one group faces a heavier burden than under earlier advice. Try shifting more of the fund to assistance.','至少有一组的负担高于旧版。试着增加转型援助。');
 $('insight').textContent=story+say(' The gap between groups is ',' 组间差距为 ')+active.gap.toFixed(2)+say(' pp.',' 个百分点。')
}
const head=()=>say(['Plan','Hiring','Joint','Aid','Growth','Higher risk','Lower risk','Gap (pp)','Distance'],['方案','招聘','联合研究','援助','增长','高风险组','低风险组','差距（百分点）','前沿距离']);
function compare(){
 $('tableBox').innerHTML='<table><thead><tr>'+head().map(v=>'<th scope="col">'+v+'</th>').join('')+'</tr></thead><tbody>'+rows().map(k=>{
  const a=plans[k];const nums=[...a.shares.map(x=>pct(x*100,2)),pct(a.y[0],4),pct(a.y[1],3),pct(a.y[2],3),a.gap.toFixed(3),a.dist.toFixed(4)];
  return '<tr data-row="'+k+'" class="'+(choice===k?'active':'')+'"><td><button>'+names()[k]+'</button></td>'+nums.map(n=>'<td>'+n+'</td>').join('')+'</tr>'
 }).join('')+'</tbody></table>'
}
function save(){
 const data=[['synthetic_community','Q121_weight','plan','hiring_pct','joint_pct','aid_pct','growth_pct','higher_risk_pct','lower_risk_pct','gap_pp','normalized_distance','selected']];
 for(const k of rows()){
  const a=plans[k];data.push([Ethos.communities[site].name,weight,k,...[...a.shares.map(x=>100*x),...a.y,a.gap,a.dist].map(x=>x.toFixed(9)),choice===k])
 }
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data.map(row=>row.join(',')).join('\n')+'\n'],{type:'text/csv'}));
 a.download='EthosGPT-synthetic-'+Ethos.communities[site].name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)
}
const legend=(color,name,dashed=false)=>'<span class="leg" style="color:'+color+'"><i class="'+(dashed?'line':'')+'"></i>'+name+'</span>';
const fact=(name,value,detail='')=>'<div class="fact"><div class="horizontal"><span>'+name+'</span><b>'+value+'</b></div>'+(detail?'<small>'+detail+'</small>':'')+'</div>';
function plot(){
 const box=$('plot'),width=Math.max(245,Math.round(box.clientWidth)),compact=width<430,H=tab===0?282:265;
 const L=tab===0?(zh?102:compact?117:158):41,R=width-13,T=19,B=H-36;
 const tx=(x,y,s,a='middle',c='#b8cad8')=>'<text font-size="'+(compact?11:12.5)+'" fill="'+c+'" x="'+x+'" y="'+y+'" text-anchor="'+a+'">'+s+'</text>';
 const line=(x,y,X,Y,c='#284355',w=1)=>'<path d="M'+x+' '+y+'L'+X+' '+Y+'" stroke="'+c+'" stroke-width="'+w+'"/>';
 const dot=(x,y,c,r=4,t='')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="#0b1b2c" stroke-width="1.2"><title>'+t+'</title></circle>';
 let s='',title,note,key,question,explainer,facets;
 const a=plans;
 $('weightBox').hidden=tab!==0;
 if(tab===0){
  title=say('How closely does each adviser match the survey?','两版 AI 与调查有多接近？');
  note=say('Six fictional scores from 0 to 1. A higher score means stronger support for the named view.','六个虚构分数介于 0 和 1 之间。分数越高，越认同对应观点。');
  const axis=say(['Personal control','Science opportunity','Trust','Immigration','Income equality','Self-reliance'],['个人掌控感','科学机会','信任','移民态度','收入平等','个人责任']);
  const x=v=>L+(R-L)*v;
  key=['survey','old','new'].map((k,i)=>legend([C[4],C[1],C[0]][i],names()[k])).join('');
  for(let j=0;j<=4;j++)s+=line(x(j/4),T-4,x(j/4),B+9)+tx(x(j/4),B+28,j/4);
  axis.forEach((name,i)=>{
   const y=T+13+i*41;
   s+=tx(1,y-1,name,'start','#e0ecf4')+tx(1,y+14,Ethos.items[i],'start','#8caabe')+line(L,y,R,y);
   const labels=['survey','old','new'];
   s+='<polyline fill="none" stroke="#71879a" stroke-width="1.5" points="'+labels.map((k,j)=>x(a[k].scores[i])+','+(y+(j-1)*8)).join(' ')+'"/>';
   labels.forEach((k,j)=>s+=dot(x(a[k].scores[i]),y+(j-1)*8,[C[4],C[1],C[0]][j],4.4,names()[k]+' · '+a[k].scores[i].toFixed(2)))
  });
  question=say('What counts as cooperation?','怎样衡量协作意愿？');
  explainer=say('Mean absolute score error changes from ','平均绝对分数误差从 ')+a.old.error.toFixed(3)+say(' to ',' 变为 ')+a.new.error.toFixed(3)+say('. Adjust how the fund interprets immigration attitudes. The six scores stay fixed.','。改变分配规则中移民态度的权重，六个原始分数保持不变。');
  const keys=say(['Opportunity → hiring','Cooperation → joint research','Support → assistance'],['机会 → 研发招聘','协作 → 联合研究','支持 → 转型援助']);
  const ref=choice==='survey'||choice==='old'?choice:'new';
  facets='<small>'+names()[ref]+say(' · priority scores before normalization',' · 归一化前的优先度')+'</small>'+keys.map((k,i)=>fact(k,a[ref].priorities[i].toFixed(3),[say('Control and science','掌控感与科学机会'),say('Trust and immigration, weighted','信任与移民态度的加权平均'),say('Equality and reversed self-reliance','收入平等与反向个人责任')][i])).join('');
 }else{
  const dyn=tab===1,paths=dyn?[Ethos.path(a.old),Ethos.path(active)]:null;
  const xmax=dyn?100:Math.ceil(Ethos.frontier.at(-1).y[0]*10)/10;
  const ymax=dyn?Math.max(10,Math.ceil(Math.max(...paths.flatMap(p=>p.map(d=>Math.max(d.hi,d.lo))))/4)*4):Math.ceil(Ethos.frontier.at(-1).y[1]/4)*4;
  const x=v=>L+v/xmax*(R-L), y=v=>B-v/ymax*(B-T);
  const curve=(data,vx,vy,c,dash='')=>'<polyline fill="none" stroke="'+c+'" stroke-width="2.4" stroke-dasharray="'+dash+'" points="'+data.map(d=>x(vx(d))+','+y(vy(d))).join(' ')+'"/>';
  for(let i=0;i<=4;i++){
   const py=y(ymax*i/4),px=x(xmax*i/4);
   s+=line(L,py,R,py)+tx(L-7,py+4,Number((ymax*i/4).toFixed(1))+'%','end')+tx(px,B+18,dyn?i*25:pct(xmax*i/4,2));
  }
  s+=tx((L+R)/2,H-1,dyn?say('Model time','模型时间'):say('Technology growth','技术增长'));
  if(dyn){
   title=say('Who remains in transition?','谁仍处于转型中？');
   note=say('Share of each worker group in transition. Both groups start at 8%. Model time is illustrative.','纵轴为各组转型中的劳动者占比，初始均为 8%。模型时间不对应实际年份。');
   key=legend(C[2],say('Higher risk','高风险组'))+legend(C[1],say('Lower risk','低风险组'))+legend(C[4],say('Earlier AI','旧版 AI'),true);
   for(const [k,c] of [['hi',C[2]],['lo',C[1]]]){
    s+=curve(paths[1],p=>p.t,p=>p[k],c)+curve(paths[0],p=>p.t,p=>p[k],'#d2e1ee96','4 6')+dot(R,y(paths[1].at(-1)[k]),c)
   }
   if(chapter>=2)s+='<g id="cursor" data-range="'+(R-L)+'">'+line(L,T,L,B,C[0],1.5)+'</g>';
   question=names()[choice]+say(' over time','的动态变化');
   explainer=say('Solid lines follow the selected plan. Dashed lines follow earlier advice. Assistance lowers entry into transition and speeds recovery. Inventions increase exposure.','实线表示所选方案，虚线表示旧版 AI。援助降低进入转型的风险并加快恢复，创新增加岗位被替代的风险。');
   facets=[5,20,100].map(t=>fact(say('Model time ','模型时间 ')+t,pct(paths[1][t].hi,2)+' / '+pct(paths[1][t].lo,2),say('Higher risk / lower risk','高风险组 / 低风险组'))).join('')
  }else{
   title=say('Can both groups do better at the same pace?','能否保持创新速度，同时减轻两组负担？');
   note=say('Vertical axis · higher-risk group still in transition. Distance also includes the lower-risk group.','纵轴为高风险组仍在转型中的占比。计算前沿距离时也计入低风险组。');
   key=legend(C[0],say('Selected','所选方案'))+legend(C[1],say('Earlier AI','旧版 AI'))+legend(C[2],say('Frontier','前沿'),true);
   s+=curve(Ethos.frontier,d=>d.y[0],d=>d.y[1],C[2],'5 5');
   s+=line(x(active.y[0]),y(active.y[1]),x(active.nearest[0]),y(active.nearest[1]),'#91aab9',1.7);
   s+=dot(x(a.old.y[0]),y(a.old.y[1]),C[1],7,names().old)+dot(x(active.y[0]),y(active.y[1]),C[0],5,names()[choice]);
   question=say('Distance to the frontier','与前沿的距离');
   explainer=say('Smaller values indicate a closer three-outcome match. The line from your point leads to the nearest frontier allocation. Proximity alone does not protect either group.','数值越小表示三项结果整体越接近前沿。连线指向距离最近的前沿方案。接近前沿并不能保证每组都受益。');
   facets=fact(names()[choice],active.dist.toFixed(5))+fact(say('Change vs. earlier AI','相对旧版 AI 的变化'),sign(active.dist-a.old.dist,5))+fact(say('Nearest frontier plan','最近的前沿方案'),active.nearestShares.map(x=>pct(x*100,1)).join(' / '),say('Hiring / joint projects / assistance','招聘 / 联合研究 / 援助'));
  }
 }
 $('vizTitle').textContent=title;$('vizNote').textContent=note;$('explainTitle').textContent=question;$('explain').textContent=explainer;
 $('legend').innerHTML=key;$('facets').innerHTML=facets;
 box.innerHTML='<svg role="img" aria-label="'+title+'" viewBox="0 0 '+width+' '+H+'">'+s+'</svg>'
}
// Each chapter replays a complete plan. No interpolation between economic equilibria.
// The worker chart and the playback bar use the same 101 model-time observations.
let chapter=-1,running=false,clock=0,stamp=0,request=0,pace=1;
const duration=11000;
function tellStory(){
 if(chapter<0)return;
 const {old,new:updated,fit,gain}=plans;
 const delta=100*(old.shares[2]-updated.shares[2]);
 const deltaGrowth=updated.y[0]-old.y[0];
 const plan=fit||gain;
 const floor=plan.y[0]>=updated.y[0]-1e-10, ceilings=plan.y[1]<=old.y[1]+1e-9&&plan.y[2]<=old.y[2]+1e-9;
 const newerAid=pct(100*updated.shares[2],1), oldAid=pct(100*old.shares[2],1);
 const fromTo=old.error.toFixed(3)+' → '+updated.error.toFixed(3);
 const bdir=updated.y.slice(1).map((x,i)=>sign(x-old.y[i+1],2)).join(' / ');
 const narrative=say([
  ['What do residents want?', 'You have one fund. An AI adviser estimates six local views on opportunity, cooperation and support. The fund uses the estimates to set aside '+oldAid+' for workers. The rest goes to innovation.'],
  ['Same residents, new advice', 'The average error on the six scores changes ('+fromTo+'). Worker support shifts to '+newerAid+'. Innovation funding changes by '+sign(delta,2)+' percentage points. Compare the three amounts above.'],
  ['What happens when a new technology replaces an old one?', 'Hiring and joint research shape the pace of invention. Growth changes by '+sign(deltaGrowth,4)+' percentage points. The shares still in transition change by '+bdir+' points in the higher- and lower-risk groups.'],
  [fit?'Can you keep the gains and protect both groups?':'How does another plan compare?',(fit?'Fit redistributes the same fund. ':'Gain splits the fund 49%, 17% and 34%. ')+(floor?'It meets the new growth target. ':'It misses the growth target. ')+(ceilings?'Neither group exceeds its earlier long-run burden.':'At least one group exceeds its earlier long-run burden.')+' Now adjust the two sliders and test your own plan.']
 ],[
  ['居民最在意什么？','你要分配一笔资金。AI 估计居民对机会、协作和分配的六项看法。资金管理者依据这些估计，把 '+oldAid+' 留给劳动者，余下的投向创新。'],
  ['居民的看法不变，AI 的估计变了','六项分数的平均绝对误差变化为 '+fromTo+'。援助占比变为 '+newerAid+'，创新投资占比变化 '+sign(delta,2)+' 个百分点。看看上方三笔支出如何变化。'],
  ['新技术取代旧技术，谁还在转型？','研发招聘和联合研究影响创新速度。技术增长率变化 '+sign(deltaGrowth,4)+' 个百分点。长期看，高风险组和低风险组仍在转型的劳动者占比分别变化 '+bdir+' 个百分点。'],
  [fit?'能保持创新速度，同时保护两组劳动者吗？':'换一种分配方案，结果会怎样？',(fit?'Fit 重新分配同一笔资金。':'Gain 将资金按 49%、17%、34% 分配。')+(floor?'达到新版增长目标。':'未达到新版增长目标。')+(ceilings?'两组长期负担均不超过旧版。':'至少一组的长期负担超过旧版。')+'现在拖动两个滑块，检验自己的分配方案。']
 ])[chapter];
 $('sceneTitle').textContent=(chapter+1)+' / 4  ·  '+narrative[0];
 $('sceneText').textContent=narrative[1];
 $('previous').disabled=chapter===0;
 $('next').textContent=chapter===3?say('Try it','我来试试'):say('Next','下一步');
 $('pace').value=String(pace);
 $('follow').textContent=running?say('Pause','暂停'):clock>=duration&&chapter===3?say('Replay','重播'):say('Play','播放');
 $('playStory').setAttribute('aria-expanded','true');
 $('playStory').querySelector('span').textContent=say('End story','退出演示');
 label('scrub',say('Replay chapter','回放当前步骤'));
 label('pace',say('Playback speed','播放速度'));
 label('dismiss',say('End story','退出演示'));
 $('budget').dataset.plan='';$('replayLabel').hidden=chapter<2;prepareReplay();
 position()
}
// Use the same simulated points for the moving markers and the full chart.
// Opposite sides of the dotted guide mean above and below the initial 8%.
function prepareReplay(){
 const el=$('replay');
 el.hidden=chapter<2;
 if(el.hidden)return;
 const path=Ethos.path(active),height=Math.ceil(Math.max(8,...path.map(r=>Math.max(r.hi,r.lo))))+1;
 const mapY=v=>52-49*v/height;
 const coords=[['hi',C[2]],['lo',C[1]]].map(([k,col])=>{
  const pts=path.map((r,i)=>(4+3.92*i)+','+mapY(r[k])).join(' ');
  return '<polyline points="'+pts+'" stroke="'+col+'" stroke-width="2.2" fill="none"/><circle id="mark-'+k+'" r="3.4" fill="'+col+'"/>'
 });
 el.dataset.height=height;
 el.innerHTML='<svg viewBox="0 0 400 55" preserveAspectRatio="none" aria-hidden="true"><path d="M4 '+mapY(8)+'h392" stroke="#819bad" stroke-dasharray="3 5"/><path id="timeCursor" d="M0 0V55" stroke="#c8f0ef"/>'+coords.join('')+'</svg>';
 el.previousElementSibling.textContent=say('Workers in transition · dotted line marks the initial 8%','转型中的劳动者占比 · 虚线表示初始值 8%')
}
function position(){
 if(chapter<0)return;
 const f=Math.min(clock/duration,1);
 $('scrub').value=Math.round(f*1000);$('scrub').style.setProperty('--p',f*100+'%');
 const dynamic=chapter>=2;
 $('workers').hidden=!dynamic;$('budget').hidden=dynamic;
 if(dynamic){
  const t=Math.round(f*100),row=Ethos.path(active)[t];
  const cx=4+3.92*t;
  for(const k of ['hi','lo']){
   $('mark-'+k).setAttribute('cx',cx);
   $('mark-'+k).setAttribute('cy',52-49*row[k]/Number($('replay').dataset.height))
  }
  $('timeCursor').setAttribute('transform','translate('+cx+' 0)');
  $('when').textContent=say('Model time ','模型时间 ')+t;
  $('highAt').textContent=say('Higher risk ','高风险组 ')+pct(row.hi,2);
  $('lowAt').textContent=say('Lower risk ','低风险组 ')+pct(row.lo,2);
  if($('cursor')){
   const range=+$('cursor').dataset.range;
   $('cursor').setAttribute('transform','translate('+(t*range/100)+' 0)')
  }
 }else{
  if($('budget').dataset.plan===choice)return;
  $('budget').dataset.plan=choice;
  $('budget').innerHTML=active.shares.map((x,i)=>'<span style="width:'+x*100+'%;background:'+C[i]+'"></span>').join('')
 }
}
function stop(){
 running=false;cancelAnimationFrame(request);request=0;
 if(chapter>=0)tellStory()
}
function closeStory(){
 chapter=-1;stop();$('story').hidden=true;$('playStory').setAttribute('aria-expanded','false');
 $('playStory').querySelector('span').textContent=say('Play story','播放演示');
 if($('cursor'))$('cursor').remove()
}
function tick(now){
 if(!running||chapter<0)return;
 clock=Math.min(duration,clock+Math.min(120,now-stamp)*pace);stamp=now;position();
 if(clock>=duration){
  if(chapter===3)stop();else openChapter(chapter+1,true)
 }else request=requestAnimationFrame(tick)
}
function openChapter(k,play){
 cancelAnimationFrame(request);clock=0;chapter=k;
 choice=['old','new','new',plans.fit?'fit':'gain'][chapter];tab=k<2?0:1;
 $('story').hidden=false;running=play;
 draw();tellStory();if(play){stamp=performance.now();request=requestAnimationFrame(tick)}
}
$('playStory').onclick=()=>{
 if(chapter>=0){closeStory();return}
 startSelected()
};
$('previous').onclick=()=>openChapter(Math.max(0,chapter-1),running);
$('next').onclick=()=>chapter===3?$('freeMode').click():openChapter(chapter+1,running);
$('dismiss').onclick=closeStory;
$('follow').onclick=()=>{
 if(running)stop();
 else if(chapter===3&&clock>=duration)openChapter(0,true);
 else{running=true;stamp=performance.now();tellStory();request=requestAnimationFrame(tick)}
};
$('pace').onchange=()=>{pace=Number($('pace').value)};
$('scrub').oninput=()=>{clock=Number($('scrub').value)*duration/1000;stop();position()};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});

// These are deliberately contrasting teaching cases, not country clusters.
function communityName(i){const c=Ethos.communities[i];return zh?c.zh:c.name}
function caseTable(){
 const fields=say(['Score error','Aid','Growth','Higher-risk burden','Lower-risk burden'],['分数误差','援助','技术增长','高风险组负担','低风险组负担']);
 const values=p=>[p.error.toFixed(3),pct(100*p.shares[2],2),pct(p.y[0],4),pct(p.y[1],2),pct(p.y[2],2)];
 $('caseNumbers').innerHTML=Ethos.communities.map((c,i)=>{
  const a=Ethos.analyze(i,.5),before=values(a.old),after=values(a.new);
  return '<div><b>'+communityName(i)+'</b>'+fields.map((k,h)=>'<div><span>'+k+'</span><strong>'+before[h]+' → '+after[h]+'</strong></div>').join('')+'</div>'
 }).join('');
 label('exitCases',say('Close comparison','关闭社区对比'))
}
function showCases(){
 stop();caseTable();$('cases').showModal();$('cases').scrollTop=0
}
function communityPanel(){
 const title=communityName(site);
 many('[data-community]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.community===site));
 $('startTour').querySelector('span').textContent=say('Start with '+title,'从'+title+'开始');
 $('caseBrief').textContent=say('Follow the money for 44 seconds. Then try to match the newer growth rate without leaving more workers in either group in transition.','先看 44 秒演示，再试着保持新版的增长率，同时让两组劳动者的长期转型负担都不超过旧版。');
 const before=plans.old,after=plans.new,delta=100*(after.shares[2]-before.shares[2]);
 const context=weight===.5?say('Default weight','默认权重'):say('Adjusted weight','自定权重');
 $('caseLive').innerHTML='<b>'+title+' · '+context+'</b> '+say('Immigration weight ','移民态度权重 ')+pct(100*weight,0)+
 '<br>'+say('Earlier → updated AI','旧版 → 新版 AI')+' &nbsp; '+say('Error ','误差 ')+before.error.toFixed(3)+' → '+after.error.toFixed(3)+' &nbsp; · &nbsp; '+say('Aid ','援助 ')+sign(delta,2)+say(' pp',' 个百分点');
 const labels=say(['R&D hiring subsidy','Joint research','Worker assistance'],['研发招聘补贴','联合研究投资','劳动者转型援助']);
 const math=['I × p','I × (1 − p)','1 − I'];
 many('.flag').forEach((el,i)=>el.setAttribute('aria-pressed',String(picked===i)));
 if(picked>=0){
  const v=active, channel=say([
   'The hiring subsidy covers '+pct(100*v.sigma,2)+' of wages. Research uses '+pct(100*v.n,2)+' of labor.',
   'Shared labs affect research productivity. At '+v.chi.toFixed(4)+', innovations arrive at a rate of '+v.lam.toFixed(4)+' per model time unit.',
   'Retraining helps workers return to work. In the long run, '+pct(v.y[1],2)+' of the higher-risk group and '+pct(v.y[2],2)+' of the lower-risk group remain in transition.'
  ],[
   '招聘补贴覆盖工资的 '+pct(100*v.sigma,2)+'，研发人员占劳动力的 '+pct(100*v.n,2)+'。',
   '共享实验设施有助于提高研发生产率。当前生产率为 '+v.chi.toFixed(4)+'，每单位模型时间的创新到达强度为 '+v.lam.toFixed(4)+'。',
   '再培训帮助劳动者重新就业。长期来看，高风险组中有 '+pct(v.y[1],2)+'、低风险组中有 '+pct(v.y[2],2)+' 的劳动者仍在转型。'
  ]);
  $('caseLive').innerHTML='<b style="color:'+C[picked]+'">'+labels[picked]+' · '+math[picked]+' = '+pct(100*v.shares[picked],2)+'</b> '+say('of the fund','占总资金')+'<br>'+channel[picked]
 }
 $('shareRows').innerHTML=active.shares.map((x,i)=>'<div><span><i style="background:'+C[i]+'"></i>'+labels[i]+'</span><small>'+math[i]+'</small><strong style="color:'+C[i]+'">'+pct(x*100,2)+'</strong></div>').join('');
 $('shareBand').innerHTML=active.shares.map((x,i)=>'<span style="width:'+x*100+'%;background:'+C[i]+'"></span>').join('')
}
$('city').addEventListener('district',e=>{
 picked=e.detail;
 $('caseLive').setAttribute('aria-live','polite');
 if(active)communityPanel()
});
function startSelected(){
 closeStory();City.home();openChapter(0,!matchMedia('(prefers-reduced-motion: reduce)').matches);
 $('story').focus({preventScroll:true});
 $('story').scrollIntoView({block:'end'})
}
$('compareCases').onclick=showCases;$('caseInfo').onclick=showCases;
$('exitCases').onclick=$('backToFund').onclick=()=>$('cases').close();
many('[data-community]').forEach(el=>el.onclick=()=>chooseCommunity(+el.dataset.community));
$('startTour').onclick=startSelected;
$('freeMode').onclick=()=>{
 closeStory();$('innov').focus({preventScroll:true});document.querySelector('.control').scrollIntoView({block:'start'})
};

function draw(){
 plans=Ethos.analyze(site,weight,manual||undefined);
 if(choice==='fit'&&!plans.fit)choice='new';
 active=plans[choice];
 controls();communityPanel();results();renderModelMap();compare();
 many('[data-tab]').forEach(el=>el.setAttribute('aria-pressed',+el.dataset.tab===tab));
 plot()
}
function chooseCommunity(i){
 closeStory();site=i;manual=null;choice='new';weight=.5;tab=0;City.home();draw()
}
$('site').onchange=e=>chooseCommunity(+e.target.value);
$('reset').onclick=()=>chooseCommunity(site);
$('home').onclick=()=>City.home();
$('motion').onclick=()=>{City.toggle();motion()};
$('lang').onclick=()=>{zh=!zh;language();draw();tellStory()};
$('export').onclick=save;
$('guide').onclick=()=>{stop();$('help').showModal()};$('close').onclick=()=>$('help').close();
$('begin').onclick=()=>{$('help').close();chooseCommunity(0);$('reset').focus()};
many('[data-plan]').forEach(el=>el.onclick=()=>{closeStory();choice=el.dataset.plan;draw()});
many('[data-tab]').forEach(el=>el.onclick=()=>{closeStory();tab=+el.dataset.tab;draw()});
$('tableBox').onclick=e=>{
 const el=e.target.closest('[data-row]');if(!el)return;
 closeStory();const focus=e.target.matches('button');choice=el.dataset.row;
 if(choice==='custom'&&manual){inv=manual[0]+manual[1];if(inv)split=manual[0]/inv}
 draw();
 if(focus)document.querySelector('[data-row="'+choice+'"] button').focus({preventScroll:true})
};
for(const id of ['innov','split'])$(id).oninput=()=>{
 closeStory();if(id==='innov')inv=Number($(id).value)/100;else split=Number($(id).value)/100;
 manual=[inv*split,inv*(1-split),1-inv];choice='custom';draw()
};
$('weight').oninput=()=>{closeStory();weight=Number($('weight').value)/100;draw()};
let lastWidth=0;
new ResizeObserver(()=>{if($('plot').clientWidth!==lastWidth){lastWidth=$('plot').clientWidth;plot();if(chapter>=2)position()}}).observe($('plot'));
// The six panels follow Figure 1. Values come from the selected equilibrium.
// The demonstration compares six scores, not the study's full distributions.
function renderModelMap(){
 const root=$('modelMap'), expanded=Boolean(root.querySelector('details[open]'));
 const tr=say, v=active, [r,j,z]=v.shares, innovation=r+j;
 const share=x=>pct(100*x,2), num=x=>x.toFixed(4);
 const source=['survey','old','new'].includes(choice)?choice:'new';
 const base=plans[source], q=base.scores, P=base.priorities;
 const info=names(), origin=Ethos.communities[plans.index];
 const rule={
  fit:tr('Fit uses updated priorities subject to a growth floor and two long-run burden limits.','Fit 在新版优先度下，加入增长下限与两组长期负担上限。'),
  gain:tr('Gain uses a fixed split. The updated estimates above are for comparison only.','Gain 使用固定比例，上方新版估计仅供对照。'),
  custom:tr('Your sliders set the shares. The updated estimates above are for comparison only.','下方比例由你设定，上方新版估计仅供对照。')
 }[choice]||tr('Opportunity guides hiring, coordination guides joint research and distribution guides aid. Divide each priority by the sum to get its share.','机会对应研发补贴，协作对应联合研究，分配对应转型援助。各项优先度除以三项之和，得到支出占比。');
 const art={
  people:'M2 20v-2a4 4 0 014-4h4a4 4 0 014 4v2ZM5 7a3 3 0 106 0 3 3 0 10-6 0M16 4a3 3 0 010 6m1 4a5 5 0 015 5',
  fund:'M2 8l10-5 10 5H2ZM4 21h16M6 11v7m6-7v7m6-7v7',
  bulb:'M9 18c0-4-4-4-4-9a7 7 0 1114 0c0 5-4 5-4 9H9Zm1 3h4M12 17v-6m-3-2 3 3 3-3',
  aid:'M3 8l9-5 9 5-9 5L3 8Zm4 3v5q5 5 10 0v-5m4-3v8',
  growth:'M3 3v18h18M6 16l5-6 3 3 7-8m-6 0h6v6',
  scale:'M12 3v17m-5 1h10M3 6h18M5 6l-4 9q4 4 8 0L5 6Zm14 0-4 9q4 4 8 0l-4-9Z',
  loop:'M20 9a8 8 0 00-15-1l-2 4m0-6v6h6M4 15a8 8 0 0015 1l2-4m0 6v-6h-6'
 };
 const svg=k=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+art[k]+'"/></svg>';
 const title=(l,key,text)=>'<h3><small>'+l+'</small>'+svg(key)+text+'</h3>';
 const pct2=([h,l])=>pct(h,2)+' / '+pct(l,2);
 const measure=[tr('Opportunity','机会'),tr('Coordination','协作'),tr('Distribution','分配')];
 const terms=tr(['Control','Science','Trust','Immigration attitudes','Income equality','Self-reliance'],['掌控感','科学机会','信任','移民态度','收入平等','个人责任']);
 const symbols=['O','J','T'];
 const spending=tr(['R&D hiring subsidies','Joint research','Transition aid'],['研发招聘补贴','联合研究','转型援助']);
 const treatment=tr(['Lower hiring costs for firms','Shared labs improve research productivity','Retraining helps displaced workers recover'],['降低企业招聘成本','共享实验设施，提高研发生产率','再培训帮助失去岗位的劳动者重新就业']);
 const question=k=>'<span>'+Ethos.items[k]+' '+terms[k]+' <b>'+q[k].toFixed(2)+'</b></span>';
 const priority=i=>'<div class="mm-node"><div class="mm-number"><strong>'+measure[i]+'</strong><b>'+symbols[i]+' = '+P[i].toFixed(3)+'</b></div><div class="mm-sub">'+question(i*2)+question(i*2+1)+'</div></div>';
 const channels=[tr('Hiring subsidy rate','研发招聘补贴率')+' σ = '+share(v.sigma),tr('Joint research labor','联合研究劳动投入')+' c = '+num(.03*j),tr('Aid intensity','转型援助强度')+' a = '+num(v.a)];
 const decision=i=>'<div class="mm-node"><div class="mm-number"><strong>'+spending[i]+'</strong><b>s<sub>'+['R','J','A'][i]+'</sub> = '+share(v.shares[i])+'</b></div><p>'+treatment[i]+'</p><p><b>'+channels[i]+'</b></p></div>';
 const budget=innovation>1e-12?share(r/innovation):tr('No innovation funds','无创新资金');
 const leftShare=tr('Share for innovation','创新投资占总资金'), subShare=tr('Hiring share of innovation','招聘补贴占创新资金');
 const line=(k,t)=>'<div class="mm-number"><span>'+k+'</span><b>'+t+'</b></div>';
 const entry=[.75,.38].map(d=>d*v.lam*(1-v.a));
 const recovery=[.12+1.2*v.a,.32+v.a];
 const desc=(t,s)=>'<div><strong>'+t+'</strong><p>'+s+'</p></div>';
 const calc=tr('Show the equations and units','展开公式和单位');
 root.innerHTML=`
  <div class="mm-head"><div>
   <h2>${tr('From local values to technological change','从社区价值观到技术变革')}</h2>
   <p>${tr('Figure 1 in action. Compare advisers while the residents’ views stay fixed.','论文图 1 的动态演示。保持居民看法不变，比较两版 AI 的建议。')}</p>
  </div><div class="mm-tools" role="group" aria-label="${tr('Compare plans in the diagram','在框架图中切换方案')}">
  ${['survey','old','new'].map(k=>'<button data-mm="'+k+'" aria-pressed="'+(choice===k)+'">'+info[k]+'</button>').join('')}
  </div></div>
  <div class="mm-meta"><b>${zh?origin.zh:origin.name} · ${info[choice]}</b>
   <span class="mm-teal">${tr('Cultural measurement','文化测量')}</span>
   <span class="mm-blue">${tr('Aghion & Howitt (1992)','阿吉翁与豪伊特（1992）')}</span>
   <span class="mm-gold">${tr('EthosGPT extensions','EthosGPT 新增机制')}</span>
  </div>
  <div class="mm-block mm-teal">
   ${title('A','people',tr('Whose views enter the decision?','决策依据谁的看法？'))}
   <p>${info[source]} · ${tr('Six fictional scores from 0 to 1. Mean absolute error relative to residents’ survey scores.','六项虚构分数均介于 0 和 1 之间。以模拟调查为参照，比较两版 AI 的平均绝对误差。')}
   <b>${info.old} ${plans.old.error.toFixed(3)} → ${info.new} ${plans.new.error.toFixed(3)}</b></p>
   <div class="mm-three">${[0,1,2].map(priority).join('')}</div>
  </div>
  <div class="mm-block mm-gold mm-in">
   ${title('B','fund',tr('Two decisions divide one fund','两次选择分配同一笔资金'))}
   <div class="mm-choices">${line('1 · '+leftShare,'I = '+share(innovation))}${line('2 · '+subShare,innovation?'p = '+budget:budget)}</div>
   <p>${rule}</p>
   <div class="mm-three">${[0,1,2].map(decision).join('')}</div>
  </div>
  <div class="mm-two">
   <div class="mm-block mm-blue mm-in">
    ${title('C','bulb',tr('Creative destruction','创造性毁灭'))}
    ${line(tr('Research labor','研发劳动占比'),'n = '+share(v.n))}
    ${line(tr('Research productivity','研发生产率'),'χ(c) = '+num(v.chi))}
    ${line(tr('Innovation arrival rate','创新到达强度'),'λ = χ(c)n = '+num(v.lam))}
    <p class="mm-feedback">${svg('loop')}${tr('Each invention raises quality by 8% and ends the old patent’s profits. Expected patent earnings feed back into research hiring.','每次创新使质量提高 8%，并终止原专利的利润。预期专利收益又影响企业的研发招聘。')}</p>
   </div>
   <div class="mm-block mm-gold mm-in">
    ${title('D','aid',tr('Worker transitions','劳动者转型'))}
    <p>${tr('New inventions displace workers. Aid reduces exposure and speeds recovery.','新技术替代旧岗位。援助降低劳动者受冲击的风险，并帮助他们更快重新就业。')}</p>
    <div class="mm-rates">${line(tr('Rates per model time unit','每单位模型时间的速率'),tr('Higher / lower risk','高风险组 / 低风险组'))}
     ${line(tr('Enter transition','进入转型'),entry.map(num).join(' / '))}
     ${line(tr('Return to work','重新就业'),recovery.map(num).join(' / '))}
    </div>
    <p>${tr('Time out of work reduces labor in production and affects patent profits.','离岗期间可用于生产的劳动减少，专利利润随之改变。')}</p>
   </div>
   <div class="mm-block mm-blue mm-in">
    ${title('E','growth',tr('Efficiency','效率'))}
    ${line(tr('Log quality growth per model time unit','每单位模型时间的质量对数增长率'),'g = '+pct(v.y[0],4))}
   </div>
   <div class="mm-block mm-gold mm-in">
    ${title('F','scale',tr('Equity','公平'))}
    ${line(tr('Still in transition · higher / lower risk','长期转型占比 · 高风险组 / 低风险组'),pct2(v.y.slice(1)))}
    ${line(tr('Long-run gap','长期负担差距'),v.gap.toFixed(3)+tr(' pp',' 个百分点'))}
   </div>
  </div>
  <details class="mm-details" ${expanded?'open':''}><summary>${calc}</summary>
   <div class="mm-math">
   ${desc(tr('How priorities enter the rule','文化分数如何成为优先度'),tr('The three pairings are modeling assumptions. The paper compares response distributions. This demo compares six synthetic scores.','三组配对均为建模假设。论文比较回答分布，演示比较六项虚构分数。')+
    '<br>O = (Q48 + Q159) / 2<br>J = (1 − w) Q57 + w Q121<br>T = (Q106 + 1 − Q108) / 2<br>w = '+share(weight)+' · '+tr('immigration weight','移民态度权重'))}
   ${desc(tr('What the fund chooses','资金分配决策'),tr('Under the baseline rule, divide O, J and T by S = O + J + T. Each plan satisfies the same budget identity.','基准规则将 O、J、T 分别除以 S = O + J + T。各方案均满足相同的资金约束。')+
    '<br>s<sub>R</sub> = I p &nbsp; · &nbsp; s<sub>J</sub> = I (1 − p) &nbsp; · &nbsp; s<sub>A</sub> = 1 − I<br>s<sub>R</sub> + s<sub>J</sub> + s<sub>A</sub> = 1<br>'+tr('The fund uses b = 0.03 of total labor normalized to one.','总劳动归一化为 1，资金规模 b = 0.03。'))}
   ${desc(tr('How spending reaches firms and workers','支出如何到达企业和劳动者'),tr('Subsidy rate','补贴率')+' σ = b s<sub>R</sub> / n = '+share(v.sigma)+'<br>'+tr('Joint labor','联合研究劳动投入')+' c = b s<sub>J</sub> = '+num(.03*j)+'<br>'+tr('Aid intensity','援助强度')+' a = b s<sub>A</sub> / 0.04 = '+num(v.a)+'<br>'+tr('Production labor','生产劳动投入')+' m = '+num(v.m)+'<br>'+tr('Normalized patent value','归一化专利价值')+' V = '+num(v.V))}
   ${desc(tr('Why research responds to replacement','专利替代如何影响研发'),tr('In the long run, a higher replacement rate shortens the expected lifetime of a patent. Patent value affects how much firms will invest in the next invention.','在长期均衡中，更高的替代速率会缩短专利的预期获利期。专利价值又影响企业对下一次创新的投入。')+'<br>'+tr('Profit flow','利润流')+' π = θ(1 − θ)m<sup>θ</sup> = '+num(.95*.05*v.m**.95)+'<br>V = π / (ρ + λ) = '+num(v.V)+'<br>'+tr('Production elasticity θ = 0.95 · discount rate ρ = 0.10','生产弹性 θ = 0.95 · 贴现率 ρ = 0.10'))}
   ${desc(tr('Why the groups differ','为什么两组受到的影响不同'),tr('The higher-risk group faces more displacement and slower recovery without support. The model assigns equal population shares to the two groups.','高风险组在缺乏援助时更容易失去岗位，恢复也较慢。模型设两组人数相同。')+'<br>'+tr('Entry rates','进入转型的速率')+' = (0.75, 0.38) × λ (1 − a)<br>'+tr('Recovery rates','恢复速率')+' = (0.12 + 1.2a, 0.32 + a)')}
   ${desc(tr('How to read the outcomes','如何解读模型结果'),'g = λ ln γ &nbsp; · &nbsp; γ = 1.08<br>'+tr('Growth is displayed as a percentage. Innovation arrivals are rates, not probabilities. Each long-run transition share equals its entry rate divided by the sum of entry and recovery rates. Subtract the lower-risk share from the higher-risk share to get the gap in percentage points (pp).','增长率以百分比显示。创新到达强度为速率，并非概率。各组长期转型占比等于进入率除以进入率与恢复率之和。高风险组占比减去低风险组占比得到差距，单位为百分点。'))}
   </div>
  </details>`;
 root.querySelectorAll('[data-mm]').forEach(button=>button.onclick=()=>{
  closeStory();choice=button.dataset.mm;draw();root.querySelector('[data-mm="'+choice+'"]').focus({preventScroll:true})
 });
}

language();draw()
})();
