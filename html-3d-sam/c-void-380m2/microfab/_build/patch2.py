B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build" + "\\"
s = open(B + "build_microfab.py", encoding="utf-8").read()
def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)
rep('off = -1.55 if n[1] < 0 else 1.55', 'off = 1.55 if d["kind"] == "exit" else -1.55  # sign outside the building')
rep('circ("safe", SHOWER["u"] + .5, SHOWER["v"] + .5, 0.12, "#16a34a")\n', '')
rep('txt("eq_e", 8.0, 4.1, "(pumps / abatement: service chase to be located)", 1.6, "#6b7280", weight=500)', 'txt("eq_e", 8.3, 5.4, "(pumps / abatement: service chase to be located)", 1.6, "#6b7280", weight=500)')
rep('txt("safe", W / 2, H + 1.0, "red dots EPO', 'txt("safe", W / 2, H + 1.6, "red dots EPO')
rep('txt("mep", W / 2, H + 2.0, "Ceiling 3.0 m.', 'txt("mep", W / 2, H + 2.3, "Ceiling 3.0 m.')
open(B + "build_microfab.py", "w", encoding="utf-8").write(s)

m = open(B + "..\\..\\_build\\mkindex.mjs", encoding="utf-8").read()
if "microfab/MicroFab_CTP_3D.html" not in m:
    sec = '''<h2 class="sec">Micro-fabrication CTP &middot; ERB C1 First Floor</h2>
<p class="seclead">Cleanroom layout (schematic) in the existing 10.5 &times; 9.1 m Micro-fabrication CTP room: gowning, photolitho, metrology, corridor and etch &amp; deposition, with emergency exit and safety shower.</p>
<div class="cards">
<a class="card" href="microfab/MicroFab_CTP_3D.html"><h3>3D viewer</h3><p>Interactive model with walls, equipment, clearances, doors, exits, safety and the sheet linework as an underlay.</p><span>Open the 3D viewer &rarr;</span></a>
<a class="card" href="microfab/MicroFab_CTP_plan.html"><h3>Layered plan (SVG)</h3><p>The 2D plan with toggleable layers: rooms, equipment, clearances, safety, MEP, dimensions and area schedule.</p><span>Open the plan &rarr;</span></a>
</div>
<p class="sub">Also: <a href="microfab/MicroFab_CTP_layers.svg" download>Download the layered SVG (Inkscape)</a></p>

'''
    anchor = '<h2 class="sec">Kinesis Plan</h2>'
    assert anchor in m
    m = m.replace(anchor, sec + anchor, 1)
    m = m.replace("C1 Void layouts are drawing-derived concepts", "C1 Void and Micro-fabrication layouts are drawing-derived concepts")
    open(B + "..\\..\\_build\\mkindex.mjs", "w", encoding="utf-8").write(m)
print("ok")
