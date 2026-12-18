B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build" + "\\"
s = open(B + "build_microfab.py", encoding="utf-8").read()

# ---- doors: no door gowning->corridor; drape/door gowning->area 2 at the end furthest from the surface profiler;
#      open doorway with heavy plastic wrap area 2->corridor at the end opposite the optical microscope;
#      corridor -> area 3 (etch & depo) is a heavy plastic drape only
i = s.index("DOORS = [")
j = s.index("# wall lines")
new_doors = '''DOORS = [
    dict(id="E0", n="Main entrance", p0=(0.65, H), p1=(1.55, H), sw=(0, -1), kind="exit", sub="entrance / exit"),
    dict(id="DP", n="Corridor to photolitho", p0=(4.2, 4.6), p1=(5.1, 4.6), sw=(0, -1), kind="door"),
    dict(id="EX7", n="Emergency exit (area 7)", p0=(5.1, 0.0), p1=(6.0, 0.0), sw=(0, -1), kind="emergency", sub="push-bar, exit only"),
    dict(id="DR", n="Gowning to area 2: door / heavy plastic drape", p0=(2.2, 6.15), p1=(2.2, 7.1), sw=(1, 0), kind="drape",
         lab=["door / heavy plastic", "drape (area 1 to 2)"], lo=(0.95, 0.0)),
    dict(id="DM", n="Area 2 to corridor: open doorway with heavy plastic wrap", p0=(2.45, 5.9), p1=(3.35, 5.9), sw=(0, 1), kind="drape",
         lab=["open doorway,", "heavy plastic wrap"], lo=(0.0, 0.7)),
    dict(id="D3", n="Corridor to area 3 (etch & deposition): heavy plastic drape, no door", p0=(6.15, 4.65), p1=(6.15, 5.55), sw=(1, 0), kind="drape",
         lab=["heavy plastic", "drape (no door)"], lo=(-0.95, 0.0)),
]
'''
s = s[:i] + new_doors + s[j:]
assert '["DG", "DM"]' in s
s = s.replace('(0, 5.9, 6.15, 5.9, ["DG", "DM"])', '(0, 5.9, 6.15, 5.9, ["DM"])')

# ---- SVG drape drawing, generic
a = '''    if d["kind"] == "drape":
        line("walls", [p0, p1], col, 1.0, dash="1.5 1.2")
        txt("walls", p0[0] + 1.0, (p0[1] + p1[1]) / 2, ["drape / 2nd door", "(area 1 to 2)"], 1.7, col)
        continue'''
b = '''    if d["kind"] == "drape":
        line("walls", [p0, p1], col, 1.2, dash="1.5 1.2")
        cu0, cv0 = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        for k_ in range(1, 6):  # strip curtain marks
            t_ = k_ / 6
            pu, pv = p0[0] + (p1[0] - p0[0]) * t_, p0[1] + (p1[1] - p0[1]) * t_
            line("walls", [(pu - 0.12 * (p0[1] == p1[1] and 0 or 1), pv - 0.12 * (p0[1] == p1[1] and 1 or 0)), (pu + 0.12 * (p0[1] == p1[1] and 0 or 1), pv + 0.12 * (p0[1] == p1[1] and 1 or 0))], col, 0.5)
        txt("walls", cu0 + d["lo"][0], cv0 + d["lo"][1], d["lab"], 1.6, col)
        continue'''
assert a in s
s = s.replace(a, b)

# ---- routes: metrology exits through the new doorway (west end); gowning to area 2 via the drape
a = '''    ("Metrology to exit 7", [(5.6, 7.4), (3.45, 6.6), (3.45, 5.9), (3.45, 5.1), (4.65, 5.1)]),'''
b = '''    ("Metrology to exit 7", [(5.6, 7.4), (2.9, 6.6), (2.9, 5.9), (2.9, 5.1), (4.65, 5.1)]),'''
assert a in s
s = s.replace(a, b)
a = '''    ("Gowning to entrance", [(1.1, 7.5), (1.1, 9.1)]),'''
b = '''    ("Gowning to entrance", [(1.1, 7.5), (1.1, 9.1)]),
    ("Area 2 to gowning and entrance", [(3.0, 7.6), (2.2, 6.6), (1.1, 6.6), (1.1, 9.1)]),'''
assert a in s
s = s.replace(a, b)

# marker 1 text
s = s.replace('"Area 1: gowning. Entrance from outside; drape or second door to area 2"', '"Area 1: gowning. Entrance from outside; door / heavy plastic drape to area 2 (no door to the corridor)"')
# schedule note
s = s.replace('"Area 1 gowning with drape or second door to area 2. The top door (area 7) is an emergency exit, push-bar, exit only.",',
              '"Area 1 gowning: no door to the corridor; door / heavy plastic drape into area 2 at the end furthest from the surface profiler. Area 2 to corridor: open doorway with heavy plastic wrap at the end opposite the optical microscope. Corridor to area 3: heavy plastic drape only. The top door (area 7) is an emergency exit, push-bar, exit only.",')
open(B + "build_microfab.py", "w", encoding="utf-8").write(s)

# ---- 3D template: drape/wrap on horizontal or vertical walls
q = open(B + "mf_tpl.html", encoding="utf-8").read()
a = """ if(d.kind==='drape'){var dm=new T.Mesh(new T.PlaneGeometry(w,2.4),new T.MeshBasicMaterial({color:0xc4b5fd,transparent:true,opacity:.45,side:T.DoubleSide}));dm.rotation.y=Math.PI/2;dm.position.set(d.p0[0],1.2,(d.p0[1]+d.p1[1])/2);gDoor.add(dm);
  lab('Drape / 2nd door<br>area 1 &rarr; 2',V(d.p0[0],(d.p0[1]+d.p1[1])/2,2.6),'',gDoor);return}"""
assert a in q
b = """ if(d.kind==='drape'){var hz=d.p0[1]===d.p1[1],cx=(d.p0[0]+d.p1[0])/2,cz=(d.p0[1]+d.p1[1])/2;
  for(var k=0;k<7;k++){var f=(k+.5)/7,sw_=w/7*0.92,st=new T.Mesh(new T.PlaneGeometry(sw_,2.45),new T.MeshBasicMaterial({color:0xc4b5fd,transparent:true,opacity:.5,side:T.DoubleSide}));
   if(!hz)st.rotation.y=Math.PI/2;st.position.set(hz?d.p0[0]+(d.p1[0]-d.p0[0])*f:d.p0[0],1.25,hz?d.p0[1]:d.p0[1]+(d.p1[1]-d.p0[1])*f);gDoor.add(st)}
  var rail=new T.Mesh(new T.BoxGeometry(hz?w:.05,.05,hz?.05:w),new T.MeshStandardMaterial({color:0x7c3aed}));rail.position.set(cx,2.5,cz);gDoor.add(rail);
  lab((d.lab||[d.n]).join('<br>'),V(cx,cz,2.8),'',gDoor);return}"""
q = q.replace(a, b)
open(B + "mf_tpl.html", "w", encoding="utf-8").write(q)
print("patched")
