"""EM Mat & Microscopy, ERB C1 B2 Sector 08: RM 201 + RM 202 layout (schematic).
Plan frame: x = east, y = south, metres, origin = NW corner of RM 201 as placed on the sheet.
Sources: ERBC1B1EM201_202.pdf (sheet linework, 0.1504 m per PDF point, u = page y, v = page x)
         CTP EM Mat & microscopy lab prop03 220701.svg (device footprints, 37.5 SVG units per metre).
Outputs (parent folder): EM_B2_RM201_202_3D.html, EM_B2_RM201_202_layers.svg, layout.json"""
import json, os, pickle, re
from math import hypot, cos, sin, radians, atan2

B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(B) + os.sep
S = 0.1504
PDF_ORIGIN = (11.95, 25.5)      # where RM 201's NW corner falls on the sheet (u, v in metres) -> tweak here to slide the layout
K = 37.5
WT, WH = 0.15, 3.0              # wall thickness, wall height (assumed 3.0 m, same as the Micro-fabrication CTP)
H_DEV = 1.5                     # every device drawn 1.5 m high (user)
OFFX = 3.3                      # SVG lab-relative x -> plan x (RM 201 occupies -3.3..-0.2 in SVG frame)
PARK_DY = 0.0                   # the 8 outdoor blocks move this far south so they sit beyond the sheet's wall band, in the parking area
UTX0 = 8.45 - 3.3                # west wall of the TEM utility section: the SVG puts the utility room directly left of the lab
UY = 5.97                       # partition between the Analytical & EM Lab and the TEM utility section of RM 201

sv = json.load(open(B + os.sep + "devices_svg.json"))
X0 = sv["rooms"]["mat lab"]["x0"]; Y0 = sv["rooms"]["mat lab"]["y0"]
LABX = 8.45                    # west edge of the materials lab (RM 202) in the plan frame, east of the full blue RM 201 zone
def rel(x0, y0, x1, y1, off=OFFX):
    return ((x0 - X0) / K + off, (y0 - Y0) / K, (x1 - x0) / K, (y1 - y0) / K)   # x, y, w, d
def dv(layer, i, off=LABX):
    d = [q for q in sv["devices"] if q["layer"] == layer and q["i"] == i][0]
    return rel(d["x0"], d["y0"], d["x1"], d["y1"], off)

LW, LD = round(sv["rooms"]["mat lab"]["w"], 2), round(sv["rooms"]["mat lab"]["d"], 2)   # 6.9 x 10.7
# RM 201 = the full light-blue zone of the sheet (L-shaped: 8.25 m wide, NW corner notched 2.65 x 4.2 m)
E201, NX, NY = 8.25, 2.65, 4.2
POLY201 = [(NX, 0), (E201, 0), (E201, LD), (0, LD), (0, NY), (NX, NY)]
R201 = (0.0, 0.0, E201, LD)
R202 = (LABX - 0.1, 0.0, LABX + LW, LD)
W_ALL, D_ALL = LABX + LW, LD
def parea(p): return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2
POLY202 = [(R202[0], 0), (R202[2], 0), (R202[2], LD), (R202[0], LD)]
A201, A202 = parea(POLY201), parea(POLY202)
ROOMS = [
    dict(id="r201", n="RM 201", sub="Analytical & EM Lab", r=R201, c="#38bdf8", ch=0x38bdf8, poly=POLY201, lp=(2.1, 6.0)),
    dict(id="r202", n="RM 202", sub="Analytical & Materials Lab", r=R202, c="#a78bfa", ch=0xa78bfa, poly=POLY202, lp=(11.9, 9.9)),
]
area = lambda r: (r[2] - r[0]) * (r[3] - r[1])

