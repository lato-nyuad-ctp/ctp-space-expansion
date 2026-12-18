"""Micro-fabrication CTP cleanroom layout (schematic).
Plan frame: u = east, v = south, metres, origin = top-left corner of the existing green 'Micro-fabrication CTP' box.
Sources: ERBC1FFSec2-MF.pdf (vector sheet, 150.4 mm per PDF point) and MicroFab_Cleanroom layout.pdf (schematic).
Outputs (same folder as this script's parent): MicroFab_CTP_3D.html, MicroFab_CTP_layers.svg"""
import json, os, pickle, re
from math import hypot, cos, sin, radians

B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(B) + os.sep
S = 0.1504
X0, Y0 = 128.0, 98.4
W, H = 10.53, 9.10          # green box 60.5 x 70.0 pt
WT, WH = 0.15, 3.0           # wall thickness, ceiling height (user: 3 m)
CLR = 0.6                    # default service clearance (verify with vendors)

# ------------------------------------------------------------------ rooms (u0,v0,u1,v1)
ROOMS = [
    dict(id="photo", n="Photolitho room", sub="yellow light", r=(0, 0, 6.15, 4.6), c="#eab308", ch=0xeab308),
    dict(id="corr", n="Corridor", sub="", r=(0, 4.6, 6.15, 5.9), c="#3b82f6", ch=0x3b82f6),
    dict(id="gown", n="1 Gowning", sub="", r=(0, 5.9, 2.2, 9.1), c="#22c55e", ch=0x22c55e),
    dict(id="metro", n="2 Metrology room", sub="", r=(2.2, 5.9, 6.15, 9.1), c="#0ea5e9", ch=0x0ea5e9),
    dict(id="etch", n="Etch & deposition room", sub="", r=(6.15, 0, 10.53, 9.1), c="#8b5cf6", ch=0x8b5cf6),
]
ROOM = {r["id"]: r for r in ROOMS}
area = lambda r: (r[2] - r[0]) * (r[3] - r[1])

# ------------------------------------------------------------------ doors: hinge p0, other jamb p1, swing n
DOORS = [
    dict(id="E0", n="Main entrance", p0=(0.65, H), p1=(1.55, H), sw=(0, -1), kind="exit", sub="entrance / exit"),
    dict(id="DP", n="Corridor to photolitho (area 7 side): heavy plastic drape, no door", p0=(4.2, 4.6), p1=(5.1, 4.6), sw=(0, -1), kind="drape",
         lab=["heavy plastic", "drape (no door)"], lo=(0.0, -0.75)),
    dict(id="EX7", n="Emergency exit (area 7)", p0=(5.1, 0.0), p1=(6.0, 0.0), sw=(0, -1), kind="emergency", sub="push-bar, exit only"),
    dict(id="DR", n="Gowning to area 2: door / heavy plastic drape", p0=(2.2, 6.15), p1=(2.2, 7.1), sw=(1, 0), kind="drape",
         lab=["door / heavy plastic", "drape (area 1 to 2)"], lo=(0.95, 0.0)),
    dict(id="DM", n="Area 2 to corridor: open doorway with heavy plastic wrap", p0=(2.45, 5.9), p1=(3.35, 5.9), sw=(0, 1), kind="drape",
         lab=["open doorway +", "heavy plastic wrap"], lo=(-1.45, -0.6)),
    dict(id="D3", n="Corridor to area 3 (etch & deposition): heavy plastic drape, no door", p0=(6.15, 4.65), p1=(6.15, 5.55), sw=(1, 0), kind="drape",
         lab=["heavy plastic", "drape (no door)"], lo=(-0.95, 0.0)),
]
# wall lines: (u0,v0,u1,v1, [door ids cut out of it])
WALLS_DEF = [
    (0, 0, W, 0, ["EX7"]), (0, H, W, H, ["E0"]), (0, 0, 0, H, []), (W, 0, W, H, []),
    (6.15, 0, 6.15, H, ["D3"]), (0, 4.6, 6.15, 4.6, ["DP"]), (0, 5.9, 6.15, 5.9, ["DM"]),
    (2.2, 5.9, 2.2, H, ["DR"]),
]
DOOR = {d["id"]: d for d in DOORS}


