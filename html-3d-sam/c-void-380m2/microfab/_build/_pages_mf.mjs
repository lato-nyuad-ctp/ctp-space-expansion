import { readFileSync, writeFileSync } from "node:fs";
const D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/microfab/";
let svg = readFileSync(D + "MicroFab_CTP_layers.svg", "utf8").replace(/^<\?xml[^>]*\?>\s*/, "");
svg = svg.replace(/<svg(\s)/, '<svg id="plan"$1').replace(/\swidth="[\d.]+mm"/, "").replace(/\sheight="[\d.]+mm"/, "");
const css = `:root{--ink:#161a22;--ink2:#4b5363;--line:#e3e6eb;--accent:#57068c;--soft:#f1e8fa}
*{box-sizing:border-box}html,body{margin:0;height:100%;overflow:hidden;font:14px/1.5 "Segoe UI",Inter,system-ui,sans-serif;color:var(--ink);background:#f5f6f8}
a{color:var(--accent)}header{display:flex;align-items:center;gap:10px;padding:10px 16px;background:#fff;border-bottom:1px solid var(--line);flex-wrap:wrap}
header b{font-size:15px}header small{display:block;color:#7a8292;font-size:12px}header .sp{flex:1}
.btn{border:1px solid #d4d8df;background:#fff;border-radius:8px;padding:6px 11px;font:600 12.5px inherit;color:var(--ink2);text-decoration:none;cursor:pointer;white-space:nowrap}
.btn:hover{background:var(--soft)}.btn[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:#fff}`;
const plan = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Micro-fabrication CTP, ERB C1 First Floor - layered plan</title><style>${css}
#wrap{display:grid;grid-template-columns:1fr 290px;height:calc(100% - 56px)}
#stage{background:#fff;overflow:hidden;position:relative;cursor:grab;touch-action:none;user-select:none}#stage svg{width:100%;height:100%;display:block}
#stage.measure{cursor:crosshair}#stage.rotating{cursor:alias}
#hud{position:absolute;left:12px;bottom:12px;display:flex;gap:10px;align-items:flex-end;pointer-events:none}
#compass{width:54px;height:54px;border-radius:50%;background:rgba(255,255,255,.92);border:1px solid var(--line);box-shadow:0 2px 8px rgba(16,24,40,.12);position:relative}
#compass i{position:absolute;left:50%;top:50%;width:0;height:0;transform-origin:50% 50%}
#needle{position:absolute;left:50%;top:50%;width:2px;height:40px;margin:-20px 0 0 -1px;background:linear-gradient(#c2410c 50%,#9aa1ad 50%);border-radius:2px;transform-origin:50% 50%}
#compass b{position:absolute;left:0;right:0;top:3px;text-align:center;font-size:10px;color:#c2410c}
#read{background:rgba(22,26,34,.82);color:#fff;border-radius:8px;padding:5px 10px;font:600 12px "Segoe UI",sans-serif;white-space:nowrap}
#hint{position:absolute;right:12px;bottom:12px;background:rgba(22,26,34,.78);color:#fff;border-radius:99px;padding:5px 12px;font-size:12px;pointer-events:none;transition:opacity .6s}
aside{background:#fff;border-left:1px solid var(--line);padding:12px;overflow:auto}
aside h2{margin:14px 0 6px;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:#7a8292}aside h2:first-child{margin-top:0}
aside label{display:flex;gap:7px;align-items:center;margin:4px 0;color:var(--ink2);font-size:13px}aside input[type=checkbox]{accent-color:var(--accent)}
aside input[type=range]{width:100%;accent-color:var(--accent)}.row{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}aside p{font-size:12px;color:var(--ink2);margin:8px 0 0}
@media(max-width:800px){#wrap{grid-template-columns:1fr;grid-template-rows:1fr auto}aside{border-left:0;border-top:1px solid var(--line);max-height:42%}}
</style></head><body>
<header><div><b>Micro-fabrication CTP &middot; ERB C1 First Floor &middot; layered plan</b><small>Cleanroom layout (schematic) &middot; 10.53 x 9.10 m &middot; from ERBC1FFSec2-MF.pdf and MicroFab_Cleanroom layout.pdf</small></div><span class="sp"></span>
<a class="btn" href="../index.html">&larr; Main page</a><a class="btn" href="MicroFab_CTP_3D.html">3D viewer</a><a class="btn" href="MicroFab_CTP_layers.svg" download>Download SVG (Inkscape layers)</a></header>
<div id="wrap"><div id="stage">${svg}
<div id="hud"><div id="compass" title="North (sheet up). Click to reset rotation"><b>N</b><div id="needle"></div></div><div id="read"></div></div>
<div id="hint">Drag: pan &middot; wheel: zoom &middot; right-drag or Shift-drag: rotate</div></div>
<aside><h2>Layers</h2><div class="row"><button class="btn" id="all">All on</button><button class="btn" id="none">All off</button></div><div id="layers"></div>
<h2>Rotate</h2><input type="range" id="rot" min="-180" max="180" step="0.5" value="0"><div class="row">
<button class="btn" data-r="-15">&#8630; 15&deg;</button><button class="btn" data-r="15">15&deg; &#8631;</button><button class="btn" id="north">North up</button><button class="btn" id="wall">Rotate 90&deg;</button></div>
<label><input type="checkbox" id="upright" checked> Keep labels upright</label>
<h2>Zoom</h2><div class="row"><button class="btn" id="zin">+</button><button class="btn" id="zout">&minus;</button><button class="btn" id="fit">Fit</button></div>
<h2>Measure</h2><div class="row"><button class="btn" id="meas" aria-pressed="false">Measure distance</button><button class="btn" id="clear">Clear</button></div>
<p>Click two points on the plan to read the distance in metres. Keys: + / - zoom, [ ] rotate, 0 reset, arrows pan.</p>
<p>Scale: 1 m = 10 units (1:100 at mm), taken from the vector sheet (150.4 mm per PDF point). The room layout is schematic: tool footprints and clearances are placeholders to verify with vendors. Not surveyed.</p></aside></div>
<script>
(function(){
var NS='http://www.inkscape.org/namespaces/inkscape',SV='http://www.w3.org/2000/svg';
var svg=document.getElementById('plan'),stage=document.getElementById('stage');
svg.setAttribute('preserveAspectRatio','xMidYMid meet');
var home=[-22,-32,165,175],vb=home.slice(),angle=0,upright=true;
// everything drawn goes in one rotating group; the white page background stays put
var rot=document.createElementNS(SV,'g');rot.id='rotg';
var layers=[].filter.call(svg.children,function(n){return n.getAttribute&&n.getAttribute('inkscape:groupmode')==='layer'});
layers[0].parentNode.insertBefore(rot,layers[0]);layers.forEach(function(g){rot.appendChild(g)});
var overlay=document.createElementNS(SV,'g');overlay.id='measure';rot.appendChild(overlay);
var texts=[].slice.call(rot.querySelectorAll('text')).map(function(t){return {el:t,x:+t.getAttribute('x'),y:+t.getAttribute('y'),own:t.getAttribute('transform')||''}});
function rad(d){return d*Math.PI/180}
function rotPt(x,y,a){var c=Math.cos(rad(a)),s=Math.sin(rad(a));return [x*c-y*s,x*s+y*c]}
function render(){
 svg.setAttribute('viewBox',vb.join(' '));rot.setAttribute('transform','rotate('+angle+')');
 texts.forEach(function(t){if(upright)t.el.setAttribute('transform',(t.own?t.own+' ':'')+'rotate('+(-angle)+' '+t.x+' '+t.y+')');else if(t.own)t.el.setAttribute('transform',t.own);else t.el.removeAttribute('transform')});
 overlay.querySelectorAll('text').forEach(function(t){t.setAttribute('transform','rotate('+(-angle)+' '+t.getAttribute('x')+' '+t.getAttribute('y')+')')});
 var k=vb[2]/home[2];document.getElementById('needle').style.transform='rotate('+angle+'deg)';
 document.getElementById('rot').value=((angle+540)%360)-180;
 readout();
}
var cursor=null;
function readout(txt){var k=Math.round(home[2]/vb[2]*100);document.getElementById('read').textContent=(txt||(cursor?'x '+cursor[0].toFixed(1)+' m  y '+cursor[1].toFixed(1)+' m  \\u00b7 ':''))+'zoom '+k+'%  \\u00b7  rotation '+(((angle+540)%360)-180).toFixed(1)+'\\u00b0'}
function viewCentre(){return [vb[0]+vb[2]/2,vb[1]+vb[3]/2]}
function setAngle(a){var c=viewCentre(),m=rotPt(c[0],c[1],-angle);angle=a;var n=rotPt(m[0],m[1],angle);vb[0]+=n[0]-c[0];vb[1]+=n[1]-c[1];render()}
function scale(){var r=svg.getBoundingClientRect(),s=Math.min(r.width/vb[2],r.height/vb[3]);return {r:r,s:s,ox:r.left+(r.width-vb[2]*s)/2,oy:r.top+(r.height-vb[3]*s)/2}}
function toRoot(cx,cy){var q=scale();return [vb[0]+(cx-q.ox)/q.s,vb[1]+(cy-q.oy)/q.s]}
function zoomAt(f,cx,cy){var q=scale(),p=toRoot(cx,cy),w=vb[2]/f,h=vb[3]/f;if(w<20||w>1500)return;vb=[p[0]-(cx-q.ox)/(q.s*f),p[1]-(cy-q.oy)/(q.s*f),w,h];render()}
function zoomCentre(f){var r=stage.getBoundingClientRect();zoomAt(f,r.left+r.width/2,r.top+r.height/2)}
// animation
var anim=0;function tween(to,ms){cancelAnimationFrame(anim);var from={a:angle,v:vb.slice()},t0=performance.now();
 (function f(t){var u=Math.min(1,(t-t0)/ms),e=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
  var c=viewCentre(),m=rotPt(c[0],c[1],-angle);
  if(to.a!==undefined){angle=from.a+(to.a-from.a)*e}
  if(to.v){vb=from.v.map(function(x,i){return x+(to.v[i]-x)*e})}
  render();if(u<1)anim=requestAnimationFrame(f)})(t0)}
function shortest(target){var d=((target-angle+540)%360)-180;return angle+d}
// layers
var L=document.getElementById('layers');
layers.forEach(function(g){var l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.checked=g.style.display!=='none';
 c.onchange=function(){g.style.display=c.checked?'':'none'};l.appendChild(c);l.appendChild(document.createTextNode(g.getAttribute('inkscape:label')||g.id));L.appendChild(l)});
function allLayers(v){L.querySelectorAll('input').forEach(function(c){c.checked=v;c.onchange()})}
document.getElementById('all').onclick=function(){allLayers(true)};document.getElementById('none').onclick=function(){allLayers(false)};
// controls
document.getElementById('rot').oninput=function(e){cancelAnimationFrame(anim);setAngle(+e.target.value)};
document.querySelectorAll('[data-r]').forEach(function(b){b.onclick=function(){tween({a:shortest(angle+ +b.dataset.r)},250)}});
document.getElementById('north').onclick=document.getElementById('compass').onclick=function(){tween({a:shortest(0)},450)};
document.getElementById('wall').onclick=function(){tween({a:shortest(90)},450)};
document.getElementById('upright').onchange=function(e){upright=e.target.checked;render()};
document.getElementById('zin').onclick=function(){zoomCentre(1.4)};document.getElementById('zout').onclick=function(){zoomCentre(1/1.4)};
document.getElementById('fit').onclick=function(){tween({a:shortest(0),v:home.slice()},450)};
// pointer: left drag pans, right/shift drag rotates, two fingers pinch/twist
var ptrs={},mode=null,start=null,measuring=false,mpts=[];
function pc(){var r=stage.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}
stage.addEventListener('contextmenu',function(e){e.preventDefault()});
stage.addEventListener('wheel',function(e){e.preventDefault();cancelAnimationFrame(anim);if(e.ctrlKey||e.altKey){setAngle(angle+(e.deltaY>0?3:-3))}else zoomAt(Math.exp(-e.deltaY*0.0016),e.clientX,e.clientY)},{passive:false});
stage.addEventListener('pointerdown',function(e){cancelAnimationFrame(anim);stage.setPointerCapture(e.pointerId);ptrs[e.pointerId]=[e.clientX,e.clientY];
 var n=Object.keys(ptrs).length;
 if(n===2){var p=Object.values(ptrs);start={d:Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1]),a:Math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0]),ang:angle,w:vb[2]};mode='pinch'}
 else{var rotate=e.button===2||e.shiftKey;var c=pc();start={x:e.clientX,y:e.clientY,vb:vb.slice(),ang:angle,a0:Math.atan2(e.clientY-c[1],e.clientX-c[0]),moved:0,tap:[e.clientX,e.clientY]};mode=rotate?'rotate':'pan';stage.classList.toggle('rotating',rotate)}
 document.getElementById('hint').style.opacity=0});
stage.addEventListener('pointermove',function(e){
 var q=scale(),r=toRoot(e.clientX,e.clientY),m=rotPt(r[0],r[1],-angle);cursor=[m[0]/10,m[1]/10];
 if(!ptrs[e.pointerId]){if(measuring&&mpts.length===1)drawMeasure(m);readout();return}
 ptrs[e.pointerId]=[e.clientX,e.clientY];
 if(mode==='pan'){var dx=e.clientX-start.x,dy=e.clientY-start.y;start.moved=Math.max(start.moved,Math.hypot(dx,dy));vb=[start.vb[0]-dx/q.s,start.vb[1]-dy/q.s,start.vb[2],start.vb[3]];render()}
 else if(mode==='rotate'){var c=pc(),a=Math.atan2(e.clientY-c[1],e.clientX-c[0]);setAngle(start.ang+(a-start.a0)*180/Math.PI)}
 else if(mode==='pinch'){var p=Object.values(ptrs);if(p.length<2)return;var d=Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1]),a=Math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0]);
  var mx=(p[0][0]+p[1][0])/2,my=(p[0][1]+p[1][1])/2;zoomAt(d/start.d*start.w/vb[2],mx,my);start.d=d;start.w=vb[2];setAngle(start.ang+(a-start.a)*180/Math.PI)}
 else readout()});