# ---- devices: name, room, parts[(x,y,w,d)], colour, kind
SEM, PROBE, BENCH, SCOPE, GREY = 0x0ea5e9, 0x8b5cf6, 0xf59e0b, 0x22c55e, 0x94a3b8
DEV = [
    ("Scios", "r201", [dv("Scios", 0), dv("Scios", 1), dv("Scios", 2)], SEM),
    ("TEM Talos", "r201", [(0.575, 7.125, 3.0, 3.0)], 0xf43f5e),   # 3.0 m wide x 5.0 m deep, 1.5 m high
    ("Desk 1 + monitor", "r201", [(0.075, 4.275, 0.6, 1.8), (0.2, 4.7, 0.2, 0.6)], 0x64748b),   # 0.6 m desk on the west wall, touching the north wall (notch wall), in front of Talos; monitor 0.6 m wide on it
    ("Desk 2 + monitor", "r201", [(6.4, 4.65, 1.8, 0.6), (7.0, 4.8, 0.6, 0.2)], 0x64748b),
    ("Desk 3 + monitor", "r201", [(2.725, 3.675, 1.5, 0.6), (3.225, 3.825, 0.5, 0.2)], 0x64748b),
    ("Chair", "r201", [(7.05, 5.3, 0.5, 0.5)], 0x475569),
    ("Bench 0.8 m", "r201", [(4.275, 5.97, 0.8, 4.33)], 0x94a3b8),   # right (east) of Talos, against the utility section wall

    ("Quanta", "r202", [dv("SEM", 0), dv("SEM", 1), dv("SEM", 2)], SEM),
    ("Apreo", "r202", [dv("Apreo", 0), dv("Apreo", 1), dv("Apreo", 2)], SEM),
    ("Raman", "r202", [dv("Raman", 0)], PROBE),
    ("AFM", "r202", [dv("AFM", 0)], PROBE),
    ("NanoIndent", "r202", [dv("NanoIndent", 0)], PROBE),
    ("Ellipsometer", "r202", [dv("Ellipsometer", 0)], PROBE),
    ("CPD / ACE600 / Coater / SamplePrep bench", "r202", [dv("misc", 0)], BENCH),
    ("MScope", "r202", [dv("misc", 1)], SCOPE),
    ("VScope", "r202", [dv("misc", 2)], SCOPE),
    ("Desk", "r202", [dv("James desk", 0)], GREY),
]
OFFICE = dv("mat james office", 0)   # zone only (the SVG draws it as a tinted rectangle around AFM / NanoIndent)

# ---- utilities: SVG items from the 'utilities' layer, moved outside into the parking area
UT_NAMES = {"WaterCooler": "Water cooler", "Air Comp": "Air compressor", "N2 Cyl": "N2 cylinders", "PVP w encl": "PVP pump + enclosure",
            "Batt Pack": "Battery pack", "Fridge 4C": "Fridge 4 C", "UPS": "UPS", "UPSSwitch": "UPS switch", "Chiller": "Chiller"}
ut_txt = [(t[0], (t[1] - X0) / K + LABX, (t[2] - Y0) / K) for t in sv["text"]["utilities"] if t[0] in UT_NAMES]
UTIL = []
for u in sv["util"]:
    x, y, w, d = rel(u["x0"], u["y0"], u["x1"], u["y1"], LABX)
    cx, cy = x + w / 2, y + d / 2
    best = min(ut_txt, key=lambda t: hypot(t[1] - cx, t[2] - cy), default=None)
    nm = ""   # placeholder blocks only, no names
    if x >= LABX and cy < LD: continue    # utilities rect that belongs inside the lab (none expected)
    inside = cy < LD                      # the 10 blocks drawn inside the TEM utility room stay in RM 201; the 8 below the building are outside
    UTIL.append(dict(n=nm, x=round(x, 3), y=round(y if inside else y + PARK_DY, 3), w=round(w, 3), d=round(d, 3), inside=inside))
named = [u for u in UTIL if u["n"]]
for c in sv.get("circles", []):   # the two round items in the utility room (air compressor, N2 cylinder)
    cx, cy, r = (c["cx"] - X0) / K + LABX, (c["cy"] - Y0) / K, c["r"] / K
    UTIL.append(dict(n="", x=round(cx - r, 3), y=round(cy - r, 3), w=round(2 * r, 3), d=round(2 * r, 3), inside=True, round=True))
print("utilities", len(UTIL), "inside RM 201:", sum(u["inside"] for u in UTIL), "outside:", sum(not u["inside"] for u in UTIL))

