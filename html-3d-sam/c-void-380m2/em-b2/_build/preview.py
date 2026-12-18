import os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = 0.1504
items = pickle.load(open(os.path.join(HERE, "items.pkl"), "rb"))
def P(p): return (p[1] * S, p[0] * S)   # u = page y, v = page x (metres, absolute)
ZONES = {(0.69, 0.92, 1.0): "#7dd3fc", (1.0, 0.8, 0.8): "#fca5a5", (0.85, 0.93, 0.87): "#bbf7d0", (0.85, 0.87, 1.0): "#c7d2fe"}
def bb(col):
    xs = []; ys = []
    for it in items:
        if it["k"] == "fill" and it["c"] == col:
            for k in it["cmds"]:
                if k[0] != "Z":
                    for p in k[1:]: xs.append(p[0]); ys.append(p[1])
    return (round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)) if xs else None
for c in ZONES: print("zone fill", c, "page bbox", bb(c))
def d_of(cm):
    d = ""
    for k in cm:
        if k[0] == "Z": d += "Z"
        else:
            q = [P(p) for p in k[1:]]
            d += k[0] + " ".join(f"{u:.2f},{v:.2f}" for u, v in q)
    return d
out = []
for it in items:
    if it["k"] == "fill" and it["c"] in ZONES:
        out.append(f'<path d="{d_of(it["cmds"])}" fill="{ZONES[it["c"]]}" fill-opacity="0.5"/>')
for it in items:
    if it["k"] == "stroke" and it["c"] == (0.0, 0.0, 0.0):
        out.append(f'<path d="{d_of(it["cmds"])}" fill="none" stroke="#111" stroke-width="{max(0.04, it["w"] * S * 0.7):.3f}"/>')
for it in items:
    if it["k"] == "fill" and it["c"] == (0.0, 0.0, 0.0):
        out.append(f'<path d="{d_of(it["cmds"])}" fill="#111" stroke="none"/>')
us = [P(p)[0] for it in items for k in it["cmds"] if k[0] != "Z" for p in k[1:]]
vs = [P(p)[1] for it in items for k in it["cmds"] if k[0] != "Z" for p in k[1:]]
x0, y0, x1, y1 = min(us), min(vs), max(us), max(vs)
grid = "".join(f'<line x1="{u}" y1="{y0}" x2="{u}" y2="{y1}" stroke="#ccc" stroke-width="0.05"/>' for u in range(int(x0), int(x1), 5))
grid += "".join(f'<line x1="{x0}" y1="{v}" x2="{x1}" y2="{v}" stroke="#ccc" stroke-width="0.05"/>' for v in range(int(y0), int(y1), 5))
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {x1-x0:.1f} {y1-y0:.1f}" width="1600"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#fff"/>{grid}{"".join(out)}</svg>'
open(os.path.join(HERE, "preview.svg"), "w").write(svg)
print("bounds u", round(x0, 1), round(x1, 1), "v", round(y0, 1), round(y1, 1))