function up(e){var tap=mode==='pan'&&start&&start.moved<4;delete ptrs[e.pointerId];if(Object.keys(ptrs).length<2&&mode==='pinch')mode=null;
 if(!Object.keys(ptrs).length){stage.classList.remove('rotating');if(tap&&measuring)addMeasure(e);mode=null}}
stage.addEventListener('pointerup',up);stage.addEventListener('pointercancel',up);
stage.addEventListener('dblclick',function(e){if(!measuring)zoomAt(1.8,e.clientX,e.clientY)});
// measure tool
function el(n,a){var e=document.createElementNS(SV,n);for(var k in a)e.setAttribute(k,a[k]);return e}
function drawMeasure(cur){overlay.textContent='';mpts.forEach(function(p){overlay.appendChild(el('circle',{cx:p[0],cy:p[1],r:1.4,fill:'#c2410c'}))});
 var b=mpts.length>1?mpts[1]:cur;if(mpts.length&&b){var a=mpts[0];overlay.appendChild(el('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:'#c2410c','stroke-width':0.9,'stroke-dasharray':'3 2'}));
  var d=Math.hypot(b[0]-a[0],b[1]-a[1])/10,t=el('text',{x:(a[0]+b[0])/2,y:(a[1]+b[1])/2-3,'font-size':6,'text-anchor':'middle',fill:'#c2410c','font-weight':700,'font-family':'Segoe UI,Arial,sans-serif',stroke:'#fff','stroke-width':1.6,'paint-order':'stroke'});t.textContent=d.toFixed(2)+' m';
  t.setAttribute('transform','rotate('+(-angle)+' '+t.getAttribute('x')+' '+t.getAttribute('y')+')');overlay.appendChild(t)}}
function addMeasure(e){var r=toRoot(e.clientX,e.clientY),m=rotPt(r[0],r[1],-angle);if(mpts.length>=2)mpts=[];mpts.push(m);drawMeasure(m)}
document.getElementById('meas').onclick=function(){measuring=!measuring;this.setAttribute('aria-pressed',measuring);stage.classList.toggle('measure',measuring);if(!measuring){mpts=[];overlay.textContent=''}};
document.getElementById('clear').onclick=function(){mpts=[];overlay.textContent=''};
addEventListener('keydown',function(e){var s=40/scale().s*0.5;
 if(e.key==='+'||e.key==='=')zoomCentre(1.3);else if(e.key==='-')zoomCentre(1/1.3);else if(e.key==='[')tween({a:shortest(angle-15)},200);else if(e.key===']')tween({a:shortest(angle+15)},200);
 else if(e.key==='0')document.getElementById('fit').click();else if(e.key==='ArrowLeft')vb[0]-=s;else if(e.key==='ArrowRight')vb[0]+=s;else if(e.key==='ArrowUp')vb[1]-=s;else if(e.key==='ArrowDown')vb[1]+=s;else return;
 e.preventDefault();render()});
addEventListener('resize',render);setTimeout(function(){document.getElementById('hint').style.opacity=0},9000);
render();window.__plan={setAngle:setAngle,tween:tween};
})();
</script></body></html>`;
writeFileSync(D + "MicroFab_CTP_plan.html", plan, "utf8");
console.log("microfab plan", plan.length);
