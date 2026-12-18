"""Add a 3D 'proposed layout' layer to the C1 Void viewer (devices schematic, off by default).
1) build_layout.py records rooms/tools and writes layout3d.json (SVG write skipped when LAYOUT_JSON_ONLY=1)
2) gen.py reads layout3d.json into the viewer data; paths are made project-relative
3) tpl.html gets three off-by-default layers"""
import re
B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\_build" + "\\"

# ---------------- build_layout.py
s = open(B + "build_layout.py", encoding="utf-8").read()
def rep(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, 1)
if "REC = dict" not in s:
    rep("L = {}  # layer id -> list of svg strings", "REC = dict(rooms=[], tools=[])\nL = {}  # layer id -> list of svg strings")
    rep("def tool(layer, name, s0, t0, w, d, color, clr=0.0, reserve=False, size=2.1, sub=None):\n",
        "def tool(layer, name, s0, t0, w, d, color, clr=0.0, reserve=False, size=2.1, sub=None):\n    REC['tools'].append(dict(layer=layer, n=name.replace('|', ' '), s0=s0, t0=t0, w=w, d=d, color=color, reserve=reserve))\n")
    rep("    check_in(name, s0, t0, s1, t1)\n    rect(layer, s0, t0, s1, t1, fill=fill, fo=fo, stroke=stroke, sw=sw, dash=dash)",
        "    check_in(name, s0, t0, s1, t1)\n    REC['rooms'].append(dict(layer=layer, n=name.replace('|', ' '), s0=s0, t0=t0, s1=s1, t1=t1, fill=fill, label=label))\n    rect(layer, s0, t0, s1, t1, fill=fill, fo=fo, stroke=stroke, sw=sw, dash=dash)")
    rep("# ---------------- assemble", '''# ---------------- 3D data for the viewer
import json as _json, os as _os
def _h(n):
    n = n.upper()
    for k, v in [("KRIOS", 3.5), ("SPECTRA", 3.2), ("TALOS", 2.6), ("SCIOS", 2.2), ("APREO", 2.2), ("E-BEAM", 2.1), ("FUME", 2.4), ("PVD", 2.0),
                 ("ALD", 1.8), ("RIE", 1.8), ("LASER", 1.6), ("MASK", 1.7), ("NANO", 1.8), ("MICROSCOPE", 1.6), ("SPIN", 0.95), ("DEVELOP", 0.95), ("WET", 0.95)]:
        if k in n: return v
    return 1.3
LAY = dict(A=list(A), ANG=ANG, wallH=3.0,
           rooms=[r for r in REC["rooms"]] + [
               dict(layer="l25", n="SOUTH CORRIDOR", s0=SP1, t0=10.7, s1=21.4, t1=12.0, fill="#94a3b8", label=True),
               dict(layer="l25", n="GREY CORRIDOR / TOOL CHASE", s0=GC[0], t0=GC[1], s1=GC[2], t1=GC[3], fill="#9ca3af", label=True),
               dict(layer="l22", n="FUTURE EQUIPMENT CLUSTER", s0=FC[0], t0=FC[1], s1=FC[2], t1=FC[3], fill="#f59e0b", label=True)],
           tools=[dict(t, h=_h(t["n"])) for t in REC["tools"]],
           exits=[dict(n="F1", s0=0.3, s1=1.3), dict(n="F2", s0=SPM - .6, s1=SPM + .6), dict(n="F3", s0=30.4, s1=31.4)],
           showers=[dict(n="SS1", s=30.95, t=5.28), dict(n="SS2", s=SP0 + 0.35, t=7.0)],
           eyewash=[dict(n="EW1", s=30.5, t=4.45), dict(n="EW2", s=SP0 + 0.35, t=7.8), dict(n="EW3", s=26.7, t=4.85), dict(n="EW4", s=SH0 + 0.4, t=5.4), dict(n="EW5", s=SH0 + 0.4, t=7.2)])
_json.dump(LAY, open(_os.path.join(r"C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/_build", "layout3d.json"), "w"), indent=1)
print("3D layout json:", len(LAY["rooms"]), "rooms", len(LAY["tools"]), "tools")
if _os.environ.get("LAYOUT_JSON_ONLY"): raise SystemExit(0)

# ---------------- assemble''')
    open(B + "build_layout.py", "w", encoding="utf-8").write(s)

# ---------------- gen.py
g = open(B + "gen.py", encoding="utf-8").read()
g = re.sub(r"^S = r'[^']*'", "S = r'C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/_build/'", g, count=1, flags=re.M)
if "'lay'" not in g:
    g = g.replace("data = json.dumps({'xr': XR,", "LAYJ = json.load(open(S + 'layout3d.json', encoding='utf-8'))\ndata = json.dumps({'lay': LAYJ, 'xr': XR,", 1)
open(B + "gen.py", "w", encoding="utf-8").write(g)

