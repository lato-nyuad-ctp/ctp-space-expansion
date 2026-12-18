B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build" + "\\"
q = open(B + "mf_tpl.html", encoding="utf-8").read()
def rep(a, b):
    global q
    assert a in q, a[:70]
    q = q.replace(a, b, 1)
rep("var wallMats=[],walls=[];", "var wallMats=[],walls=[],drapes=[];")
rep("var f=(k+.5)/7,sw_=w/7*0.92,st=new T.Mesh(new T.PlaneGeometry(sw_,2.45),", "var f=(k+.5)/7,sw_=w/7*0.92,st=new T.Mesh(new T.PlaneGeometry(sw_,WH),")
rep("st.position.set(hz?d.p0[0]+(d.p1[0]-d.p0[0])*f:d.p0[0],1.25,hz?d.p0[1]:d.p0[1]+(d.p1[1]-d.p0[1])*f);gDoor.add(st)}",
    "st.position.set(hz?d.p0[0]+(d.p1[0]-d.p0[0])*f:d.p0[0],WH/2,hz?d.p0[1]:d.p0[1]+(d.p1[1]-d.p0[1])*f);gDoor.add(st);drapes.push({m:st,rail:false})}")
rep("rail.position.set(cx,2.5,cz);gDoor.add(rail);", "rail.position.set(cx,WH-0.03,cz);gDoor.add(rail);drapes.push({m:rail,rail:true});")
rep("lab((d.lab||[d.n]).join('<br>'),V(cx,cz,2.8),'',gDoor);return}", "lab((d.lab||[d.n]).join('<br>'),V(cx,cz,WH+0.3),'',gDoor);return}")
rep("tog('c-cut',function(v){var h=v?1.2:WH;walls.forEach(function(w){w[0].scale.y=w[1].scale.y=h/WH;w[0].position.y=w[1].position.y=h/2})});",
    "tog('c-cut',function(v){var h=v?1.2:WH;walls.forEach(function(w){w[0].scale.y=w[1].scale.y=h/WH;w[0].position.y=w[1].position.y=h/2});drapes.forEach(function(d){if(d.rail)d.m.position.y=h-0.03;else{d.m.scale.y=h/WH;d.m.position.y=h/2}})});")
open(B + "mf_tpl.html", "w", encoding="utf-8").write(q)
print("patched")