# ---- doors (assumed positions, 1.0-1.2 m): hinge p0, other jamb p1, swing n
DOORS = [
    dict(id="D201", n="RM 201 to corridor (assumed position)", p0=(4.0, 0.0), p1=(5.0, 0.0), sw=(0, -1), kind="door"),
    dict(id="DU", n="Utility room door (extreme left of its north wall, assumed position)", p0=(5.35, 5.97), p1=(6.25, 5.97), sw=(0, 1), kind="door"),
    dict(id="D202", n="RM 202 to corridor (assumed position)", p0=(12.5, 0.0), p1=(13.7, 0.0), sw=(0, -1), kind="door"),
]
DOOR = {d["id"]: d for d in DOORS}
PX = LABX - 0.1   # partition centreline between the two rooms
WALLS_DEF = [(NX, 0, PX, 0, ["D201"]), (PX, 0, W_ALL, 0, ["D202"]), (0, D_ALL, W_ALL, D_ALL, []), (0, NY, 0, D_ALL, []), (NX, 0, NX, NY, []), (0, NY, NX, NY, []),
             (W_ALL, 0, W_ALL, D_ALL, []), (PX, 0, PX, D_ALL, []), (UTX0, UY, PX, UY, ["DU"]), (UTX0, UY, UTX0, D_ALL, [])]


def wall_pieces():
    out = []
    for u0, v0, u1, v1, ids in WALLS_DEF:
        horiz = v0 == v1
        a0, a1 = (u0, u1) if horiz else (v0, v1)
        cuts = sorted(sorted([DOOR[i]["p0"][0 if horiz else 1], DOOR[i]["p1"][0 if horiz else 1]]) for i in ids)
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


def arc_pts(d, n=9):
    (x0, y0), (x1, y1) = d["p0"], d["p1"]
    w = hypot(x1 - x0, y1 - y0); ex, ey = (x1 - x0) / w, (y1 - y0) / w; nx, ny = d["sw"]
    return [(x0 + w * (cos(radians(a)) * ex + sin(radians(a)) * nx), y0 + w * (cos(radians(a)) * ey + sin(radians(a)) * ny)) for a in range(0, 91, int(90 / n))]
for d in DOORS:
    d["arc"] = arc_pts(d); d["w"] = round(hypot(d["p1"][0] - d["p0"][0], d["p1"][1] - d["p0"][1]), 2)
WALLS = wall_pieces()
# door in the partition around AFM + NanoIndent: east side, opposite the AFM, swinging inwards (west)
_afm = [d for d in DEV if d[0] == "AFM"][0][2][0]
_cy = _afm[1] + _afm[3] / 2
_yb = OFFICE[1] + OFFICE[3]   # south-east corner of the partition: door at the corner, hinge at its north end
PDOOR = dict(p0=(OFFICE[0] + OFFICE[2], round(_yb - 0.97, 3)), p1=(OFFICE[0] + OFFICE[2], round(_yb - 0.07, 3)), sw=(-1, 0), w=0.9)
PDOOR["arc"] = arc_pts(PDOOR)

# ---- fit check against the PDF walls: devices crossing the partition or leaving the rooms
issues = []
for nm, room, parts, ch in DEV:
    r = ROOMS[0]["r"] if room == "r201" else ROOMS[1]["r"]
    for (x, y, w, d) in parts:
        if room == "r201" and x < NX - 0.1 and y < NY + 0.1: issues.append((nm, round(x, 2), round(y, 2), round(x + w, 2), round(y + d, 2), "in the NW notch (outside the blue zone)"))
        TOL = 0.1   # SVG drawing tolerance (the SVG is traced from an image, +/- 10 cm)
        if x < r[0] + WT / 2 - TOL or y < r[1] + WT / 2 - TOL or x + w > r[2] - WT / 2 + TOL or y + d > r[3] - WT / 2 + TOL:
            issues.append((nm, round(x, 2), round(y, 2), round(x + w, 2), round(y + d, 2), "touches / crosses its room wall"))
for i in issues: print("FIT", i)

# ------------------------------------------------------------------ sheet underlay (PDF linework) in the plan frame
items = pickle.load(open(B + os.sep + "items.pkl", "rb"))
def P(p): return (p[1] * S - PDF_ORIGIN[0], p[0] * S - PDF_ORIGIN[1])


