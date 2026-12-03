'use strict';
// Original lightweight art-directed liquid: spring surface + ballistic droplets + DOM collisions.
(() => {
const canvas=document.querySelector('#liquid');
if(!canvas)return;
const ctx=canvas.getContext('2d');
const toggles=[...document.querySelectorAll('.effects')],reduce=matchMedia('(prefers-reduced-motion: reduce)');
let enabled=!reduce.matches;
try{enabled=enabled&&localStorage.getItem('carnivore-liquid')!=='off'}catch{}
let w=0,h=0,dpr=1,lastY=scrollY,lastScroll=performance.now(),energy=0,raf=0,lastTime=0,acc=0;
const obstacleNodes=[...document.querySelectorAll('.collision,.salon-frame,.transformation-photo,.recipe-card')];
let measureDirty=false,dropTexture=null;
let surface=[],drops=[],stains=[],obstacles=[],lastSpawn=0,pointer=.66,flow=0,phase=0,scrollDirection=1;
const nodes=85,STEP=1/60;
function resize(){const bounds=canvas.getBoundingClientRect(),oldW=w,oldH=h,nextDpr=Math.min(devicePixelRatio||1,1.5);if(bounds.width<=1100&&w===bounds.width&&h===bounds.height&&dpr===nextDpr)return;w=bounds.width;h=bounds.height;dpr=nextDpr;canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);if(!surface.length)surface=Array.from({length:nodes},()=>({y:0,v:0}));if(oldW&&oldH)for(const p of drops){p.x*=w/oldW;p.y+=h-oldH}measure();wake()}
function measure(){obstacles=obstacleNodes.map(el=>({el,r:el.getBoundingClientRect()})).filter(o=>o.r.bottom>0&&o.r.top<h)}
function state(){for(const toggle of toggles){toggle.setAttribute('aria-pressed',String(enabled));toggle.textContent=enabled?'◉ Сочный кровавый режим: вкл.':'○ Сочный кровавый режим: выкл.'}canvas.style.display=enabled?'block':'none'}
function wake(){if(enabled&&!document.hidden&&!raf){lastTime=performance.now();raf=requestAnimationFrame(frame)}}
function splash(force){
 const now=performance.now();if(now-lastSpawn<42)return;lastSpawn=now;
 const count=Math.min(w<700?36:62,Math.floor(force*3.5+12)),spread=w>1100?1.5:1.1;
 for(let i=0;i<count;i++){
  const side=Math.random()<(.5+flow*.2),x=side?w*(.02+Math.random()*.3):w*(.68+Math.random()*.3);
  const launch=Math.min(h*1.12,180+force*49),r=1.5+Math.random()*6.5;
  drops.push({x,y:h-12-energy*2,vx:((side?1:-1)*(100+Math.random()*330)+(Math.random()-.5)*340+flow*210)*spread,vy:-Math.sqrt(2*920*launch)*(.7+Math.random()*.55),r,life:4.2,bounces:0});
 }
 const cap=w<700?210:340;if(drops.length>cap)drops.splice(0,drops.length-cap);
}
function level(){return Math.min(h*.35,7+energy*7)}
function wave(i){return surface[i].y+Math.sin(i/(nodes-1)*Math.PI*2+phase)*energy*1.15+Math.cos(i/(nodes-1)*Math.PI)*flow*energy*1.6}
function inject(force){LiquidMotion.impulse(surface,pointer,force);splash(force)}
function step(){const target=level();LiquidMotion.step(surface,STEP);energy*=.991;flow*=.988;phase+=STEP*(2.8+energy*.08);
for(let i=drops.length-1;i>=0;i--){const p=drops[i],ox=p.x,oy=p.y;p.vy+=920*STEP;p.vx*=.996;p.x+=p.vx*STEP;p.y+=p.vy*STEP;p.life-=STEP;
if(p.x<p.r||p.x>w-p.r){p.x=Math.max(p.r,Math.min(w-p.r,p.x));p.vx*=-.86}
if(p.bounces<4)for(const o of obstacles){const r=o.r;if(p.x>r.left&&p.x<r.right&&p.y>r.top-p.r&&p.y<r.bottom+p.r){if(oy<r.top&&p.vy>0){p.y=r.top-p.r;p.vy*=-.72;p.vx+=(Math.random()-.5)*480+flow*200;p.bounces++;stains.push({el:o.el,x:(p.x-r.left)/r.width,y:0,r:p.r*2,age:0});break}else if(oy>r.bottom&&p.vy<0){p.y=r.bottom+p.r;p.vy*=-.68;p.vx+=flow*180;p.bounces++;break}else if(ox<r.left||ox>r.right){p.vx*=-.88;p.vy-=100+Math.random()*180;p.x=ox;p.bounces++;break}}}
if(p.y>h-target){const k=Math.max(0,Math.min(nodes-1,Math.round(p.x/w*(nodes-1))));surface[k].v-=p.r*11;drops.splice(i,1)}else if(p.life<=0||p.x<-30||p.x>w+30)drops.splice(i,1)}
for(let i=stains.length-1;i>=0;i--){stains[i].age+=STEP;if(stains[i].age>2.8)stains.splice(i,1)}if(stains.length>65)stains.splice(0,stains.length-65)}
function draw(){ctx.clearRect(0,0,w,h);const base=h-level();const grad=ctx.createLinearGradient(0,base-65,0,h);grad.addColorStop(0,'#94182a');grad.addColorStop(.35,'#680b1c');grad.addColorStop(1,'#30030c');ctx.fillStyle=grad;ctx.beginPath();ctx.moveTo(0,h);ctx.lineTo(0,base+wave(0));for(let i=1;i<nodes;i++){const x=i*w/(nodes-1),px=(i-1)*w/(nodes-1);ctx.quadraticCurveTo(px,base+wave(i-1),(px+x)/2,base+(wave(i-1)+wave(i))/2)}ctx.lineTo(w,base+wave(nodes-1));ctx.lineTo(w,h);ctx.closePath();ctx.fill();ctx.strokeStyle='#bd626450';ctx.lineWidth=1;ctx.stroke();
for(const p of drops){const stretch=Math.min(3.8,1+Math.abs(p.vy)/420);ctx.save();ctx.translate(p.x,p.y);ctx.rotate(-Math.atan2(p.vx,p.vy));if(!dropTexture){dropTexture=document.createElement('canvas');dropTexture.width=dropTexture.height=48;const gctx=dropTexture.getContext('2d'),g=gctx.createRadialGradient(18,16,1,24,24,24);g.addColorStop(0,'#b84956');g.addColorStop(.28,'#781326');g.addColorStop(1,'#36040f');gctx.fillStyle=g;gctx.beginPath();gctx.arc(24,24,23,0,Math.PI*2);gctx.fill()}const rx=p.r/Math.sqrt(stretch),ry=p.r*stretch;ctx.drawImage(dropTexture,-rx,-ry,rx*2,ry*2);ctx.restore()}
for(const s of stains){const o=obstacles.find(o=>o.el===s.el);if(!o)continue;ctx.globalAlpha=Math.max(0,1-s.age/2.8)*.58;ctx.fillStyle='#590b1b';ctx.beginPath();ctx.ellipse(o.r.left+o.r.width*s.x,o.r.top+Math.min(s.age*8,20),s.r*(1+s.age*.15),s.r+s.age*3,0,0,Math.PI*2);ctx.fill()}ctx.globalAlpha=1}
function frame(t){raf=0;if(!enabled||document.hidden)return;if(measureDirty){measure();measureDirty=false;}acc+=Math.min((t-lastTime)/1000,.05);lastTime=t;while(acc>=STEP){step();acc-=STEP}draw();const moving=energy>.025||drops.length||stains.length||surface.some(s=>Math.abs(s.v)>.08||Math.abs(s.y)>.08);if(moving)raf=requestAnimationFrame(frame)}
addEventListener('scroll',()=>{const now=performance.now(),dy=scrollY-lastY,dt=Math.max(16,now-lastScroll),speed=Math.min(17,Math.abs(dy)/dt*3);lastY=scrollY;lastScroll=now;if(!enabled)return;scrollDirection=Math.sign(dy)||scrollDirection;flow=Math.max(-1,Math.min(1,flow+scrollDirection*speed*.08));energy=Math.min(30,energy+speed*.5);pointer=.5+Math.sin(now/280)*.38;measureDirty=true;if(speed>.3)inject(speed*1.25);wake()},{passive:true});
addEventListener('pointermove',e=>{pointer=Math.max(.02,Math.min(.98,e.clientX/w))},{passive:true});
addEventListener('resize',resize,{passive:true});window.visualViewport?.addEventListener('resize',resize,{passive:true});document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(raf);raf=0}else wake()});
toggles.forEach(toggle=>toggle.addEventListener('click',()=>{enabled=!enabled&&!reduce.matches;try{localStorage.setItem('carnivore-liquid',enabled?'on':'off')}catch{}state();if(enabled){energy=2;inject(3);wake()}else{cancelAnimationFrame(raf);raf=0;ctx.clearRect(0,0,w,h)}}));
reduce.addEventListener('change',()=>{enabled=!reduce.matches;state();wake()});state();resize();
const dialog=document.querySelector('#letter'),secret=document.querySelector('#secret');if(!dialog||!secret)return;secret.addEventListener('click',()=>dialog.showModal());dialog.querySelector('.close').addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()}});
})();
