// Main page as a slide show: side panel with the sections, the selected 3D view / plan / transition shown in the stage.
// Writes index.html (slide show). The earlier card page is written by mkindex.mjs as contents.html.
import { writeFileSync } from "node:fs";
const D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/";
const SECTIONS = [
  { t: "C1 Void \u00b7 Level 00", items: [
    { n: "3D view", u: "C1_Void_380m2.html" },
    { n: "Plan svg", u: "plan.html", svg: "C1_Void_380m2_layers_EM_cleanroom.svg" } ] },
  { t: "Micro-fabrication CTP \u00b7 ERB C1 First Floor", items: [
    { n: "3D view", u: "microfab/MicroFab_CTP_3D.html" },
    { n: "Plan svg", u: "microfab/MicroFab_CTP_plan.html", svg: "microfab/MicroFab_CTP_layers.svg" } ] },
  { t: "EM Mat & Microscopy \u00b7 ERB C1 B2", items: [
    { n: "3D view", u: "em-b2/EM_B2_RM201_202_3D.html" },
    { n: "Plan svg", u: "em-b2/EM_B2_RM201_202_plan.html", svg: "em-b2/EM_B2_RM201_202_layers.svg" } ] },
  { t: "Transition to C1 Void \u00b7 Level 00", items: [
    { n: "Micro-fabrication", u: "transition/MicroFab_to_C1Void.html", auto: true },
    { n: "EM", u: "transition/EM_to_C1Void.html", auto: true } ] },
  { t: "More", more: true, items: [
    { n: "Kinesis: modular halls", u: "kinesis/modular_halls.html" },
    { n: "Kinesis: Water Tanks pitch", u: "kinesis/KINESIS_Water_Tanks_pitch.html" },
    { n: "C1 Void: 3D without benches", u: "C1_Void_380m2_empty.html" },
    { n: "Overview (cards)", u: "contents.html" } ] },
];
const css = `:root{--ink:#161a22;--ink2:#4b5363;--line:#e3e6eb;--accent:#57068c;--soft:#f1e8fa}
*{box-sizing:border-box}html,body{margin:0;height:100%;overflow:hidden;font:14px/1.5 "Segoe UI",Inter,system-ui,sans-serif;color:var(--ink);background:#f5f6f8}
#top{position:fixed;left:0;right:0;top:0;height:54px;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px;padding:0 14px;z-index:5}
#top b{font-size:15px}#top small{display:block;color:#7a8292;font-size:12px;line-height:1.1}#top .sp{flex:1}
.btn{border:1px solid #d4d8df;background:#fff;border-radius:8px;padding:6px 12px;font:600 12.5px "Segoe UI",sans-serif;color:var(--ink2);cursor:pointer;text-decoration:none;white-space:nowrap}
.btn:hover{background:var(--soft)}.btn[aria-pressed=true],.btn.p{background:var(--accent);border-color:var(--accent);color:#fff}
#side{position:fixed;left:0;top:54px;bottom:0;width:300px;background:#fff;border-right:1px solid var(--line);overflow:auto;padding:12px;transition:transform .25s;z-index:4}
body.hide #side{transform:translateX(-100%)}#stage{position:fixed;left:300px;right:0;top:54px;bottom:0;transition:left .25s;background:#e7eaee}body.hide #stage{left:0}
#stage iframe{position:absolute;inset:0;width:100%;height:100%;border:0;background:#fff;display:none}#stage iframe.on{display:block}
#side h2{margin:14px 0 6px;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:#7a8292;cursor:pointer;display:flex;justify-content:space-between}#side h2:first-child{margin-top:0}
#side h2:after{content:"\\25BE";font-size:12px}#side .sec.closed h2:after{content:"\\25B8"}#side .sec.closed .its{display:none}
#side button.it{display:flex;width:100%;text-align:left;margin:0 0 4px;padding:8px 11px;border:1px solid #d4d8df;background:#fff;border-radius:8px;font:600 13px "Segoe UI",sans-serif;color:var(--ink2);cursor:pointer;gap:8px;align-items:center}
#side button.it:hover{background:var(--soft)}#side button.it.on{background:var(--accent);border-color:var(--accent);color:#fff}
#side button.it i{font-style:normal;opacity:.6;font-size:11px;margin-left:auto}
#side .note{margin-top:16px;font-size:11.5px;color:#7a8292;line-height:1.4}
#bar{position:fixed;left:300px;right:0;top:54px;height:3px;background:transparent;z-index:3;transition:left .25s}body.hide #bar{left:0}#bar i{display:block;height:100%;width:0;background:var(--accent)}
@media(max-width:800px){#side{width:240px}#stage,#bar{left:240px}}`;
const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CTP space plans: slide show</title><style>${css}</style></head><body>
<div id="top"><button class="btn" id="tg" title="Show or hide the side panel">&#9776; Sections</button><div><b>CTP space plans</b><small id="cur">NYU Abu Dhabi &middot; Core Technology Platforms</small></div><span class="sp"></span>
<button class="btn" id="pv">&larr; Previous</button><button class="btn" id="nx">Next &rarr;</button><button class="btn p" id="pl" aria-pressed="false">&#9654; Play</button>
<a class="btn" id="dl" style="display:none" download>Download SVG</a><a class="btn" id="nt" target="_blank">Open in new tab</a><button class="btn" id="fs">Full screen</button></div>
<aside id="side"></aside><div id="bar"><i id="barf"></i></div><div id="stage"></div>
<script>
(function(){
var S=${JSON.stringify(SECTIONS)},flat=[],cur=-1,playing=false,timer=0,raf=0,t0=0,DUR=14000;
var side=document.getElementById('side'),stage=document.getElementById('stage');
S.forEach(function(s,si){var sec=document.createElement('div');sec.className='sec'+(s.more?' closed':'');var h=document.createElement('h2');h.textContent=s.t;h.onclick=function(){sec.classList.toggle('closed')};sec.appendChild(h);
 var w=document.createElement('div');w.className='its';s.items.forEach(function(it){it.sec=s.t;it.more=!!s.more;it.i=flat.length;flat.push(it);var b=document.createElement('button');b.className='it';b.innerHTML=it.n;b.onclick=function(){stopPlay();show(it.i)};it.btn=b;w.appendChild(b)});sec.appendChild(w);it_sec(sec,s);side.appendChild(sec)});
function it_sec(sec,s){s.el=sec}
var n=document.createElement('div');n.className='note';n.innerHTML='Click a section to fold it. Play steps through the 3D views, plans and transitions (not the More section); each transition plays to the end before the next slide. All layouts are schematic, not surveyed, not for construction.';side.appendChild(n);
function show(i){i=(i+flat.length)%flat.length;var it=flat[i];cur=i;
 flat.forEach(function(x){x.btn.classList.toggle('on',x===it)});S.forEach(function(s){if(s.items.indexOf(it)>=0)s.el.classList.remove('closed')});
 [].forEach.call(stage.children,function(f){f.classList.remove('on')});
 if(!it.f){var f=document.createElement('iframe');f.src=it.u;f.setAttribute('allowfullscreen','');f.title=it.sec+' - '+it.n;f.addEventListener('load',function(){it.loaded=true});stage.appendChild(f);it.f=f}it.f.classList.add('on');
 document.getElementById('cur').textContent=it.sec+'  \\u00b7  '+it.n;
 var dl=document.getElementById('dl');if(it.svg){dl.style.display='';dl.href=it.svg}else dl.style.display='none';document.getElementById('nt').href=it.u;
 history.replaceState(null,'','#'+(i+1));if(playing)restart();else if(it.auto&&false){}}
function nextPlay(){var i=cur+1,g=0;while(g++<flat.length&&(flat[i%flat.length].more))i++;return i%flat.length}
function sendTo(it,msg){try{it.f.contentWindow.postMessage(msg,'*')}catch(e){}}
function runAuto(it){var go=function(){setTimeout(function(){if(playing&&flat[cur]===it)sendTo(it,{ctp:'play'})},700)};if(it.loaded)go();else it.f.addEventListener('load',go,{once:true});timer=setTimeout(function(){if(playing&&flat[cur]===it)show(nextPlay())},90000)}
addEventListener('message',function(e){var m=e.data||{},it=flat[cur];if(!m.ctp||!it||!it.f||e.source!==it.f.contentWindow)return;if(m.ctp==='phase'&&playing)document.getElementById('barf').style.width=(m.p/m.n*100)+'%';else if(m.ctp==='done'&&playing){clearTimeout(timer);timer=setTimeout(function(){if(playing&&flat[cur]===it)show(nextPlay())},2500)}});
function restart(){cancelAnimationFrame(raf);clearTimeout(timer);var it0=flat[cur];if(it0.auto){document.getElementById('barf').style.width='0';runAuto(it0);return}t0=performance.now();timer=setTimeout(function(){show(nextPlay())},DUR);(function bar(t){var u=Math.min(1,(t-t0)/DUR);document.getElementById('barf').style.width=(u*100)+'%';if(playing&&u<1)raf=requestAnimationFrame(bar)})(t0)}
function stopPlay(){playing=false;clearTimeout(timer);if(cur>=0&&flat[cur].auto&&flat[cur].f)sendTo(flat[cur],{ctp:'stop'});cancelAnimationFrame(raf);document.getElementById('barf').style.width='0';var b=document.getElementById('pl');b.setAttribute('aria-pressed','false');b.innerHTML='&#9654; Play'}
document.getElementById('pl').onclick=function(){if(playing){stopPlay();return}playing=true;this.setAttribute('aria-pressed','true');this.innerHTML='&#10074;&#10074; Pause';restart()};
document.getElementById('nx').onclick=function(){show(cur+1)};document.getElementById('pv').onclick=function(){show(cur-1)};
document.getElementById('tg').onclick=function(){document.body.classList.toggle('hide')};
document.getElementById('fs').onclick=function(){var e=document.documentElement;if(document.fullscreenElement)document.exitFullscreen();else if(e.requestFullscreen)e.requestFullscreen()};
addEventListener('keydown',function(e){if(e.key==='ArrowRight'||e.key==='PageDown')show(cur+1);else if(e.key==='ArrowLeft'||e.key==='PageUp')show(cur-1);else if(e.key==='p')document.getElementById('pl').click();else if(e.key==='s')document.getElementById('tg').click()});
var h=parseInt((location.hash||'#1').slice(1),10);show(isNaN(h)||h<1||h>flat.length?0:h-1);
window.SL={show:show,flat:flat};
})();
</script></body></html>`;
writeFileSync(D + "index.html", html, "utf8");
console.log("slides index", html.length);