def build_context():
    win = (-9.0, -9.0, 27.0, 27.0)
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
                if L > 3.0 and (abs(u1 - u0) < 0.03 * L or abs(v1 - v0) < 0.03 * L): dropped += 1; continue
            d = ""
            for k in cm:
                if k[0] == "Z": d += "Z"
                else: d += k[0] + " ".join(f"{f(u)},{f(v)}" for u, v in [P(p) for p in k[1:]])
            strokes.append(d)
        else:
            if c not in ((0.86, 0.86, 0.86), (0.73, 0.73, 0.73), (0.69, 0.92, 1.0), (1.0, 0.8, 0.8), (0.85, 0.93, 0.87)): continue
            d = ""
            for k in cm:
                if k[0] == "Z": d += "Z"
                else: d += k[0] + " ".join(f"{f(u)},{f(v)}" for u, v in [P(p) for p in k[1:]])
            fills.append((c, d + "Z"))
    print("context strokes", len(strokes), "fills", len(fills), "dropped long lines", dropped)
    pal = {(0.69, 0.92, 1.0): "#bae6fd", (1.0, 0.8, 0.8): "#fecaca", (0.85, 0.93, 0.87): "#d1fae5"}
    return dict(bounds=list(win), stroke=" ".join(strokes),
                fill=" ".join(d for c, d in fills if c in ((0.86, 0.86, 0.86), (0.73, 0.73, 0.73))),
                zones=[dict(c=pal[c], d=d) for c, d in fills if c in pal])


CTX = build_context()

# ------------------------------------------------------------------ JSON for the 3D viewer
dims = [[0.12, D_ALL - 0.3, R201[2] - 0.12, D_ALL - 0.3, f"{R201[2]:.2f} m"], [LABX + 0.12, 0.3, W_ALL - 0.12, 0.3, f"{LW:.1f} m"],
        [0.3, NY + 0.12, 0.3, D_ALL - 0.12, f"{D_ALL - NY:.1f} m"]]
WALK = (3.575, 5.3, 4.275, 10.3)   # walkway between TEM Talos and the bench
PARK = (-1.0, 10.85, W_ALL + 1.0, 13.1)   # the hatched (shaded) band along the south wall on the sheet
UTSEC = (UTX0, UY, E201, D_ALL)
G = dict(W=W_ALL, H=D_ALL, WT=WT, WH=WH, hd=H_DEV, rooms=[dict(id=r["id"], n=r["n"], sub=r["sub"], r=list(r["r"]), ch=r["ch"], a=round(parea(r["poly"]), 1), poly=[list(p) for p in r["poly"]], lp=list(r["lp"])) for r in ROOMS],
         walls=WALLS, doors=[dict(d) for d in DOORS],
         dev=[dict(n=n, room=rm, parts=[[round(v, 3) for v in p] for p in parts], ch=ch) for n, rm, parts, ch in DEV],
         office=[round(v, 3) for v in OFFICE], util=UTIL, utsec=list(UTSEC), walk=list(WALK), pdoor=PDOOR, hgt={"Bench 0.8 m": 0.9, "Desk 1 + monitor": 0.75, "Desk 2 + monitor": 0.75, "Desk 3 + monitor": 0.75, "Chair": 0.9}, phgt={"Desk 1 + monitor": [0.75, 1.25], "Desk 2 + monitor": [0.75, 1.25], "Desk 3 + monitor": [0.75, 1.25]}, park=list(PARK), dims=dims, ctx=CTX, pdf_origin=PDF_ORIGIN)
json.dump({k: v for k, v in G.items() if k != "ctx"}, open(B + os.sep + "layout.json", "w"), indent=1)
print("rooms", {r["id"]: round(parea(r["poly"]), 1) for r in ROOMS}, "outer", round(W_ALL * D_ALL, 1))

tpl = open(B + os.sep + "em_tpl.html", encoding="utf-8").read()
three = open(B + os.sep + "three.min.js", encoding="utf-8").read()
orbit = open(B + os.sep + "OrbitControls.js", encoding="utf-8").read()
html = tpl.replace("/*THREE*/", three).replace("/*ORBIT*/", orbit).replace("/*DATA*/", json.dumps(G, separators=(",", ":")))
open(OUT + "EM_B2_RM201_202_3D.html", "w", encoding="utf-8").write(html)
print("3D html", len(html))

# ------------------------------------------------------------------ layered SVG (Inkscape)
U = 10
def esc(s): return s.replace("&", "&amp;")
def X(x): return round(x * U, 2)
LAY = {}; TXT = {}
def add(l, s): LAY.setdefault(l, []).append(s)
def txt(l, u, v, lines, size=2.6, fill="#161a22", anchor="middle", weight=600):
    if isinstance(lines, str): lines = [lines]
    x, y = X(u), X(v); dy = size * 1.15; y0 = y - (len(lines) - 1) * dy / 2 + size * 0.35
    sp = "".join(f'<tspan x="{x}" y="{y0 + i * dy:.2f}">{esc(t)}</tspan>' for i, t in enumerate(lines))
    halo = "" if fill in ("#fff", "#ffffff") else f' stroke="#fff" stroke-width="{size * .5:.2f}" paint-order="stroke" stroke-linejoin="round"'
    TXT.setdefault(l, []).append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-family="Segoe UI, Arial, sans-serif" font-weight="{weight}"{halo}>{sp}</text>')
