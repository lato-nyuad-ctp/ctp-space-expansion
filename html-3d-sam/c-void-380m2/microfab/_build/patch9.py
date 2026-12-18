B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build" + "\\"
q = open(B + "mf_tpl.html", encoding="utf-8").read()
assert "var sh=D.shower;" not in q
anchor = "// ---- safety"
assert anchor in q
shower = """var sh=D.shower;box(gEq,sh.u,sh.v,sh.w,sh.d,sh.h,0,0x22c55e,0.22,0x15803d);
var pole=new T.Mesh(new T.CylinderGeometry(.03,.03,2.3,8),new T.MeshStandardMaterial({color:0x94a3b8}));pole.position.set(sh.u+sh.w-0.15,1.15,sh.v+0.15);gEq.add(pole);
var head=new T.Mesh(new T.CylinderGeometry(.18,.18,.05,16),new T.MeshStandardMaterial({color:0xcbd5e1}));head.position.set(sh.u+sh.w-0.3,2.3,sh.v+0.3);gEq.add(head);
lab('Safety shower',V(sh.u+sh.w/2,sh.v+sh.d/2,sh.h+0.25),'ok',gEq);
"""
q = q.replace(anchor, shower + anchor, 1)
open(B + "mf_tpl.html", "w", encoding="utf-8").write(q)
print("shower restored")