def wall_pieces():
    out = []
    for u0, v0, u1, v1, ids in WALLS_DEF:
        horiz = v0 == v1
        a0, a1 = (u0, u1) if horiz else (v0, v1)
        cuts = []
        for i in ids:
            d = DOOR[i]
            if d["kind"] == "drape":  # drape is not a wall gap in the rigid wall: leave the gap, draw drape in the opening
                pass
            p = sorted([d["p0"][0 if horiz else 1], d["p1"][0 if horiz else 1]])
            cuts.append(p)
        cuts.sort()
        pos = a0; segs = []
        for c0, c1 in cuts:
            if c0 > pos + 1e-6: segs.append((pos, c0))
            pos = c1
        if a1 > pos + 1e-6: segs.append((pos, a1))
        for k, (s0, s1) in enumerate(segs):
            e0 = WT / 2 if (horiz and k == 0) else 0
            e1 = WT / 2 if (horiz and k == len(segs) - 1) else 0
            out.append([s0 - e0, v0, s1 + e1, v1] if horiz else [u0, s0, u1, s1])
    return out


# ------------------------------------------------------------------ equipment: name, room, u, v, w, d, h, colour
EQ = [
    ("Fume hood 1", "photo", 0.15, 0.9, 0.9, 1.5, 2.5, 0x94a3b8, 0.5),
    ("Fume hood 2", "photo", 0.15, 2.5, 0.9, 1.5, 2.5, 0x94a3b8, 0.5),
    ("Nanoscribe", "photo", 1.8, 0.2, 1.4, 1.0, 2.5, 0xf59e0b, CLR),
    ("Mask aligner", "photo", 3.4, 0.2, 1.5, 1.1, 1.5, 0xf59e0b, CLR),
    ("Laser writer", "photo", 2.6, 2.9, 1.6, 1.2, 1.5, 0xf59e0b, 0.5),
    ("Surface profiler", "metro", 3.0, 8.2, 1.0, 0.8, 1.5, 0x3b82f6, 0.5),
    ("Optical microscope", "metro", 4.2, 8.3, 0.9, 0.8, 1.5, 0x3b82f6, 0.5),
    ("Vision 300 RIE", "etch", 6.6, 0.3, 1.5, 1.4, 1.5, 0x8b5cf6, CLR),
    ("Kurt Lesker PVD75", "etch", 8.6, 0.3, 1.6, 1.3, 1.5, 0x8b5cf6, CLR),
    ("Wet bench", "etch", 6.5, 5.9, 0.9, 2.4, 2.5, 0x7c3aed, 0.6),
    ("Plasma cleaner", "etch", 9.6, 6.0, 0.7, 0.8, 1.5, 0x8b5cf6, 0.4),
]
SHOWER = dict(n="Safety shower + eyewash", u=9.4, v=7.9, w=1.0, d=1.0, h=2.3)
EYEWASH = (9.15, 8.4)
MARKERS = {  # positions from MicroFab_Cleanroom layout.pdf, fractions of the outer rectangle
    1: (0.006, 0.745, "Area 1: gowning. Entrance from outside; door / heavy plastic drape to area 2 (no door to the corridor)"),
    2: (0.239, 0.660, "Area 2: metrology room (surface profiler, optical microscope)"),
    3: (0.585, 0.623, "Area 3: corridor / etch & deposition junction"),
    4: (0.985, 0.740, "Area 4: plasma cleaner and safety shower corner"),
    5: (0.974, 0.290, "Area 5: etch & deposition room, east wall"),
    6: (0.558, 0.048, "Area 6: photolitho north-east corner"),
    7: (0.236, 0.019, "Area 7: photolitho room, emergency-exit type door"),
}
SAFETY = [  # kind, u, v, label
    ("epo", 1.75, 8.55, "EPO"), ("epo", 5.5, 1.35, "EPO"), ("epo", 6.45, 4.3, "EPO"),
    ("fe", 0.3, 5.25, "FE"), ("fe", 5.95, 6.5, "FE"), ("fe", 6.45, 3.95, "FE"), ("fe", 5.0, 0.4, "FE"),
    ("gas", 8.3, 2.4, "TGD"), ("gas", 7.0, 4.2, "TGD"),
]
ROUTES = [
    ("Etch room to exit 7", [(9.9, 1.0), (8.4, 3.2), (7.7, 5.1), (6.15, 5.1), (4.65, 5.1), (4.65, 3.0), (5.55, 1.3), (5.55, 0.0)]),
    ("Metrology to exit 7", [(5.6, 7.55), (2.9, 7.55), (2.9, 5.9), (2.9, 5.1), (4.65, 5.1)]),
    ("Photolitho to exit 7", [(1.8, 3.4), (2.4, 4.4), (4.65, 3.9), (5.55, 1.3)]),
    ("Gowning to entrance", [(1.1, 7.5), (1.1, 9.1)]),
    ("Area 2 to gowning and entrance", [(2.9, 7.55), (2.65, 6.65), (1.1, 6.65), (1.1, 9.1)]),
]