def rect(l, u0, v0, u1, v1, fill="none", fo=1, stroke="#334155", sw=0.8, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(l, f'<rect x="{X(u0)}" y="{X(v0)}" width="{X(u1 - u0)}" height="{X(v1 - v0)}" fill="{fill}" fill-opacity="{fo}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
def line(l, pts, stroke, sw=0.6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(l, '<path d="M' + " L".join(f"{X(u)},{X(v)}" for u, v in pts) + f'" fill="none" stroke="{stroke}" stroke-width="{sw}"{d} stroke-linejoin="round" stroke-linecap="round"/>')
def hexs(c): return "#%06x" % c
def tx(l, u, v, s, size=1.9, w=500, fill="#161a22", anchor="start"):
    TXT.setdefault(l, []).append(f'<text x="{X(u)}" y="{X(v)}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" font-family="Segoe UI, Arial, sans-serif">{esc(s)}</text>')

NAMES = {
    "ctx": "00 Context - sheet linework (ERBC1B1EM201_202)", "park": "01 Utility placeholder blocks: parking area (8) + RM 201 section (12)",
    "rooms": "02 Rooms RM 201 / RM 202", "walls": "03 Walls and doors", "d201": "04 Devices - RM 201", "d202": "05 Devices - RM 202",
    "dim": "06 Dimensions", "scale": "07 Scale bar", "sched": "08 Schedule + notes", "lbl": "09 Room label RM 201 (top)",
}
add("ctx", f'<path d="{CTX["fill"]}" fill="#e5e7eb" fill-opacity="0.9" stroke="#9ca3af" stroke-width="0.2"/>')
for z in CTX["zones"]: add("ctx", f'<path d="{z["d"]}" fill="{z["c"]}" fill-opacity="0.6" stroke="none"/>')
add("ctx", f'<path d="{CTX["stroke"]}" fill="none" stroke="#6b7280" stroke-width="0.25" stroke-linejoin="round"/>')
# parking + utilities
rect("park", *PARK, fill="#d1d5db", fo=0.35, stroke="#6b7280", sw=0.6, dash="4 2")
txt("park", (PARK[0] + PARK[2]) / 2, PARK[3] + 0.8, "Parking area (outside), shaded band along the wall: 8 utility placeholder blocks", 1.9, "#374151")
for u in UTIL:
    if u.get("round"): add("park", f'<circle cx="{X(u["x"] + u["w"] / 2)}" cy="{X(u["y"] + u["d"] / 2)}" r="{X(u["w"] / 2)}" fill="#fed7aa" fill-opacity="0.9" stroke="#c2410c" stroke-width="0.5"/>')
    else: rect("park", u["x"], u["y"], u["x"] + u["w"], u["y"] + u["d"], fill="#fed7aa", fo=0.9, stroke="#c2410c", sw=0.5)
    if False: txt("park", u["x"] + u["w"] / 2, u["y"] - 0.35, u["n"].split(" ", 1) if len(u["n"]) > 10 else [u["n"]], 1.1, "#9a3412", weight=700)
# rooms
rect("rooms", *UTSEC, fill="#9ca3af", fo=0.22, stroke="#6b7280", sw=0.5, dash="2 1.4")
txt("rooms", (UTSEC[0] + UTSEC[2]) / 2, UTSEC[1] + 0.5, ["RM 201 utility section", f"{sum(u['inside'] for u in UTIL)} placeholder blocks"], 1.2, "#374151", weight=600)
for r in ROOMS:
    u0, v0, u1, v1 = r["r"]
    add("rooms", '<path d="M' + " L".join(f"{X(a)},{X(b)}" for a, b in r["poly"]) + f'Z" fill="{r["c"]}" fill-opacity="0.18" stroke="none"/>')
    if r["id"] == "r201":   # on its own top layer, in the open space above the TEM Talos
        txt("lbl", r["lp"][0], r["lp"][1], [r["n"], r["sub"], f"{parea(r['poly']):.1f} m²", f"{u1 - u0:.2f} x {v1 - v0:.1f} m"], 1.7, "#0f172a")
    else:
        txt("rooms", (u0 + u1) / 2, v1 - 0.9, [r["n"], r["sub"], f"{parea(r['poly']):.1f} m²"], 1.9, "#0f172a")
rect("rooms", OFFICE[0], OFFICE[1], OFFICE[0] + OFFICE[2], OFFICE[1] + OFFICE[3], fill="#b85740", fo=0.12, stroke="#b45309", sw=0.5, dash="2 1.4")
txt("rooms", OFFICE[0] + OFFICE[2] - 0.9, OFFICE[1] + OFFICE[3] - 0.35, "office zone (SVG)", 1.1, "#b45309", weight=500)
# walls + doors
for u0, v0, u1, v1 in WALLS:
    horiz = v0 == v1
    if horiz: rect("walls", u0, v0 - WT / 2, u1, v0 + WT / 2, fill="#334155", stroke="none", sw=0)
    else: rect("walls", u0 - WT / 2, v0, u0 + WT / 2, v1, fill="#334155", stroke="none", sw=0)
for d in DOORS:
    p0, p1, n, w = d["p0"], d["p1"], d["sw"], d["w"]
    add("walls", f'<path d="M{X(p0[0])},{X(p0[1])} L{X(p1[0])},{X(p1[1])}" stroke="#ffffff" stroke-width="{WT * U + 0.8:.1f}"/>')
    line("walls", [p0, (p0[0] + w * n[0], p0[1] + w * n[1])], "#475569", 0.7)
    line("walls", d["arc"], "#475569", 0.4, dash="1.2 1")
    cu, cv = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    txt("walls", cu, cv - 1.5, [d["id"], "(assumed)"], 1.3, "#475569")
# devices
for nm, room, parts, ch in DEV:
    l = "d201" if room == "r201" else "d202"; col = hexs(ch)
    for k, (x, y, w, d) in enumerate(parts):
        rect(l, x, y, x + w, y + d, fill="#ffffff" if k == 0 else col, fo=0.92 if k == 0 else 0.35, stroke=col, sw=0.9 if k == 0 else 0.5)
    x, y, w, d = parts[0]
    words = nm.split(" / ") if " / " in nm else (nm.split(" ", 1) if len(nm) > 12 and " " in nm else [nm])
    if not nm.startswith(("Desk", "Chair", "Bench")): txt(l, x + w / 2, y + d / 2, words, 1.3 if len(nm) > 14 else 1.8, col, weight=700)   # furniture: drawing only, no label
rect("d201", *WALK, fill="#fde68a", fo=0.35, stroke="#b45309", sw=0.5, dash="2 1.4")

p0_, p1_ = PDOOR["p0"], PDOOR["p1"]   # partition door: leaf + swing arc (inwards)
add("walls", f'<path d="M{X(p0_[0])},{X(p0_[1])} L{X(p1_[0])},{X(p1_[1])}" stroke="#ffffff" stroke-width="1.4"/>')
line("walls", [p0_, (p0_[0] + PDOOR["w"] * PDOOR["sw"][0], p0_[1] + PDOOR["w"] * PDOOR["sw"][1])], "#475569", 0.7)
line("walls", PDOOR["arc"], "#475569", 0.4, dash="1.2 1")
# dimensions
for u0, v0, u1, v1, t in dims:
    line("dim", [(u0, v0), (u1, v1)], "#2563eb", 0.4)
    txt("dim", (u0 + u1) / 2 + (0.45 if u0 == u1 else 0), (v0 + v1) / 2 + (0 if u0 == u1 else -0.2), t, 1.4, "#2563eb")
line("dim", [(0, D_ALL + 0.6), (W_ALL, D_ALL + 0.6)], "#dc2626", 0.6); txt("dim", W_ALL / 2, D_ALL + 1.0, f"{W_ALL:.1f} m", 2.0, "#dc2626")
line("dim", [(W_ALL + 0.6, 0), (W_ALL + 0.6, D_ALL)], "#dc2626", 0.6); txt("dim", W_ALL + 1.5, D_ALL / 2, f"{D_ALL:.1f} m", 2.0, "#dc2626")
sb0, sbv = 2.0, 22.5
for k in range(5):
    rect("scale", sb0 + k, sbv, sb0 + k + 1, sbv + 0.25, fill="#161a22" if k % 2 == 0 else "#ffffff", stroke="#161a22", sw=0.5)
for m_ in range(6): txt("scale", sb0 + m_, sbv + 0.9, str(m_) + (" m" if m_ == 5 else ""), 1.5)
txt("scale", sb0 + 2.5, sbv - 0.5, "Scale bar 5 m (1 m = 10 units, 1:100 at mm)", 1.5)
# schedule
x0u, y0u = 19.0, 0.0
tx("sched", x0u, y0u, "EM Mat & Microscopy, ERB C1 B2: RM 201 + RM 202 (schematic)", 2.6, 700)
tx("sched", x0u, y0u + 1.3, "AREA SCHEDULE", 2.0, 700, "#57068c")
for i, (n_, a_) in enumerate([("RM 201 Analytical & EM Lab (blue zone)", A201), ("RM 202 Analytical & Materials Lab", A202), ("Total (RM 201 + RM 202)", A201 + A202)]):
    tx("sched", x0u + 0.3, y0u + 2.6 + i * 0.95, n_, 1.7); tx("sched", x0u + 9.0, y0u + 2.6 + i * 0.95, f"{a_:.1f} m²", 1.7, 600, anchor="end")
tx("sched", x0u, y0u + 6.0, "DEVICES (footprints from the SVG, all drawn 1.5 m high)", 2.0, 700, "#57068c")
for i, (nm, room, parts, ch) in enumerate(DEV):
    x, y, w, d = parts[0]
    tx("sched", x0u + 0.3, y0u + 7.2 + i * 0.95, f"{'RM 201' if room == 'r201' else 'RM 202'}: {nm}: {w:.2f} x {d:.2f} m", 1.7)
tx("sched", x0u, y0u + 7.2 + len(DEV) * 0.95 + 0.6, f"UTILITIES: {sum(u['inside'] for u in UTIL)} placeholder blocks in the RM 201 utility section, {sum(not u['inside'] for u in UTIL)} in the parking area, no routing", 2.0, 700, "#57068c")
notes = ["Plan frame: scaled from ERBC1B1EM201_202.pdf (0.1504 m per PDF point, as in the Micro-fabrication sheet).",
         "RM 201 covers the whole light-blue zone of the sheet (L-shaped, 8.25 m wide, notched 2.65 x 4.2 m at the NW corner). The Scios room and the utility section are placed as drawn in the SVG (left of the materials lab, east part of RM 201); the materials lab (RM 202) sits east of the blue zone. "
         "Rooms and devices come from 'CTP EM Mat & microscopy lab prop03 220701.svg' (37.5 SVG units per metre): RM 201 is the Analytical & EM Lab (Scios), RM 202 the Analytical & Materials Lab.",
         f"The SVG block is placed rigidly with RM 201's NW corner at PDF metres u={PDF_ORIGIN[0]}, v={PDF_ORIGIN[1]}; the sheet's own walls differ slightly, so check on site.",
         f"Utilities are placeholder blocks only, no routing, placed as in the SVG: {sum(u['inside'] for u in UTIL)} in the utility section of RM 201 (10 rectangles + the air compressor and N2 cylinder circles), {sum(not u['inside'] for u in UTIL)} outside in the parking area. The utility section has no door shown.",
         "One door per room on the corridor wall (positions assumed); no door between the rooms. Wall height 3.0 m assumed. Not surveyed, not for construction."]
for i, n_ in enumerate(notes): tx("sched", x0u, y0u + 28.5 + i * 1.2, n_, 1.4, 500, "#4b5363")

order = ["ctx", "park", "rooms", "walls", "d201", "d202", "dim", "scale", "sched", "lbl"]
vis_off = ("ctx",)
parts = []
for k in order:
    body = "\n".join([s for s in LAY.get(k, []) if s] + TXT.get(k, []))
    style = ' style="display:none"' if k in vis_off else ""
    parts.append(f'<g inkscape:groupmode="layer" inkscape:label="{NAMES[k]}" id="em-{k}"{style}>\n{body}\n</g>')
vb = (-90, -90, 700, 420)
svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
       f'width="{vb[2]}mm" height="{vb[3]}mm" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">\n'
       f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="#ffffff"/>\n' + "\n".join(parts) + "\n</svg>\n")
open(OUT + "EM_B2_RM201_202_layers.svg", "w", encoding="utf-8").write(svg)
print("svg", len(svg))
