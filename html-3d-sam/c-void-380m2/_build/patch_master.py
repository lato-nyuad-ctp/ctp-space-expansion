B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\_build" + "\\"
t = open(B + "tpl.html", encoding="utf-8").read()
def rep(a, b):
    global t
    assert a in t, a[:80]
    t = t.replace(a, b, 1)

# UI: one master switch (off by default) with sub-options that only apply when it is on
i = t.index(' <h2 style="margin-top:10px">Proposed layout')
j = t.index(' <div id="info"></div>')
t = t[:i] + ''' <h2 style="margin-top:10px">Proposed EM + cleanroom layout</h2>
 <label><input type="checkbox" id="cb-pl"> <b>Show proposed layout (schematic)</b></label>
 <div id="pl-sub" style="margin-left:22px;opacity:.5">
 <label><input type="checkbox" id="cb-pr" checked> Rooms + partition walls</label>
 <label><input type="checkbox" id="cb-pd" checked> Devices + device labels</label>
 <label><input type="checkbox" id="cb-ps" checked> Emergency exits (F1-F3)</label>
 </div>
''' + t[j:]

# JS: visibility = master AND sub-option; master off gives back the original 3D (no rooms, partitions, devices, labels or exits)
a = "document.getElementById('cb-pr').onchange=function(e){gPR.visible=e.target.checked};document.getElementById('cb-pd').onchange=function(e){gPD.visible=e.target.checked};document.getElementById('cb-ps').onchange=function(e){gPS.visible=e.target.checked};"
b = ("function updPL(){var m=document.getElementById('cb-pl').checked;gPR.visible=m&&document.getElementById('cb-pr').checked;gPD.visible=m&&document.getElementById('cb-pd').checked;gPS.visible=m&&document.getElementById('cb-ps').checked;"
     "var s=document.getElementById('pl-sub');s.style.opacity=m?1:.5;s.style.pointerEvents=m?'auto':'none'}"
     "['cb-pl','cb-pr','cb-pd','cb-ps'].forEach(function(i){document.getElementById(i).onchange=updPL});updPL();")
rep(a, b)
open(B + "tpl.html", "w", encoding="utf-8").write(t)
print("patched")
