/* V2.6 — motor de movimento; ajuste os parâmetros em motionData.js. */
(() => {
'use strict';
const defaults = {"globalBackground":{"duration":24,"secondaryDuration":31,"delay":0,"easing":"ease-in-out","repeat":"infinite","yoyo":true,"gradientShift":8,"amplitude":5,"scaleMin":1.16,"scaleMax":1.27},"homeHero":{"duration":1.1,"delay":0.12,"stagger":0.17,"easing":"cubic-bezier(.2,.72,.25,1)","amplitude":24,"copyDuration":0.9,"copyDelay":0.44,"copyDistance":10,"revealDuration":0.6,"revealDistance":20},"orb3D":{"duration":1.45,"delay":0,"easing":"cubic-bezier(.2,.72,.25,1)","repeat":"infinite","yoyo":true,"rotationSpeed":{"x":0.83,"y":0.71,"z":0.49,"rings":28},"amplitude":{"x":7,"y":10,"z":2.3,"scale":0.018},"floatDistance":8,"floatSpeed":1.35,"pulseSpeed":1.05,"parallaxStrength":{"x":11,"y":9,"scroll":13,"scrollRotation":5},"smoothing":5.8,"entranceScale":0.93},"existing3DObjects":{"duration":12,"delay":0,"stagger":2,"easing":"ease-in-out","repeat":"infinite","yoyo":true,"floatDistance":14,"rotationSpeed":8,"blur":5.5,"opacity":0.28},"imagesBlurGradient":{"duration":20,"delay":0,"easing":"ease-in-out","repeat":"infinite","yoyo":true,"blurRange":[0.65,26],"mobileBlur":20,"gradientShift":8,"amplitude":7,"parallaxStrength":{"x":15,"y":12,"scroll":12},"readProtection":0.93,"coverBlur":12,"coverFade":24,"grainOpacity":0.19},"headerNav":{"duration":0.25,"delay":0,"easing":"ease","amplitude":4,"gap":"4cm","mobileGap":20,"hoverColor":"#ff526b","lightHoverColor":"#9c1837"},"interface":{"duration":0.3,"easing":"ease","hoverDuration":0.25,"hoverDistance":5,"imageDuration":0.6,"imageScale":1.035,"stageDuration":0.25}};
const input=window.motionData || {};
// Aceita footerNav como alias legado, mas os links ficam exclusivamente no topo.
const source={...input,headerNav:input.headerNav || input.footerNav};
function merge(d,v){if(d==='infinite'&&typeof v==='number'&&Number.isFinite(v)&&v>=0)return v;if(Array.isArray(d))return Array.isArray(v)&&v.length===d.length?v.map((x,i)=>merge(d[i],x)):d.slice();if(d&&typeof d==='object')return Object.fromEntries(Object.entries(d).map(([k,x])=>[k,merge(x,v?.[k])]));if(typeof d==='number')return typeof v==='number'&&Number.isFinite(v)?Math.max(-10000,Math.min(10000,v)):d;if(typeof d==='boolean')return typeof v==='boolean'?v:d;return typeof v==='string'&&v.trim()?v:d;}
const c=merge(defaults,source), root=document.documentElement, reduced=matchMedia('(prefers-reduced-motion: reduce)');
const g=c.globalBackground,h=c.homeHero,o=c.orb3D,d=c.existing3DObjects,a=c.imagesBlurGradient,n=c.headerNav,u=c.interface;
const clamp=(x,l,r)=>Math.max(l,Math.min(r,x)), sec=x=>Math.max(0,x)+'s', px=x=>x+'px', deg=x=>x+'deg';
const ease=x=>CSS.supports('animation-timing-function',x)?x:'ease-in-out';
const count=x=>x==='infinite'?x:/^\d+(\.\d+)?$/.test(String(x))?String(x):'infinite';
const dir=x=>x?'alternate':'normal';
const vars={
 'flow-duration':sec(g.duration),'flow-secondary':sec(g.secondaryDuration),'flow-delay':sec(g.delay),'flow-ease':ease(g.easing),'flow-repeat':count(g.repeat),'flow-direction':dir(g.yoyo),'flow-shift':g.gradientShift+'%','flow-amplitude':g.amplitude+'%','flow-scale-min':g.scaleMin,'flow-scale-max':g.scaleMax,
 'name-duration':sec(h.duration),'name-delay':sec(h.delay),'name-delay2':sec(h.delay+h.stagger),'name-ease':ease(h.easing),'name-distance':px(h.amplitude),'copy-duration':sec(h.copyDuration),'copy-delay':sec(h.copyDelay),'copy-distance':px(h.copyDistance),'reveal-duration':sec(h.revealDuration),'reveal-distance':px(h.revealDistance),
 'orb-duration':sec(o.duration),'orb-delay':sec(o.delay),'orb-ease':ease(o.easing),'orb-entry-scale':o.entranceScale,'ring-duration':sec(o.rotationSpeed.rings),'orb-repeat':count(o.repeat),'orb-direction':dir(o.yoyo),
 'tool-duration':sec(d.duration),'tool-ease':ease(d.easing),'tool-repeat':count(d.repeat),'tool-direction':dir(d.yoyo),'tool-float':px(d.floatDistance),'tool-rotation':deg(d.rotationSpeed),'tool-blur':px(Math.max(0,d.blur)),'tool-opacity':clamp(d.opacity,0,1),
 'art-duration':sec(a.duration),'art-delay':sec(a.delay),'art-ease':ease(a.easing),'art-repeat':count(a.repeat),'art-direction':dir(a.yoyo),'art-shift':px(a.gradientShift),'art-amplitude':px(a.amplitude),'art-blur-min':px(Math.max(0,a.blurRange[0])),'art-blur-max':px(Math.max(0,a.blurRange[1])),'art-blur-mobile':px(Math.max(0,a.mobileBlur)),'read-protection':clamp(a.readProtection,.85,1),'cover-blur':px(Math.max(0,a.coverBlur)),'cover-fade':clamp(a.coverFade,0,60)+'%','grain-opacity':clamp(a.grainOpacity,0,.35),
 'nav-duration':sec(n.duration),'nav-delay':sec(n.delay),'nav-ease':ease(n.easing),'nav-lift':px(-n.amplitude),'nav-gap':CSS.supports('gap',n.gap)?n.gap:'4cm','nav-mobile-gap':px(clamp(n.mobileGap,4,32)),'nav-scarlet':CSS.supports('color',n.hoverColor)?n.hoverColor:'#ff526b','nav-scarlet-light':CSS.supports('color',n.lightHoverColor)?n.lightHoverColor:'#9c1837',
 'ui-duration':sec(u.duration),'ui-ease':ease(u.easing),'hover-duration':sec(u.hoverDuration),'hover-distance':px(-u.hoverDistance),'image-duration':sec(u.imageDuration),'image-scale':u.imageScale,'stage-duration':sec(u.stageDuration)
};
Object.entries(vars).forEach(([k,v])=>root.style.setProperty('--m-'+k,v));
document.querySelectorAll('.design-float').forEach((el,i)=>el.style.setProperty('--delay',(d.delay-i*d.stagger)+'s'));
const hero=document.querySelector('.hero'), orb=document.querySelector('#orb'),svg=orb?.querySelector('svg'),art=hero?.querySelector('.editorial-atmosphere'),toggle=document.querySelector('.motion-toggle');
let paused=false;try{paused=localStorage.getItem('jv-motion')==='paused'}catch{}
let frame=0,visible=true,time=0,last=0,px0=0,py0=0,tx=0,ty=0,scroll=0,scrollTarget=0;
const allowed=()=>!reduced.matches&&!paused&&!document.hidden&&visible;
function stop(){if(frame)cancelAnimationFrame(frame);frame=0;last=0;}
function reset(){if(svg)svg.style.transform='';if(art){art.style.removeProperty('--drift-x');art.style.removeProperty('--drift-y');}}
function tick(now){frame=0;if(!allowed()){last=0;return;}const dt=last?Math.min((now-last)/1000,.05):0;last=now;time+=dt;
 const k=1-Math.exp(-dt*Math.max(.01,o.smoothing));px0+=(tx-px0)*k;py0+=(ty-py0)*k;scroll+=(scrollTarget-scroll)*k;
 const t=Math.max(0,time-o.delay), entrance=clamp(t/Math.max(.01,o.duration),0,1), cycles=o.repeat==='infinite'?Infinity:Math.max(0,Number(o.repeat)||0), active=cycles===Infinity||t<cycles*Math.max(.01,o.rotationSpeed.rings), phase=active?t:cycles*Math.max(.01,o.rotationSpeed.rings);
 const f=o.yoyo?Math.sin:(x)=>2*((x/(2*Math.PI)%1+1)%1)-1;
 const y=f(phase*o.floatSpeed)*o.floatDistance-scroll*o.parallaxStrength.scroll;
 const rx=f(phase*o.rotationSpeed.x+Math.PI/2)*o.amplitude.x+py0*o.parallaxStrength.y+scroll*o.parallaxStrength.scrollRotation;
 const ry=f(phase*o.rotationSpeed.y)*o.amplitude.y+px0*o.parallaxStrength.x,rz=f(phase*o.rotationSpeed.z)*o.amplitude.z,s=1+f(phase*o.pulseSpeed)*o.amplitude.scale*entrance;
 if(svg)svg.style.transform=`translate3d(0,${(y*entrance).toFixed(2)}px,0) rotateX(${(rx*entrance).toFixed(2)}deg) rotateY(${(ry*entrance).toFixed(2)}deg) rotateZ(${(rz*entrance).toFixed(2)}deg) scale(${s.toFixed(4)})`;
 if(art){art.style.setProperty('--drift-x',(px0*a.parallaxStrength.x).toFixed(2)+'px');art.style.setProperty('--drift-y',(py0*a.parallaxStrength.y-scroll*a.parallaxStrength.scroll).toFixed(2)+'px');}frame=requestAnimationFrame(tick);}
function sync(){root.dataset.motion=paused||reduced.matches?'paused':'running';root.dataset.heroVisible=String(visible);root.dataset.tabHidden=String(document.hidden);if(toggle){toggle.setAttribute('aria-pressed',String(paused||reduced.matches));toggle.textContent=reduced.matches?'Movimento reduzido pelo sistema':paused?'Retomar animações':'Pausar animações';toggle.disabled=reduced.matches;}if(hero&&svg&&allowed()){if(!frame)frame=requestAnimationFrame(tick);}else{stop();if(paused||reduced.matches)reset();}}
toggle?.addEventListener('click',()=>{paused=!paused;try{localStorage.setItem('jv-motion',paused?'paused':'running')}catch{}sync()});reduced.addEventListener('change',sync);document.addEventListener('visibilitychange',sync);
if(hero){const update=()=>{scrollTarget=clamp(window.scrollY/Math.max(hero.offsetHeight,1),0,1)};window.addEventListener('scroll',update,{passive:true});update();hero.addEventListener('pointermove',e=>{if(e.pointerType==='touch')return;const r=hero.getBoundingClientRect();tx=clamp((e.clientX-r.left-r.width/2)/(r.width/2),-1,1);ty=clamp(-(e.clientY-r.top-r.height/2)/(r.height/2),-1,1)},{passive:true});hero.addEventListener('pointerleave',()=>{tx=ty=0});if('IntersectionObserver'in window)new IntersectionObserver(([e])=>{visible=e.isIntersecting;sync()},{rootMargin:'60px'}).observe(hero);}
sync();
})();