# ---------------- tpl.html
t = open(B + "tpl.html", encoding="utf-8").read()
if "cb-pr" not in t:
    anchor = ' <div id="info"></div>'
    assert anchor in t
    t = t.replace(anchor, ''' <h2 style="margin-top:10px">Proposed layout (schematic, off by default)</h2>
 <label><input type="checkbox" id="cb-pr"> Rooms + partition walls (EM + cleanroom)</label>
 <label><input type="checkbox" id="cb-pd"> Devices (schematic)</label>
 <label><input type="checkbox" id="cb-ps"> Exits, showers, eyewash</label>
''' + anchor, 1)
    t = t.replace(".lbl.w{background:#2563eb}", ".lbl.pr{background:rgba(255,255,255,.9);color:#0f172a;border:1px solid #cbd5e1;font-size:11px;text-align:center;line-height:1.25}.lbl.pd{background:#fff;color:#1e293b;border:1px solid #94a3b8;font-size:10px}.lbl.w{background:#2563eb}", 1)
    js = r'''// ---- proposed EM + cleanroom layout (schematic), switched off by default
var LY=D.lay,gPR=new T.Group(),gPD=new T.Group(),gPS=new T.Group();sc.add(gPR);sc.add(gPD);sc.add(gPS);gPR.visible=gPD.visible=gPS.visible=false;
var LA=LY.ANG*Math.PI/180,lux=Math.cos(LA),luy=Math.sin(LA);
function XY(s,t){return [LY.A[0]+s*lux+t*luy,LY.A[1]+s*luy-t*lux]}
function PB(g,s0,t0,s1,t1,h,y0,col,op,edge){var c=XY((s0+s1)/2,(t0+t1)/2),m=new T.Mesh(new T.BoxGeometry(Math.abs(s1-s0),h,Math.abs(t1-t0)),new T.MeshStandardMaterial({color:col,transparent:op<1,opacity:op,roughness:.8,depthWrite:op>=1}));
 m.position.set(c[0],y0+h/2,-c[1]);m.rotation.y=LA;g.add(m);if(edge){var e=new T.LineSegments(new T.EdgesGeometry(m.geometry),new T.LineBasicMaterial({color:edge}));e.position.copy(m.position);e.rotation.copy(m.rotation);g.add(e)}return m}
function hx(c){return parseInt(c.replace('#',''),16)}
LY.rooms.forEach(function(r){var col=hx(r.fill),wt=0.12,H=LY.wallH;
 PB(gPR,r.s0,r.t0,r.s1,r.t1,0.04,0.02,col,0.5,null);
 [[r.s0,r.t0-wt/2,r.s1,r.t0+wt/2],[r.s0,r.t1-wt/2,r.s1,r.t1+wt/2],[r.s0-wt/2,r.t0,r.s0+wt/2,r.t1],[r.s1-wt/2,r.t0,r.s1+wt/2,r.t1]].forEach(function(w){PB(gPR,w[0],w[1],w[2],w[3],H,0,0xcbd5e1,0.28,0x64748b)});
 if(r.label!==false){var c=XY((r.s0+r.s1)/2,(r.t0+r.t1)/2);lab(r.n+'<br>'+((r.s1-r.s0)*(r.t1-r.t0)).toFixed(1)+' m&sup2;',new T.Vector3(c[0],H+0.3,-c[1]),'pr',gPR)}});
LY.tools.forEach(function(d){var col=hx(d.color);PB(gPD,d.s0,d.t0,d.s0+d.w,d.t0+d.d,d.h,0.02,col,d.reserve?0.4:0.92,0x1f2937);
 var c=XY(d.s0+d.w/2,d.t0+d.d/2);lab(d.n,new T.Vector3(c[0],d.h+0.35,-c[1]),'pd',gPD)});
LY.exits.forEach(function(e){PB(gPS,e.s0,-0.18,e.s1,0.18,2.1,0,0x16a34a,0.85,0x14532d);var c=XY((e.s0+e.s1)/2,-0.3);lab(e.n+' EXIT',new T.Vector3(c[0],2.5,-c[1]),'ok',gPS)});
LY.showers.forEach(function(s){var c=XY(s.s,s.t),m=new T.Mesh(new T.CylinderGeometry(.5,.5,2.3,20),new T.MeshStandardMaterial({color:0x22c55e,transparent:true,opacity:.35}));m.position.set(c[0],1.15,-c[1]);gPS.add(m);lab(s.n,new T.Vector3(c[0],2.6,-c[1]),'ok',gPS)});
LY.eyewash.forEach(function(s){var c=XY(s.s,s.t),m=new T.Mesh(new T.CylinderGeometry(.18,.18,.9,12),new T.MeshStandardMaterial({color:0x3b82f6}));m.position.set(c[0],.45,-c[1]);gPS.add(m);lab(s.n,new T.Vector3(c[0],1.2,-c[1]),'ok',gPS)});
document.getElementById('cb-pr').onchange=function(e){gPR.visible=e.target.checked};document.getElementById('cb-pd').onchange=function(e){gPD.visible=e.target.checked};document.getElementById('cb-ps').onchange=function(e){gPS.visible=e.target.checked};
'''
    js = js.replace('lab(', 'labg(')
    js = "function labg(t,v,c,g){var l=lab(t,v,c);l.g=g;return l}\n" + js
    t = t.replace("d.textContent=t;LB.appendChild(d)", "d.innerHTML=t;LB.appendChild(d)", 1)
    # insert after the lab() function definition: find the end of lab function line
    i = t.index("function lab(")
    j = t.index("\n", i)
    t = t[:j + 1] + js + t[j + 1:]
open(B + "tpl.html", "w", encoding="utf-8").write(t)
print("patched")
