'use strict';
// Lightweight, translucent turbulent wisps; texture is prepared once, not per frame.
(() => {
 const canvas=document.querySelector('#steak-steam'),steak=document.querySelector('.steak');
 if(!canvas||!steak)return;
 const ctx=canvas.getContext('2d'),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let w=1,h=1,raf=0,last=0,spawn=0,inView=false,particles=[];
 const hash=(x,y,s)=>{const n=Math.sin(x*127.1+y*311.7+s*67.3)*43758.5453;return n-Math.floor(n)};
 function noise(x,y,s){const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return (hash(i,j,s)*(1-u)+hash(i+1,j,s)*u)*(1-v)+(hash(i,j+1,s)*(1-u)+hash(i+1,j+1,s)*u)*v;}
 const textures=Array.from({length:3},(_,seed)=>{
  const c=document.createElement('canvas');c.width=c.height=96;const g=c.getContext('2d'),data=g.createImageData(96,96);
  for(let y=0;y<96;y++)for(let x=0;x<96;x++){
   const dx=(x-48)/43,dy=(y-48)/43,r=dx*dx+dy*dy;
   const f=.55*noise(x/18,y/18,seed)+.3*noise(x/8,y/8,seed+3)+.15*noise(x/3,y/3,seed+7);
   const a=Math.max(0,f-.2)*Math.exp(-r*3.5)*.65,i=(y*96+x)*4;
   data.data[i]=data.data[i+1]=data.data[i+2]=116+Math.round(f*30);data.data[i+3]=Math.round(a*255);
  }
  g.putImageData(data,0,0);return c;
 });
 function size(){
  const r=steak.getBoundingClientRect(),host=steak.parentElement.getBoundingClientRect();w=r.width;h=r.height*1.1;
  canvas.style.left=(r.left-host.left)+'px';canvas.style.top=(r.top-host.top-r.height*.35)+'px';canvas.style.width=w+'px';canvas.style.height=h+'px';
  const dpr=Math.min(devicePixelRatio||1,1.25);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
 }
 function wake(){if(!raf&&inView&&!document.hidden&&!reduced.matches){last=performance.now();raf=requestAnimationFrame(draw);}}
 function stop(){cancelAnimationFrame(raf);raf=0;}
 function draw(now){
  raf=0;if(!inView||document.hidden||reduced.matches)return;
  if(now-last<32){raf=requestAnimationFrame(draw);return;}
  const dt=Math.min(.07,(now-last)/1000);last=now;spawn+=dt;
  if(spawn>.16&&particles.length<38){spawn=0;particles.push({x:w*(.54+Math.random()*.18),y:h*.60,age:0,life:4.2+Math.random()*1.9,phase:Math.random()*6.28,r:10+Math.random()*12,texture:Math.floor(Math.random()*3)});}
  ctx.clearRect(0,0,w,h);
  for(let i=particles.length-1;i>=0;i--){
   const p=particles[i];p.age+=dt;if(p.age>p.life){particles.splice(i,1);continue;}
   const t=p.age/p.life;p.y-=dt*(h*.055+p.age*3);p.x+=dt*(Math.sin(p.phase+p.age*1.1)*13+Math.sin(now/2800)*5);
   const radius=p.r+p.age*9,fade=Math.sin(Math.PI*t)*(.64-.27*t);
   ctx.save();ctx.translate(p.x,p.y);ctx.rotate(Math.sin(p.phase+p.age*.65)*.45);ctx.globalAlpha=fade;
   ctx.drawImage(textures[p.texture],-radius,-radius*1.8,radius*2,radius*3.6);ctx.restore();
  }
  raf=requestAnimationFrame(draw);
 }
 new ResizeObserver(size).observe(steak);new IntersectionObserver(entries=>{inView=entries[0].isIntersecting;if(inView)wake();else stop();}).observe(steak);
 document.addEventListener('visibilitychange',()=>document.hidden?stop():wake());reduced.addEventListener('change',()=>{if(reduced.matches){stop();ctx.clearRect(0,0,w,h);}else wake();});
 steak.addEventListener('load',size);size();
})();
