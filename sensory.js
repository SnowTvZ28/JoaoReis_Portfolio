/* Progressive enhancement: limited reveals, progress and UI state choreography. */
(()=>{'use strict';const root=document.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)'),enabled=()=>!reduce.matches&&root.dataset.motion!=='paused',progress=document.querySelector('.sense-progress');let frame=0,maxScroll=0;const animations=new Set();
function animate(el,frames,options){if(!el||el.closest('[data-type]')||el.querySelector('[data-type]')||!enabled()||typeof el.animate!=='function')return;const a=el.animate(frames,{easing:'cubic-bezier(.23,1,.32,1)',fill:'none',...options});animations.add(a);a.finished.catch(()=>{}).finally(()=>animations.delete(a));return a}
function update(){frame=0;if(progress)progress.style.transform=`scaleX(${Math.max(0,Math.min(1,maxScroll?scrollY/maxScroll:0))})`}
function request(){if(!frame)frame=requestAnimationFrame(update)}function measure(){maxScroll=Math.max(0,document.documentElement.scrollHeight-innerHeight);request()}
addEventListener('scroll',request,{passive:true});addEventListener('resize',measure,{passive:true});if('ResizeObserver'in window)new ResizeObserver(measure).observe(document.body);measure();
function reveal(el,delay=0){animate(el,[{opacity:.65,transform:'translateY(12px)'},{opacity:1,transform:'translateY(0)'}],{duration:440,delay})}
// Never conceal content before it becomes visible; no hidden state if JS fails.
if('IntersectionObserver'in window){const targets=[...document.querySelectorAll('.deck-heading,.gallery-toolbar,.uai-section-title,.uai-timeline article,.uai-skill-grid article,.uai-photo-grid figure,.uai-metric-grid article,.case-section>h2,.case-section>.eyebrow')];const io=new IntersectionObserver(entries=>{let i=0;for(const item of entries)if(item.isIntersecting){io.unobserve(item.target);if(!item.target.closest('dialog')&&item.boundingClientRect.top>=0)reveal(item.target,Math.min(i++*35,70))}},{threshold:.12});targets.forEach(el=>io.observe(el));}
const hero=document.querySelector('.uai-page-hero h1,.casehero h1');if(hero)reveal(hero);
const menu=document.querySelector('.uai-menu');if(menu)new MutationObserver(()=>{if(menu.classList.contains('open'))animate(menu,[{opacity:.65,transform:'translateY(-6px)'},{opacity:1,transform:'translateY(0)'}],{duration:220})}).observe(menu,{attributes:true,attributeFilter:['class']});
const metadata=document.querySelector('#deck-title');if(metadata)new MutationObserver(()=>{const meta=metadata.closest('.deck-meta');if(meta&&!meta.closest('[hidden]'))animate(meta,[{opacity:.65,transform:'translateY(4px)'},{opacity:1,transform:'translateY(0)'}],{duration:180})}).observe(metadata,{childList:true});
const stage=document.querySelector('#brief-stage');if(stage)new MutationObserver(()=>{const h=stage.querySelector('h2');if(h)reveal(h)}).observe(stage,{childList:true});
const archive=document.querySelector('#archive-list');if(archive)new MutationObserver(()=>{if(!archive.hidden)animate(archive,[{opacity:.72},{opacity:1}],{duration:180})}).observe(archive,{attributes:true,attributeFilter:['hidden']});
function reset(){if(!enabled())for(const a of animations)a.cancel()}
reduce.addEventListener('change',reset);new MutationObserver(reset).observe(root,{attributes:true,attributeFilter:['data-motion']});
// Skip navigation snapshots when a visitor manually pauses motion.
addEventListener('pageswap',e=>{if(!enabled())e.viewTransition?.skipTransition()});addEventListener('pagereveal',e=>{if(!enabled())e.viewTransition?.skipTransition()});
})();