# ------------------------------------------------------------------ context from the vector sheet
def P(p): return ((p[1] - Y0) * S, (p[0] - X0) * S)


def build_context():
    items = pickle.load(open(B + os.sep + "items.pkl", "rb"))
    win = (-7.0, -8.0, 18.0, 19.0)  # u0,v0,u1,v1 metres
    strokes, fills, dropped = [], [], 0
    f = lambda x: f"{x * 10:.1f}".rstrip("0").rstrip(".")
    for it in items:
        c, cm = it["c"], it["cmds"]
        pts = [P(p) for k in cm if k[0] != "Z" for p in k[1:]]
        if not pts or not all(win[0] <= u <= win[2] and win[1] <= v <= win[3] for u, v in pts[:1]): continue
        if it["k"] == "stroke":
            if c != (0.0, 0.0, 0.0): continue
            if len(cm) == 2 and cm[0][0] == "M" and cm[1][0] == "L":
                (u0, v0), (u1, v1) = P(cm[0][1]), P(cm[1][1])
                L = hypot(u1 - u0, v1 - v0)
                if L > 3.0 and (abs(u1 - u0) < 0.03 * L or abs(v1 - v0) < 0.03 * L):
                    dropped += 1; continue  # ceiling-grid / long construction lines
            d = ""
            for k in cm:
                if k[0] == "Z": d += "Z"
                else:
                    q = [P(p) for p in k[1:]]
                    d += k[0] + " ".join(f"{f(u)},{f(v)}" for u, v in q)
            strokes.append(d)
        else:
            if c not in ((0.86, 0.86, 0.86), (0.73, 0.73, 0.73)): continue
            d = ""
            for k in cm:
                if k[0] == "Z": d += "Z"
                else:
                    q = [P(p) for p in k[1:]]
                    d += k[0] + " ".join(f"{f(u)},{f(v)}" for u, v in q)
            fills.append(d + "Z")
    print("context strokes", len(strokes), "fills", len(fills), "dropped long lines", dropped)
    return dict(bounds=list(win), stroke=" ".join(strokes), fill=" ".join(fills))


CTX = build_context()

# ------------------------------------------------------------------ derived geometry
WALLS = wall_pieces()
def arc_pts(d, n=9):
    (x0, y0), (x1, y1) = d["p0"], d["p1"]
    w = hypot(x1 - x0, y1 - y0)
    ex, ey = (x1 - x0) / w, (y1 - y0) / w
    nx, ny = d["sw"]
    return [(x0 + w * (cos(radians(a)) * ex + sin(radians(a)) * nx), y0 + w * (cos(radians(a)) * ey + sin(radians(a)) * ny)) for a in range(0, 91, int(90 / n))]
