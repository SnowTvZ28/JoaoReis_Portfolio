/* Original synthesized UI sounds. No external assets, autoplay, music or hover sounds. */
(()=>{'use strict';
const button=document.querySelector('.sound-toggle'),status=document.querySelector('#sound-status');if(!button)return;
const Audio=window.AudioContext||window.webkitAudioContext,key='uai-sound-enabled';
const read=()=>{try{return sessionStorage.getItem(key)==='yes'}catch{return false}};
const store=v=>{try{sessionStorage.setItem(key,v?'yes':'no')}catch{}};
let enabled=!!Audio&&read(),context=null,master=null,epoch=0,lastSound=-Infinity,lastGesture=-Infinity;
const profiles={tick:[[640,480,.045,.032,'sine']],select:[[460,370,.062,.044,'triangle'],[740,560,.042,.018,'sine']],open:[[340,460,.09,.04,'sine'],[540,710,.075,.018,'sine']],close:[[510,330,.075,.034,'sine']],success:[[420,520,.10,.042,'sine'],[620,780,.10,.018,'sine']]};
function sync(message){button.setAttribute('aria-pressed',String(enabled));button.setAttribute('aria-label',enabled?'Desativar sons da interface':'Ativar sons da interface');button.title=enabled?'Som ligado — desativar':'Som desligado — ativar';if(status&&message)status.textContent=message}
function unavailable(){enabled=false;store(false);sync('Não foi possível ativar o som neste navegador.');button.disabled=!Audio}
async function unlock(){if(!enabled||!Audio)return false;try{if(!context){context=new Audio();master=context.createGain();master.gain.value=1;master.connect(context.destination)}if(context.state==='suspended'||context.state==='interrupted')await context.resume();return context.state==='running'}catch{return false}}
function play(type='tick',force=false){if(!enabled||!context||context.state!=='running'||document.hidden||(!force&&performance.now()-lastGesture>850)||performance.now()-lastSound<90)return;lastSound=performance.now();const now=context.currentTime;try{for(const [from,to,duration,level,wave] of profiles[type]||profiles.tick){const osc=context.createOscillator(),gain=context.createGain();osc.type=wave;osc.frequency.setValueAtTime(from,now);osc.frequency.exponentialRampToValueAtTime(to,now+duration);gain.gain.setValueAtTime(.0001,now);gain.gain.linearRampToValueAtTime(level,now+.006);gain.gain.exponentialRampToValueAtTime(.0001,now+duration);osc.connect(gain);gain.connect(master);osc.start(now);osc.stop(now+duration+.015);osc.onended=()=>{osc.disconnect();gain.disconnect()}}}catch{/* Audio must never interrupt UI. */}}
button.disabled=!Audio;sync();if(!Audio&&status)status.textContent='Áudio indisponível neste navegador.';
button.addEventListener('click',async e=>{if(!e.isTrusted)return;const current=++epoch;if(enabled){enabled=false;store(false);if(master)master.gain.setValueAtTime(0,context.currentTime);sync('Sons da interface desativados.');return}enabled=true;sync();const ok=await unlock();if(current!==epoch||!enabled)return;if(!ok){unavailable();return}master.gain.setValueAtTime(1,context.currentTime);store(true);sync('Sons da interface ativados.');play('select',true)});
function gesture(e){if(!e.isTrusted)return;lastGesture=performance.now();if(enabled&&e.target!==button&&!button.contains(e.target)&&(!context||context.state!=='running')&&['click','keydown'].includes(e.type))unlock().then(ok=>{if(ok&&enabled&&master)master.gain.setValueAtTime(1,context.currentTime)})}
for(const type of ['click','keydown','pointerup','wheel','change'])document.addEventListener(type,gesture,{capture:true,passive:true});
// Only intentional state changes; no sound while reading, scrolling normally, or hovering.
document.addEventListener('uai:sound',e=>play(e.detail?.type));
document.addEventListener('click',e=>{if(!e.isTrusted||button.contains(e.target))return;const t=e.target.closest('#theme,.uai-menu-toggle,[data-step],.uai-menu a,.uai-nav-cta,.uai-footer-links a,[data-color],#viewer-prev,#viewer-next,#prev,#next');if(t&&!t.disabled)play('tick')});
document.addEventListener('change',e=>{if(e.isTrusted&&e.target.matches('select,input[type=radio],input[type=checkbox]'))play('select')});
const dialogObserver=new MutationObserver(records=>{for(const r of records)if(r.target instanceof HTMLDialogElement)play(r.target.open?'open':'close')});dialogObserver.observe(document.body,{subtree:true,attributes:true,attributeFilter:['open']});
window.addEventListener('pagehide',()=>{if(context?.state==='running')context.suspend().catch(()=>{})});
})();
