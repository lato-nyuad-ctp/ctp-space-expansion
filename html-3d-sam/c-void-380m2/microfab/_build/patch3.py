B = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build" + "\\"
s = open(B + "build_microfab.py", encoding="utf-8").read()
for a, b in [('"clr": "07 Service', '"clr": "03 Service'), ('"walls": "03 Walls', '"walls": "04 Walls'),
             ('"eq_p": "04 Equipment', '"eq_p": "05 Equipment'), ('"eq_m": "05 Equipment', '"eq_m": "06 Equipment'),
             ('"eq_e": "06 Equipment', '"eq_e": "07 Equipment'), ('"safe": "08 Safety', '"safe": "09 Safety'),
             ('"mep": "09 MEP', '"mep": "08 MEP')]:
    assert a in s, a
    s = s.replace(a, b, 1)
s = s.replace('order = ["ctx", "exist", "rooms", "clr", "walls", "eq_p", "eq_m", "eq_e", "mep", "safe", "dim", "scale", "sched"]',
              'order = ["ctx", "exist", "rooms", "clr", "walls", "eq_p", "eq_m", "eq_e", "mep", "safe", "dim", "scale", "sched"]')
open(B + "build_microfab.py", "w", encoding="utf-8").write(s)
m = open(B + "mkplan.mjs", encoding="utf-8").read()
print("ok")