for d in DOORS:
    d["arc"] = arc_pts(d)
    d["w"] = round(hypot(d["p1"][0] - d["p0"][0], d["p1"][1] - d["p0"][1]), 2)
routes = []
for nm, pts in ROUTES:
    L = sum(hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    routes.append(dict(n=nm, pts=pts, len=round(L, 1)))
markers = [dict(n=k, u=round(v[0] * W, 2), v=round(v[1] * H, 2), t=v[2]) for k, v in MARKERS.items()]
dims = []
for r in ROOMS:
    u0, v0, u1, v1 = r["r"]
    dims.append([u0 + 0.12, v0 + 0.3, u1 - 0.12, v0 + 0.3, f"{u1 - u0:.2f} m"])
    dims.append([u0 + 0.3, v0 + 0.12, u0 + 0.3, v1 - 0.12, f"{v1 - v0:.2f} m"])
G = dict(W=W, H=H, WT=WT, WH=WH, rooms=[dict(id=r["id"], n=r["n"], r=list(r["r"]), ch=r["ch"], a=round(area(r["r"]), 1)) for r in ROOMS],
         walls=WALLS, doors=[{k: v for k, v in d.items()} for d in DOORS],
         eq=[dict(n=e[0], room=e[1], u=e[2], v=e[3], w=e[4], d=e[5], h=e[6], ch=e[7], clr=e[8]) for e in EQ],
         shower=SHOWER, eyewash=EYEWASH, markers=markers, safety=[dict(k=a, u=b, v=c, t=d) for a, b, c, d in SAFETY], routes=routes, dims=dims, ctx=CTX)
json.dump({k: v for k, v in G.items() if k != "ctx"}, open(B + os.sep + "layout.json", "w"), indent=1)
print("rooms", {r["id"]: round(area(r["r"]), 1) for r in ROOMS}, "sum", round(sum(area(r["r"]) for r in ROOMS), 1), "outer", round(W * H, 1))
print("routes", [(r["n"], r["len"]) for r in routes])

# ------------------------------------------------------------------ 3D html
tpl = open(B + os.sep + "mf_tpl.html", encoding="utf-8").read()
three = open(B + os.sep + "three.min.js", encoding="utf-8").read()
orbit = open(B + os.sep + "OrbitControls.js", encoding="utf-8").read()
html = tpl.replace("/*THREE*/", three).replace("/*ORBIT*/", orbit).replace("/*DATA*/", json.dumps(G, separators=(",", ":")))
open(OUT + "MicroFab_CTP_3D.html", "w", encoding="utf-8").write(html)
print("3D html", len(html))

# ------------------------------------------------------------------ layered SVG (Inkscape)
U = 10
def esc(s): return s.replace("&", "&amp;")
def X(x): return round(x * U, 2)
LAY = {}
TXT = {}
def add(l, s): LAY.setdefault(l, []).append(s)
def txt(l, u, v, lines, size=2.6, fill="#161a22", anchor="middle", weight=600):
    if isinstance(lines, str): lines = [lines]
    x, y = X(u), X(v)
    dy = size * 1.15
    y0 = y - (len(lines) - 1) * dy / 2 + size * 0.35
    sp = "".join(f'<tspan x="{x}" y="{y0 + i * dy:.2f}">{esc(t)}</tspan>' for i, t in enumerate(lines))
    halo = "" if fill in ("#fff", "#ffffff") else f' stroke="#fff" stroke-width="{size * .5:.2f}" paint-order="stroke" stroke-linejoin="round"'
    TXT.setdefault(l, []).append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-family="Segoe UI, Arial, sans-serif" font-weight="{weight}"{halo}>{sp}</text>')
def rect(l, u0, v0, u1, v1, fill="none", fo=1, stroke="#334155", sw=0.8, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(l, f'<rect x="{X(u0)}" y="{X(v0)}" width="{X(u1 - u0)}" height="{X(v1 - v0)}" fill="{fill}" fill-opacity="{fo}" stroke="{stroke}" stroke-width="{sw}"{d}{extra}/>')
def line(l, pts, stroke, sw=0.6, dash=None, arrow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(l, f'<path d="M' + " L".join(f"{X(u)},{X(v)}" for u, v in pts) + f'" fill="none" stroke="{stroke}" stroke-width="{sw}"{d} stroke-linejoin="round" stroke-linecap="round"/>')
    if arrow:
        (xa, ya), (xb, yb) = (X(pts[-2][0]), X(pts[-2][1])), (X(pts[-1][0]), X(pts[-1][1]))
        import math
        a = math.atan2(yb - ya, xb - xa); h = 3
        add(l, f'<path d="M{xb},{yb} L{xb - h * math.cos(a - .45):.2f},{yb - h * math.sin(a - .45):.2f} L{xb - h * math.cos(a + .45):.2f},{yb - h * math.sin(a + .45):.2f}Z" fill="{stroke}"/>')
def circ(l, u, v, r, fill, stroke="#111827", sw=0.4):
    add(l, f'<circle cx="{X(u)}" cy="{X(v)}" r="{r * U}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def hexs(c): return "#%06x" % c

NAMES = {
    "ctx": "00 Context - sheet linework (ERBC1FFSec2-MF)",
    "exist": "01 Existing green box - Micro-fabrication CTP",
    "rooms": "02 Rooms",
    "walls": "04 Walls, doors and exits",
    "eq_p": "05 Equipment - photolitho",
    "eq_m": "06 Equipment - metrology",
    "eq_e": "07 Equipment - etch and deposition",
    "clr": "03 Service clearances (verify with vendors)",
    "safe": "09 Safety - exit, shower, eyewash, egress, detection, areas 1-7",
    "mep": "08 MEP schematic - FFU, exhaust, gases",
    "dim": "10 Dimensions",
    "scale": "11 Scale bar",
    "sched": "12 Area schedule + notes",
}
# 00 context
add("ctx", f'<path d="{CTX["fill"]}" fill="#e5e7eb" fill-opacity="0.9" stroke="#9ca3af" stroke-width="0.2"/>')
add("ctx", f'<path d="{CTX["stroke"]}" fill="none" stroke="#6b7280" stroke-width="0.25" stroke-linejoin="round"/>')
# 01 existing
rect("exist", 0, 0, W, H, fill="#22c55e", fo=0.05, stroke="#16a34a", sw=1.2, dash="6 3")
txt("exist", -0.2, -0.8, "Existing 'Micro-fabrication CTP' area on the sheet (green box)", 2.2, "#15803d", anchor="start")
# 02 rooms
for r in ROOMS:
    u0, v0, u1, v1 = r["r"]
    rect("rooms", u0, v0, u1, v1, fill=r["c"], fo=0.2, stroke="none", sw=0)
    lines = [r["n"]] + ([r["sub"]] if r["sub"] else []) + [f"{area(r['r']):.1f} m\u00b2"]
    cx, cy, fs = {"photo": (3.4, 2.1, 2.2), "corr": (3.1, 5.25, 2.4), "gown": (1.1, 6.95, 2.2), "metro": (4.2, 6.8, 2.4), "etch": (8.35, 3.6, 2.5)}[r["id"]]
    txt("rooms", cx, cy, lines, fs, "#0f172a")
# 03 walls
for u0, v0, u1, v1 in WALLS:
    horiz = v0 == v1
    if horiz: rect("walls", u0, v0 - WT / 2, u1, v0 + WT / 2, fill="#334155", stroke="none", sw=0)
    else: rect("walls", u0 - WT / 2, v0, u0 + WT / 2, v1, fill="#334155", stroke="none", sw=0)
for d in DOORS:
    col = {"door": "#475569", "exit": "#15803d", "emergency": "#dc2626", "drape": "#7c3aed"}[d["kind"]]
    p0, p1 = d["p0"], d["p1"]
    if d["kind"] == "drape":
        line("walls", [p0, p1], col, 1.2, dash="1.5 1.2")
        cu0, cv0 = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        for k_ in range(1, 6):  # strip curtain marks
            t_ = k_ / 6
            pu, pv = p0[0] + (p1[0] - p0[0]) * t_, p0[1] + (p1[1] - p0[1]) * t_
            line("walls", [(pu - 0.12 * (p0[1] == p1[1] and 0 or 1), pv - 0.12 * (p0[1] == p1[1] and 1 or 0)), (pu + 0.12 * (p0[1] == p1[1] and 0 or 1), pv + 0.12 * (p0[1] == p1[1] and 1 or 0))], col, 0.5)
        txt("walls", cu0 + d["lo"][0], cv0 + d["lo"][1], d["lab"], 1.6, col)
        continue
    add("walls", f'<path d="M{X(p0[0])},{X(p0[1])} L{X(p1[0])},{X(p1[1])}" stroke="#ffffff" stroke-width="{WT * U + 0.8:.1f}"/>')
    n = d["sw"]; w = d["w"]
    line("walls", [p0, (p0[0] + w * n[0], p0[1] + w * n[1])], col, 0.7)
    line("walls", d["arc"], col, 0.4, dash="1.2 1")
    if d["kind"] in ("exit", "emergency"):
        cu, cv = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        off = 1.55 if d["kind"] == "exit" else -1.55  # sign outside the building
        rect("walls", cu - 0.6, cv + off - 0.25, cu + 0.6, cv + off + 0.25, fill="#16a34a", stroke="#14532d", sw=0.4)
        txt("walls", cu, cv + off, "EXIT" if d["kind"] == "emergency" else "ENTRANCE", 2.0, "#fff", weight=800)
        add("walls", "")
    else:
        pass
for d in DOORS:
    if d["kind"] == "door":
        cu, cv = (d["p0"][0] + d["p1"][0]) / 2, (d["p0"][1] + d["p1"][1]) / 2
        txt("walls", cu + d["sw"][0] * 0.55, cv + d["sw"][1] * 0.55, d["id"], 1.6, "#475569")
txt("walls", 5.55, -2.5, "Emergency exit (area 7): push-bar, exit only", 2.0, "#dc2626")
# equipment
LAYER_OF = {"photo": "eq_p", "metro": "eq_m", "etch": "eq_e"}
for nm, room, u, v, w, d, h, ch, clr in EQ:
    l = LAYER_OF[room]
    col = hexs(ch)
    rect("clr", u - clr, v - clr, u + w + clr, v + d + clr, stroke=col, sw=0.45, dash="2 1.4")
    rect(l, u, v, u + w, v + d, fill="#ffffff", fo=0.92, stroke=col, sw=0.9)
    txt(l, u + w / 2, v + d / 2, nm.split(" ", 1) if len(nm) > 12 and " " in nm else [nm], 1.9, col, weight=700)
rect("eq_e", SHOWER["u"], SHOWER["v"], SHOWER["u"] + SHOWER["w"], SHOWER["v"] + SHOWER["d"], fill="#bbf7d0", fo=0.8, stroke="#15803d", sw=0.8)
txt("eq_e", SHOWER["u"] + .5, SHOWER["v"] + .5, ["SHOWER"], 1.6, "#14532d", weight=800)
txt("eq_e", 8.3, 5.4, "(pumps / abatement: service chase to be located)", 1.6, "#6b7280", weight=500)
# 08 safety
circ("safe", EYEWASH[0], EYEWASH[1], 0.2, "#3b82f6"); txt("safe", EYEWASH[0], EYEWASH[1] - 0.45, "EW", 1.4, "#1e3a8a", weight=800)
for k, u, v, t in SAFETY:
    if k == "epo": circ("safe", u, v, 0.22, "#dc2626"); txt("safe", u, v, t, 1.0, "#fff", weight=800)
    elif k == "fe": rect("safe", u - .2, v - .2, u + .2, v + .2, fill="#dc2626", stroke="#7f1d1d", sw=0.3); txt("safe", u, v - .45, t, 1.2, "#7f1d1d")
    else: circ("safe", u, v, 0.2, "#f97316"); txt("safe", u, v - .45, t, 1.2, "#9a3412")
for r_ in routes:
    line("safe", r_["pts"], "#16a34a", 0.9, dash="3 1.5", arrow=True)
txt("safe", 7.7, 5.5, f"to exit 7 ~{routes[0]['len']:.0f} m", 1.6, "#15803d")
for m in markers:
    circ("safe", m["u"], m["v"], 0.3, "#111827", "#fff", 0.5); txt("safe", m["u"], m["v"], str(m["n"]), 2.4, "#fff", weight=800)
txt("safe", W / 2, H + 1.6, "red dots EPO (emergency power off) - red squares extinguisher - TGD toxic gas detector - blue EW eyewash - black discs areas 1-7", 1.7, "#475569", weight=500)
# 09 MEP
for u in (0.9, 2.2, 3.5, 4.8):
    for v in (0.6, 2.7):
        rect("mep", u + 0.0, v, u + 0.9, v + 0.9, stroke="#7c3aed", sw=0.4, dash="1 0.8")
for u in (7.0, 8.8):
    for v in (2.2, 4.6):
        rect("mep", u, v, u + 0.9, v + 0.9, stroke="#7c3aed", sw=0.4, dash="1 0.8")
txt("mep", 3.1, 4.05, "FFU positions (schematic, yellow-light filtered over photolitho)", 1.6, "#7c3aed", weight=500)
line("mep", [(0.6, 3.2), (0.6, -0.3)], "#2563eb", 1.0, arrow=True); txt("mep", 1.3, -0.65, "R1 solvent exhaust (fume hoods)", 1.5, "#2563eb")
line("mep", [(7.0, 6.5), (7.0, 9.5)], "#2563eb", 1.0, arrow=True); txt("mep", 8.2, 9.65, "R2 wet bench exhaust", 1.5, "#2563eb")
line("mep", [(7.35, 2.0), (7.35, 2.6), (9.4, 2.6)], "#b45309", 0.9, dash="3 1.5"); txt("mep", 8.9, 3.0, "process exhaust header (RIE, PVD)", 1.5, "#b45309")
txt("mep", W / 2, H + 2.3, "Ceiling 3.0 m. Pressure: photolitho/etch +15 Pa, gowning +8 Pa, corridor +5 Pa. DI water, N2, CDA, PCW to be routed.", 1.6, "#475569", weight=500)
# 10 dimensions
for u0, v0, u1, v1, t in dims:
    line("dim", [(u0, v0), (u1, v1)], "#2563eb", 0.4)
    txt("dim", (u0 + u1) / 2 + (0.45 if u0 == u1 else 0), (v0 + v1) / 2 + (0 if u0 == u1 else -0.2), t, 1.6, "#2563eb")
line("dim", [(0, H + 0.6), (W, H + 0.6)], "#dc2626", 0.6); txt("dim", W / 2, H + 0.9, f"{W:.2f} m", 2.4, "#dc2626")
line("dim", [(W + 0.6, 0), (W + 0.6, H)], "#dc2626", 0.6); txt("dim", W + 1.5, H / 2, f"{H:.2f} m", 2.4, "#dc2626")
# 11 scale bar
sb0, sbv = 4.0, H + 3.2
for k in range(5):
    rect("scale", sb0 + k, sbv, sb0 + k + 1, sbv + 0.25, fill="#161a22" if k % 2 == 0 else "#ffffff", stroke="#161a22", sw=0.5)
for m_ in (0, 1, 2, 3, 4, 5): txt("scale", sb0 + m_, sbv + 0.9, str(m_) + (" m" if m_ == 5 else ""), 1.7)
txt("scale", sb0 + 2.5, sbv - 0.5, "Scale bar 5 m (1 m = 10 units, 1:100 at mm)", 1.7)
# 12 schedule
sched = [("Gowning (area 1)", area(ROOM["gown"]["r"])), ("Metrology (area 2)", area(ROOM["metro"]["r"])), ("Corridor", area(ROOM["corr"]["r"])),
         ("Photolitho room", area(ROOM["photo"]["r"])), ("Etch & deposition room", area(ROOM["etch"]["r"])), ("Total (outer rectangle)", W * H)]
x0u, y0u = -6.5, 21.0
def tx(l, u, v, s, size=1.9, w=500, fill="#161a22", anchor="start"):
    TXT.setdefault(l, []).append(f'<text x="{X(u)}" y="{X(v)}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" font-family="Segoe UI, Arial, sans-serif">{esc(s)}</text>')
tx("sched", x0u, y0u, "Micro-fabrication CTP, ERB C1 First Floor: cleanroom layout (schematic)", 3.0, 700)
tx("sched", x0u, y0u + 1.3, "AREA SCHEDULE", 2.2, 700, "#57068c")
for i, (n_, a_) in enumerate(sched):
    tx("sched", x0u + 0.3, y0u + 2.6 + i * 0.95, n_, 1.9); tx("sched", x0u + 8.0, y0u + 2.6 + i * 0.95, f"{a_:.1f} m\u00b2", 1.9, 600, anchor="end")
tx("sched", x0u + 10, y0u + 1.3, "EQUIPMENT (placeholder footprints, verify with vendors)", 2.2, 700, "#57068c")
for i, e in enumerate(EQ):
    tx("sched", x0u + 10.3, y0u + 2.6 + i * 0.95, f"{e[0]}: {e[4]:.1f} x {e[5]:.1f} m, h {e[6]:.1f} m", 1.9)
notes = ["Plan frame: scaled from ERBC1FFSec2-MF.pdf (150.4 mm per PDF point; dimension strings and the 8.0 m column grid agree).",
         "Room arrangement follows MicroFab_Cleanroom layout.pdf (schematic, not to scale), fitted to the 10.53 x 9.10 m green box.",
         "Corridor to photolitho (area 7 side): heavy plastic drape, no door. Area 1 gowning: no door to the corridor; door / heavy plastic drape into area 2 at the end furthest from the surface profiler. Area 2 to corridor: open doorway with heavy plastic wrap at the end opposite the optical microscope. Corridor to area 3: heavy plastic drape only. The top door (area 7) is an emergency exit, push-bar, exit only.",
         "Ceiling height 3.0 m (assumed). Walls shown 0.15 m on room centrelines. Not surveyed. Not for construction."]
for i, n_ in enumerate(notes): tx("sched", x0u + 20.5, y0u + 2.6 + i * 1.2, n_, 1.6, 500, "#4b5363")

order = ["ctx", "exist", "rooms", "clr", "walls", "eq_p", "eq_m", "eq_e", "mep", "safe", "dim", "scale", "sched"]
vis_off = ("ctx", "mep")
parts = []
for k in order:
    body = "\n".join([s for s in LAY.get(k, []) if s] + TXT.get(k, []))
    style = ' style="display:none"' if k in vis_off else ""
    parts.append(f'<g inkscape:groupmode="layer" inkscape:label="{NAMES[k]}" id="mf-{k}"{style}>\n{body}\n</g>')
vb = (-70, -80, 260, 435)
svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
       f'width="{vb[2]}mm" height="{vb[3]}mm" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">\n'
       f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="#ffffff"/>\n' + "\n".join(parts) + "\n</svg>\n")
open(OUT + "MicroFab_CTP_layers.svg", "w", encoding="utf-8").write(svg)
print("svg", len(svg))
