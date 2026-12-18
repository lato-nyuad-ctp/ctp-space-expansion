B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build" + "\\"
s = open(B + "build_microfab.py", encoding="utf-8").read()
a = 'dict(id="DP", n="Corridor to photolitho", p0=(4.2, 4.6), p1=(5.1, 4.6), sw=(0, -1), kind="door"),'
b = ('dict(id="DP", n="Corridor to photolitho (area 7 side): heavy plastic drape, no door", p0=(4.2, 4.6), p1=(5.1, 4.6), sw=(0, -1), kind="drape",\n'
     '         lab=["heavy plastic", "drape (no door)"], lo=(0.0, -0.75)),')
assert a in s
s = s.replace(a, b, 1)
a = '"Area 1 gowning: no door to the corridor;'
assert a in s
s = s.replace(a, '"Corridor to photolitho (area 7 side): heavy plastic drape, no door. Area 1 gowning: no door to the corridor;', 1)
open(B + "build_microfab.py", "w", encoding="utf-8").write(s)
print("ok")
