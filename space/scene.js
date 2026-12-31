/* EthosGPT · an orthographic 3D diorama. World coordinates are [east, south, height].
   The moving lights are schematic. District beacons encode shares of one fund. */
(function () {
'use strict';
const PI=Math.PI, tau=2*PI, cos=Math.cos, sin=Math.sin, limit=(x,a,b)=>Math.max(a,Math.min(x,b));
const colors=['#62f6d1','#83baff','#ffca76'];
const centers=[[-207,68],[6,-132],[207,76]];
const canvas=document.getElementById('city'), view=canvas.parentNode;
const back=document.createElement('canvas');
let g,unit,scale,origin,yaw=0,pitch=.517,shares=[.47,.24,.29];
let districtId=-1,flight;
let busy=false,lights=[],routes=[],progress=[...shares],t=0,last=0,shown=true;
let pause=matchMedia('(prefers-reduced-motion: reduce)').matches;
const mix=(h,k)=>'#'+h.slice(1).match(/../g).map(x=>limit(Math.round(parseInt(x,16)*k),0,255).toString(16).padStart(2,'0')).join('');
let u=1,v=0,q=.5,r=.86;
const pt=([x,z,h=0])=>[410+x*u-z*v,origin+(x*v+z*u)*q-h*r];
function poly(points,fill,edge,lw=.8,closed=true) {
 g.beginPath();
 points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
 if(closed)g.closePath();
 if(fill){g.fillStyle=fill;g.fill()}
 if(edge){g.strokeStyle=edge;g.lineWidth=lw;g.stroke()}
}
function plane(p,c,e,w){poly(p.map(pt),c,e,w)}
function line(p,c,w){poly(p.map(pt),null,c,w,false)}
function glow([x,y],rad,c,strength=1){
 const a=g.createRadialGradient(x,y,0,x,y,rad);a.addColorStop(0,c);a.addColorStop(1,c+'00');
 g.save();g.globalAlpha=strength;g.fillStyle=a;g.fillRect(x-rad,y-rad,rad*2,rad*2);g.restore();
}
function disk([x,y],radius,c,h=1) {
 g.beginPath();g.ellipse(x,y,radius,h*radius,0,0,tau);g.fillStyle=c;g.fill()
}
function ring(x,z,h,R,n=64,ang=0){return Array.from({length:n},(_,j)=>[x+R*cos(j*tau/n+ang),z+R*sin(j*tau/n+ang),h])}
function cylinder(x,z,h,R,H,base,top,edge,n=40,Rt=R) {
 const low=ring(x,z,h,R,n),high=ring(x,z,h+H,Rt,n);
 for(let i=0;i<n;i++){
  const a=(i+.5)*tau/n+yaw,j=(i+1)%n;
  if(sin(a)<-.03&&R===Rt)continue;
  const color=mix(base,.7-.28*cos(a)+.15*sin(3*a));
  plane([low[i],low[j],high[j],high[i]],color,color,.75)
 }
 plane(high,top,edge,edge?1:0)
}
function box(x,z,h,w,d,H,top,side,angle=0,facade) {
 const xx=cos(angle),zz=sin(angle);
 function at(a,b,c){return [x+a*xx-b*zz,z+a*zz+b*xx,h+c]}
 const b=[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]];
 const roof=b.map(c=>at(...c,H));
 for(let i=0;i<4;i++){
  const p=b[i],e=b[(i+1)%4];
  const [ax,ay]=pt(at(...p,0)),[bx]=pt(at(...e,0));
  if(ax<bx)continue;
  const point=(f,y,extra=0)=>at(p[0]+(e[0]-p[0])*f,p[1]+(e[1]-p[1])*f,y+extra);
  const col=mix(side,[.96,.68,1.02,1.2][i]);
  plane([point(0,0),point(1,0),point(1,H),point(0,H)],col,col,.55);
  if(facade&&H>3){
   const span=(i%2===0?w:d),nx=Math.max(2,Math.floor(span/4.6)),ny=Math.max(1,Math.floor((H-2)/6));
   for(let j=0;j<ny;j++){
    const a=2+j*(H-2)/ny,hh=Math.min(2.8,(H-2)/ny*.52);
    if(facade.strip)line([point(.04,a),point(.96,a)],facade.cl+'9c',.9);
    else for(let k=0;k<nx;k++){
     const start=(k+.21)/nx,end=(k+.77)/nx;
     const on=sin(x+z+17*j+34*k+3*i)>.19;
     plane([point(start,a),point(end,a),point(end,a+hh),point(start,a+hh)],on?facade.cl:facade.dark||'#173d58')
    }
   }
   line([point(.02,0),point(.02,H),point(.98,H)],facade.cl+'bd',.9)
  }
 }
 plane(roof,top,'#bcf7fc52',.65)
}
function tree(x,z,h,R,green='#2bc2a3') {
 line([[x,z,h],[x,z,h+R*2.2]],'#85b7b9',1.4);
 disk(pt([x,z,h+R*1.66]),R,'#155466',1.15);
 disk(pt([x-R*.12,z,h+R*2.03]),R*.89,green);
 disk(pt([x-R*.3,z,h+R*2.41]),R*.54,mix(green,1.28));
}
function base(x,z,R,i){
 const c=colors[i],surface=['#235661','#26456a','#4b4d51'][i];
 glow(pt([x,z,-28]),R*1.52,c,.13)
 for(let k=0;k<3;k++)plane(ring(x,z,-37-k*5,R+7+7*k),'',c+(k?'25':'52'),.7)
 cylinder(x,z,-35,R*.81,13,'#123849','#19364a',c+'90',64,R*.95);
 cylinder(x,z,-25,R*.96,4,'#2095ab',mix(c,.9),c,64,R*.97);
 cylinder(x,z,-22,R*.97,18,'#1a4259','#31536a','#5b8ea5',64,R);
 for(let k=0;k<88;k++){
  let a=tau*k/88;if(sin(a+yaw)<0)continue;
  let ax=x+R*.98*cos(a),az=z+R*.98*sin(a);
  line([[ax,az,-18],[ax,az,-8]],k%4===0?c+'99':'#0c2739',k%4===0?1.5:2)
 }
 cylinder(x,z,-5,R,4,mix(c,.7),surface,c,70);
 plane(ring(x,z,0,R-5),surface,c+'68',1);
 plane(ring(x,z,.15,R-14),'#0c283d',c+'69',.5);
 plane(ring(x,z,.2,R-19),surface,c+'77',.8);
 for(let j=0;j<4;j++){
  let a=.38+j*PI/2;
  line([[x,z,.35],[x+(R-3)*cos(a),z+(R-3)*sin(a),.35]],'#122e3f',6);
  line([[x,z,.36],[x+(R-3)*cos(a),z+(R-3)*sin(a),.36]],'#91cad5',.6);
 }
 for(let j=0;j<72;j+=2){
  let a=j*tau/72,b=a+.034;
  line([[x+(R-16)*cos(a),z+(R-16)*sin(a),.4],[x+(R-16)*cos(b),z+(R-16)*sin(b),.4]],'#bfdbdeac',.8)
 }
 for(let k=0;k<18;k++){
  let a=k*tau/18;
  const p=pt([x+(R-4)*cos(a),z+(R-4)*sin(a),1]);
  disk(p,1.5,c);glow(p,5,c,.38)
 }
}
function bridge(a,b,Ra,Rb,cl){
 const d=Math.hypot(b[0]-a[0],b[1]-a[1]),nx=(b[0]-a[0])/d,nz=(b[1]-a[1])/d;
 const at=(t,w=0,h=0)=>{const x=Ra-3+(d-Ra-Rb+6)*t;return [a[0]+x*nx-nz*w,a[1]+x*nz+nx*w,h]};
 for(const w of [-8,8]){
  plane([at(0,w,-7),at(1,w,-7),at(1,w),at(0,w)],'#102c44');
  line([at(0,w,-5),at(1,w,-5)],cl,.9)
 }
 plane([at(0,-8),at(1,-8),at(1,8),at(0,8)],'#427188','#88b7c3',.8)
 for(const w of [-7,7]){
  line([at(0,w,2),at(1,w,2)],cl,1.4);
  for(let i=0;i<=12;i++)line([at(i/12,w,0),at(i/12,w,2)],cl,.7)
 }
 for(let i=0;i<12;i++)line([at(i/12,-.1,1),at((i+.45)/12,-.1,1)],'#fff5be',1);
 for(const f of [.19,.81]){
  for(const w of [-7,7])line([at(f,w,-10),at(f,w,20)],'#98c9d6',2.5);
  line([at(f,-7,19),at(f,7,19)],'#a9d5e2',2)
 }
 for(const w of [-7,7]){
  const arc=[];
  for(let i=0;i<=22;i++){
   let f=.19+i*.62/22,high=5+14*((i-11)/11)**2;
   arc.push(at(f,w,high));
   if(i%3===0)line([at(f,w,high),at(f,w,2)],'#88b1c9',.6)
  }
  line(arc,'#aad7e9',1)
 }
 routes.push([pt(at(0,0,3)),pt(at(1,0,3)),cl])
}
function district(i) {
 const [X,Z]=centers[i],c=colors[i],R=[114,94,106][i],items=[];
 const add=(x,z,fn)=>items.push({depth:x*v+z*u,fn:()=>fn(X+x,Z+z)});
 const roof=['#8be8de','#a7dbff','#ffdd98'][i],side=['#23687a','#396495','#ad7553'][i];
 function tower(x,z,w,h,a,shape=0){
  const H=h*(.89+shares[i]*.28);
  disk(pt([x,z,1]),w*.84,'#04213477',.54);
  box(x,z,.5,w+8,w+6,5,roof,side,a);
  const tiers=shape?3:1;
  for(let k=0;k<tiers;k++){
   let W=w-k*4,base=5.5+H*k/tiers,bh=H/tiers;
   box(x,z,base,W,W*.82,bh,mix(roof,.78),side,a,{cl:c,strip:shape&&k===2});
   box(x,z,base+bh-1,W+1,W*.82+1,1.7,roof,mix(c,.76),a);
  }
  box(x,z,H+6,w*.43,w*.45,4,roof,side,a);
  if(shape){
   line([[x,z,H+9],[x,z,H+29]],'#aae1eb',1.6)
   lights.push([pt([x,z,H+29]),c,1.35])
  }
 }
 function dome(x,z){
  const radius=37+shares[i]*16;
  cylinder(x,z,0,radius+9,7,'#497a9b','#1c4569',c);
  cylinder(x,z,7,radius+4,7,'#2d5e92','#45759f',c);
  const p=(j,k)=>[x+radius*cos(k*PI/12)*cos(j*tau/20),z+radius*cos(k*PI/12)*sin(j*tau/20),14+radius*sin(k*PI/12)];
  for(let k=0;k<6;k++)for(let j=0;j<20;j++){
   const angle=(j+.5)*tau/20+yaw;
   if(sin(angle)*cos(k*PI/12)*r+q*sin(k*PI/12)<0)continue;
   let color=mix('#3772b6',1.1-.36*cos(angle)+k*.055);
   plane([p(j,k),p(j+1,k),p(j+1,k+1)],color,'#bcf0ffb9',.7);
   plane([p(j,k),p(j,k+1),p(j+1,k+1)],mix(color,.83),'#9adfffcc',.8)
  }
  cylinder(x,z,14+radius,4,3,'#5490ba','#ceffff','#dff',15);
  glow(pt([x-10,z+5,14+radius]),22,'#d3faff',.45);
  lights.push([pt([x,z,18+radius]),'#c2f6ff',1.1]);
 }
 function home(x,z,w,h,a){
  const f=(X,Z,H)=>[x+X*cos(a)-Z*sin(a),z+X*sin(a)+Z*cos(a),H];
  const b=w*.55,d=w*.41,top=h+w*.32;
  box(x,z,0,w,w*.74,h,'#ffdea8','#b18461',a,{cl:'#ffedb7',dark:'#805d4e'});
  for(const k of [-1,1]){
   plane([f(k*b,-d,h),f(k*b,d,h),f(k*b,0,top)],'#eeb97d');
   plane([f(-b,0,top),f(b,0,top),f(b,k*d,h),f(-b,k*d,h)],k<0?'#f9bd6d':'#b86842','#ffca80',.9)
  }
  line([f(-b,0,top),f(b,0,top)],'#ffe1a2',1.7)
 }
 for(let k=0;k<31;k++){
  const a=(k+.42)*tau/31,rad=R-(k%2===0?24:10);
  if(k%5===0||k===12||k===18)continue;
  add(rad*cos(a),rad*sin(a),(x,z)=>tree(x,z,.5,3+(k*7%9)*.36,i===2?(k%3?'#5ebba0':'#daa252'):'#249d91'))
 }
 if(i===0){
  add(-47,-24,(x,z)=>tower(x,z,27,82,.54));
  add(34,-31,(x,z)=>tower(x,z,25,67,.54));
  add(-6,-7,(x,z)=>tower(x,z,41,127,.54,1));
  add(45,8,(x,z)=>tower(x,z,27,49,.54));
  add(-43,22,(x,z)=>tower(x,z,32,44,.54));
  add(1,45,(x,z)=>tower(x,z,26,27,.54));
  add(54,44,(x,z)=>{for(let k=0;k<3;k++)box(x+k*4,z-k*6,1,23,5,2,'#3187ad','#89cce2',.54)});
 }else if(i===1){
  add(48,-18,(x,z)=>tower(x,z,18,35,-.43));
  add(-47,-12,(x,z)=>tower(x,z,18,31,.36));
  add(0,0,dome);
  add(-15,49,(x,z)=>box(x,z,0,43,11,11,roof,side,.27,{cl:c}));
  add(46,35,(x,z)=>{line([[x,z,0],[x,z,29]],'#c8eeff',2);lights.push([pt([x,z,30]),c,1])});
 }else{
  for(const [x,z,w,h,a] of [[-42,-26,31,23,.57],[37,-35,32,28,.42],[0,-38,23,21,.42],[59,6,27,21,-.44],[-51,18,27,21,.47],[-23,49,25,15,.3],[23,43,33,18,-.49]])add(x,z,(X,Z)=>home(X,Z,w,h,a));
  add(0,1,(x,z)=>{
   const a=-.22;
   box(x,z,1,70,41,5,'#ffe0a6','#bd8b5e',a);
   box(x,z,6,58,32,29,'#fed595','#946651',a,{cl:'#ffefb6'});
   for(let j=-2;j<=2;j++)cylinder(x+j*11*cos(a)-17*sin(a),z+17*cos(a)+j*11*sin(a),7,1.45,27,'#ffcc88','#ffdfa1',null,10);
   home(x,z,63,35,a);
   for(let j=-2;j<=2;j++)cylinder(x+j*12*cos(a)-24*sin(a),z+24*cos(a)+j*12*sin(a),6,1.45,28,'#ffd494','#ffe3a8',null,9);
   line([[x,z,55],[x,z,76]],'#ffeac2',1.4);
   plane([[x,z,76],[x+14,z,72],[x,z,68]],c)
  })
 }
 items.sort((a,b)=>a.depth-b.depth).forEach(d=>d.fn());
}
function paint(){
 busy=false;
 const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
 const dpi=Math.min(2,devicePixelRatio||1);
 const W=Math.round(w*dpi),H=Math.round(h*dpi);
 if(canvas.width!==W||canvas.height!==H){canvas.width=back.width=W;canvas.height=back.height=H}
 unit=Math.min(W/802,H/435);scale=unit/dpi;origin=219;
 u=cos(yaw);v=sin(yaw);q=sin(pitch);r=cos(pitch);
 g=back.getContext('2d');g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);g.translate(W/2,H/2);g.scale(unit,unit);g.translate(-410,-215);
 g.lineJoin='round';g.lineCap='round';
 glow([407,186],283,'#135097',.29);glow([183,226],199,'#149c93',.19);glow([637,236],198,'#e28837',.085)
 for(let j=-20;j<=20;j++){
  for(const s of [-1,1])line([[j*28,-580,-58],[j*28+s*1160,580,-58]],'#819bdf12',.6)
 }
 for(let j=0;j<124;j++){
  const x=(j*j*19+17*j+79)%838, y=(j*j*37+j*23+87)%442;
  disk([x,y],.45+(j%6)/8,'#7ed5ff'+(j%4?'60':'ae'))
 }
 [304,322,379].forEach((rad,i)=>plane(ring(0,0,-24,rad,130),null,i===1?'#46709a59':'#46709a40',.8));
 routes=[];lights=[];
 const radii=[114,94,106];
 const order=[0,1,2].sort((a,b)=>pt(centers[a])[1]-pt(centers[b])[1]);
 // A tinted pool of light and a dotted rim mark the selected district.
 if(districtId>=0){
  const [x,z]=centers[districtId],c=colors[districtId];
  glow(pt([x,z,25]),185,c,.29);
  g.setLineDash([3,5]);plane(ring(x,z,-4,radii[districtId]+18,96),null,c+'cc',1.55);g.setLineDash([])
 }
 order.forEach(i=>base(...centers[i],radii[i],i));
 [[1,0],[1,2],[0,2]].forEach(([a,b],i)=>bridge(centers[a],centers[b],radii[a],radii[b],colors[i]));
 order.forEach(i=>district(i));
 centers.forEach((p,i)=>{
  const anchor=pt([p[0],p[1],i===1?78:-3]);
  const x=i===1?410:(w<590?(i===0?201:610):limit(anchor[0],140,678)),y=i===1?39:386;
  const el=document.getElementById('label'+i);
  const margin=el.offsetWidth/2+6;
  el.style.left=limit(w/2+(x-410)*scale,margin,w-margin)+'px';el.style.top=(h/2+(y-215)*scale)+'px';
  if(w>=590||i===1){
   const dot=pt([p[0],p[1]+(i===1?0:radii[i]),i===1?65:-18]);
   poly([dot,[x,y]],null,colors[i]+'9c',1,false);disk(dot,2.4,colors[i])
  }
 });
 draw()
}
function draw(){
 g=canvas.getContext('2d');g.setTransform(1,0,0,1,0,0);
 g.clearRect(0,0,canvas.width,canvas.height);g.drawImage(back,0,0);
 g.translate(canvas.width/2,canvas.height/2);g.scale(unit,unit);g.translate(-410,-215);
 centers.forEach(([x,z],i)=>{
  const radius=[114,94,106][i]+6;
  progress[i]+=pause?shares[i]-progress[i]:(shares[i]-progress[i])*.14;
  const len=progress[i];
  const at=f=>pt([x+radius*cos(f*tau-yaw),z+radius*sin(f*tau-yaw),-.5]);
  // A complete front semicircle means the district receives the whole fund.
  const c=colors[i];
  if(len>.0005){
   const pts=Array.from({length:121},(_,j)=>at(.5*j/120*len));
   poly(pts,null,c+'42',7,false);poly(pts,null,c,2.6,false);
   glow(pts.at(-1),9,c,.6);disk(pts.at(-1),2.5,'#fff');
  }
 });
 routes.forEach(([p,e,c],idx)=>{
  const y=(t*(.16+.26*shares[idx])+idx*.43)%1;
  for(let j=0;j<7;j++){
   const f=(y+1-j*.011)%1,at=p.map((x,i)=>x+(e[i]-x)*f);disk(at,2-j*.22,c);
   if(j===0){glow(at,10,c,.74);disk(at,1.45,'#fff')}
  }
 });
 lights.forEach(([xy,c,r],i)=>{glow(xy,10*r,c,.6+.36*sin(t*3.2+i));disk(xy,1.6*r,'#fff')});
}
let frame=0;
function animate(now){
 frame=0;
 if(!shown||pause||document.hidden)return;
 if(now-last>=46&&unit){t+=Math.min((now-last)/1000,.1);last=now;draw()}
 frame=requestAnimationFrame(animate)
}
function schedule(){if(!busy){busy=true;requestAnimationFrame(paint)}}
function play(){if(!frame)frame=requestAnimationFrame(animate)}
// Reproject each district as the camera moves. Taps and key presses never change funding.
function locate(e){
 const b=canvas.getBoundingClientRect();
 const dx=410+(e.clientX-b.left-b.width/2)/scale,dy=215+(e.clientY-b.top-b.height/2)/scale;
 let best=1,found=-1;
 centers.forEach(([x,z],i)=>{
  const [cx,cy]=pt([x,z,[30,17,16][i]]);
  const R=[116,96,108][i];
  const d=((dx-cx)/R)**2+((dy-cy)/(q*R+[49,25,21][i]))**2;
  if(d<best){best=d;found=i}
 });
 return found
}
function focusDistrict(i,instant=false){
 cancelAnimationFrame(flight);
 districtId=i;
 const y0=yaw,p0=pitch,toYaw=[-.28,.16,.28][i]??0,toPitch=[.46,.61,.49][i]??.517;
 const stamp=performance.now();
 function camera(now){
  const f=instant||pause||matchMedia('(prefers-reduced-motion: reduce)').matches?1:limit((now-stamp)/475,0,1);
  const k=f*f*(3-2*f);
  yaw=y0+(toYaw-y0)*k;pitch=p0+(toPitch-p0)*k;schedule();
  if(f<1)flight=requestAnimationFrame(camera)
 }
 camera(stamp);
 canvas.dispatchEvent(new CustomEvent('district',{detail:i}))
}
const pick=i=>focusDistrict(districtId===i?-1:i);
centers.forEach((_,i)=>document.getElementById('label'+i).addEventListener('click',()=>pick(i)));
let start;
canvas.addEventListener('pointerdown',e=>{
 if(e.button!==0)return;
 cancelAnimationFrame(flight);start=[e.clientX,e.clientY,yaw,pitch,e.pointerId];canvas.setPointerCapture(e.pointerId)
});
canvas.addEventListener('pointermove',e=>{
 if(!start){canvas.style.cursor=locate(e)>=0?'pointer':'grab';return}
 if(!canvas.hasPointerCapture(e.pointerId)||e.pointerId!==start[4])return;
 if(!start[5]&&Math.hypot(e.clientX-start[0],e.clientY-start[1])<=4)return;
 start[5]=true;canvas.style.cursor='grabbing';
 yaw=limit(start[2]+(e.clientX-start[0])*.004,-.53,.53);
 pitch=limit(start[3]+(e.clientY-start[1])*.002,.4,.62);schedule()
});
canvas.addEventListener('pointerup',e=>{
 if(start&&start[4]===e.pointerId&&!start[5]){
  const i=locate(e);
  if(i!==-1)pick(i)
 }
});
canvas.addEventListener('lostpointercapture',()=>{start=null;canvas.style.cursor='grab'});
canvas.addEventListener('keydown',e=>{
 if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home'].includes(e.key)){
  e.preventDefault();cancelAnimationFrame(flight);yaw=limit(yaw+({'ArrowLeft':-.1,'ArrowRight':.1}[e.key]||0),-.53,.53);
  pitch=limit(pitch+({ArrowUp:-.04,ArrowDown:.04}[e.key]||0),.4,.62);
  if(e.key==='Home')focusDistrict(-1,true);schedule()
 }
});
new ResizeObserver(schedule).observe(view);
new IntersectionObserver(([e])=>{shown=e.isIntersecting;play()}).observe(view);
document.addEventListener('visibilitychange',play);
window.City={update(s){shares=s.slice();schedule()},home(){focusDistrict(-1,true)},
 toggle(){pause=!pause;play();return pause},get paused(){return pause}};
schedule();play()
})();
