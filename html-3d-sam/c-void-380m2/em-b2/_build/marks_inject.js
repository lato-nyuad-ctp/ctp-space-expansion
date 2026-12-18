// ---- mark furniture / devices (browser only; export as JSON)
var marking=false,marks=[],moveIdx=-1,ghostEl=null;
var TYPES={Desk:[1.8,0.6,0.75,'#64748b'],Monitor:[0.5,0.2,0.45,'#0f172a'],Chair:[0.5,0.5,0.9,'#475569'],Bench:[3,0.8,0.9,'#94a3b8'],Device:[1.5,1.5,1.5,'#f43f5e'],Cabinet:[1,0.5,1.8,'#a16207'],Door:[1,0.15,2.1,'#16a34a'],Other:[1,1,1,'#7c3aed']};
var marksG=el('g',{id:'marksg'});rot.appendChild(marksG);
var ghostG=el('g',{id:'ghostg','pointer-events':'none'});rot.appendChild(ghostG);
function mval(id){return document.getElementById(id).value}
function snap5(v){return Math.round(v*20)/20}
function msave(){try{localStorage.setItem('em201marks',JSON.stringify(marks))}catch(e){}}
function mload(){try{var s=localStorage.getItem('em201marks');if(s)marks=JSON.parse(s)}catch(e){marks=[]}}
function mjson(){return JSON.stringify({frame:'plan metres: origin = NW corner of RM 201 (x east, y south); x,y = top-left corner of the rectangle',marks:marks},null,1)}
function mdraw(){marksG.textContent='';
 marks.forEach(function(k,i){var c=(TYPES[k.t]||TYPES.Other)[3];
  marksG.appendChild(el('rect',{x:k.x*10,y:k.y*10,width:k.w*10,height:k.d*10,fill:c,'fill-opacity':0.3,stroke:c,'stroke-width':i===moveIdx?1.6:0.9,'stroke-dasharray':i===moveIdx?'2 1.5':'none'}));
  var t=el('text',{x:(k.x+k.w/2)*10,y:(k.y+k.d/2)*10,'font-size':3,'text-anchor':'middle',fill:c,'font-weight':700,'font-family':'Segoe UI,Arial,sans-serif',stroke:'#fff','stroke-width':0.9,'paint-order':'stroke'});
  t.textContent=(i+1)+' '+k.n;marksG.appendChild(t)});
 render()}
function mlist(){var L=document.getElementById('mlist');L.textContent='';
 marks.forEach(function(k,i){var r=document.createElement('div');r.className='row';r.style.alignItems='center';
  var s=document.createElement('span');s.style.cssText='flex:1;font-size:12px';s.textContent=(i+1)+'. '+k.n+' ('+k.t+') x '+k.x.toFixed(2)+' y '+k.y.toFixed(2)+' - '+k.w.toFixed(2)+' x '+k.d.toFixed(2)+' x h '+k.h.toFixed(2)+' m';r.appendChild(s);
  [['Move',function(){moveIdx=moveIdx===i?-1:i;if(moveIdx>=0&&!marking)document.getElementById('mmode').click();mdraw();mlist()}],
   ['Turn',function(){var w=k.w;k.w=k.d;k.d=w;mchange()}],
   ['x',function(){marks.splice(i,1);moveIdx=-1;mchange()}]].forEach(function(b){var e=document.createElement('button');e.className='btn';e.textContent=b[0];e.onclick=b[1];r.appendChild(e)});
  L.appendChild(r)});
 document.getElementById('mout').value=marks.length?mjson():''}
function mchange(){msave();mdraw();mlist()}
function mplace(cx,cy){
 if(moveIdx>=0){var k=marks[moveIdx];k.x=snap5(cx-k.w/2);k.y=snap5(cy-k.d/2);moveIdx=-1}
 else{var w=+mval('mw'),d=+mval('md'),h=+mval('mh');if(!(w>0&&d>0))return;var t=mval('mtype');marks.push({t:t,n:mval('mname')||t,x:snap5(cx-w/2),y:snap5(cy-d/2),w:w,d:d,h:h||1})}
 mchange()}
function addMark(e){var r=toRoot(e.clientX,e.clientY),m=rotPt(r[0],r[1],-angle);mplace(m[0]/10,m[1]/10)}
function ghost(m){ghostG.textContent='';if(!marking)return;var w,d;
 if(moveIdx>=0){w=marks[moveIdx].w;d=marks[moveIdx].d}else{w=+mval('mw');d=+mval('md')}
 if(!(w>0&&d>0))return;
 ghostG.appendChild(el('rect',{x:snap5(m[0]/10-w/2)*10,y:snap5(m[1]/10-d/2)*10,width:w*10,height:d*10,fill:'#c2410c','fill-opacity':0.15,stroke:'#c2410c','stroke-width':0.8,'stroke-dasharray':'2 1.5'}))}
document.getElementById('mtype').onchange=function(){var t=TYPES[mval('mtype')];document.getElementById('mw').value=t[0];document.getElementById('md').value=t[1];document.getElementById('mh').value=t[2]};
document.getElementById('mmode').onclick=function(){marking=!marking;if(marking&&measuring)document.getElementById('meas').click();
 this.setAttribute('aria-pressed',marking);this.textContent='Mark mode: '+(marking?'ON (click the plan)':'off');stage.classList.toggle('measure',marking||measuring);
 if(!marking){ghostG.textContent='';moveIdx=-1;mdraw();mlist()}};
document.getElementById('meas').addEventListener('click',function(){if(marking&&measuring)document.getElementById('mmode').click()});
document.getElementById('mclear').onclick=function(){if(marks.length&&confirm('Remove all marks?')){marks=[];moveIdx=-1;mchange()}};
document.getElementById('mcopy').onclick=function(){var ta=document.getElementById('mout');ta.value=mjson();ta.select();try{navigator.clipboard.writeText(ta.value)}catch(e){document.execCommand('copy')}};
document.getElementById('mdown').onclick=function(){var b=new Blob([mjson()],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='marks.json';document.body.appendChild(a);a.click();a.remove()};
mload();mdraw();mlist();
