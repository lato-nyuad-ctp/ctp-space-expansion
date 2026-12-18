p = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build\build_microfab.py"
s = open(p, encoding="utf-8").read()
def rep(a, b, count=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b) if count == 0 else s.replace(a, b, count)

# halo only on dark text
rep('''    TXT.setdefault(l, []).append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-family="Segoe UI, Arial, sans-serif" font-weight="{weight}" stroke="#fff" stroke-width="{size * .5:.2f}" paint-order="stroke" stroke-linejoin="round">{sp}</text>')''',
    '''    halo = "" if fill in ("#fff", "#ffffff") else f' stroke="#fff" stroke-width="{size * .5:.2f}" paint-order="stroke" stroke-linejoin="round"'
    TXT.setdefault(l, []).append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-family="Segoe UI, Arial, sans-serif" font-weight="{weight}"{halo}>{sp}</text>')''')
# real characters, no pre-escaped entities
rep('''    nm = r["n"].replace(" & ", " &amp; ")
    lines = [nm] + ([r["sub"]] if r["sub"] else []) + [f"{area(r['r']):.1f} m&#178;"]
    ly = {"photo": 3.7, "corr": 5.25, "gown": 6.35, "metro": 6.35, "etch": 4.5}[r["id"]]
    txt("rooms", (u0 + u1) / 2, ly, lines, 2.5, "#0f172a")''',
    '''    lines = [r["n"]] + ([r["sub"]] if r["sub"] else []) + [f"{area(r['r']):.1f} m\\u00b2"]
    cx, cy, fs = {"photo": (3.4, 2.1, 2.2), "corr": (3.1, 5.25, 2.4), "gown": (1.1, 6.95, 2.2), "metro": (4.2, 6.8, 2.4), "etch": (8.35, 3.6, 2.5)}[r["id"]]
    txt("rooms", cx, cy, lines, fs, "#0f172a")''')
rep('txt("exist", W / 2, -0.9, "Existing \'Micro-fabrication CTP\' area on the sheet (green box)", 2.4, "#15803d")',
    'txt("exist", -0.2, -0.8, "Existing \'Micro-fabrication CTP\' area on the sheet (green box)", 2.2, "#15803d", anchor="start")')
rep('"Total (outer rectangle)", W * H)]', '"Total (outer rectangle)", W * H)]')
rep('f"{a_:.1f} m2"', 'f"{a_:.1f} m\\u00b2"')
open(p, "w", encoding="utf-8").write(s)
print("patched")

q = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build\mf_tpl.html"
t = open(q, encoding="utf-8").read()
t = t.replace("top:[[W/2,24,H/2+0.01],[W/2,0,H/2]]", "top:[[W/2+1.4,19,H/2+0.01],[W/2+1.4,0,H/2]]")
open(q, "w", encoding="utf-8").write(t)
m = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build\mkplan.mjs"
u = open(m, encoding="utf-8").read().replace("[-62,-45,225,225]", "[-22,-32,165,175]")
open(m, "w", encoding="utf-8").write(u)
print("ok")
