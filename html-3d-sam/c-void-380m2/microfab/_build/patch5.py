B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build" + "\\"
s = open(B + "build_microfab.py", encoding="utf-8").read()
def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)
rep('lab=["open doorway,", "heavy plastic wrap"], lo=(0.0, 0.7)', 'lab=["open doorway +", "heavy plastic wrap"], lo=(-1.45, -0.6)')
rep('("Metrology to exit 7", [(5.6, 7.4), (2.9, 6.6), (2.9, 5.9), (2.9, 5.1), (4.65, 5.1)])', '("Metrology to exit 7", [(5.6, 7.55), (2.9, 7.55), (2.9, 5.9), (2.9, 5.1), (4.65, 5.1)])')
rep('("Area 2 to gowning and entrance", [(3.0, 7.6), (2.2, 6.6), (1.1, 6.6), (1.1, 9.1)])', '("Area 2 to gowning and entrance", [(2.9, 7.55), (2.65, 6.65), (1.1, 6.65), (1.1, 9.1)])')
open(B + "build_microfab.py", "w", encoding="utf-8").write(s)
print("ok")
