"""Append cleanroom / TEM / SEM layout layers to the C1 Void layered SVG.
Frame: s = distance along the 31.54 m north wall from its west end, t = depth into the room (south).
Re-runnable: everything between LAYOUT-BEGIN / LAYOUT-END markers is replaced."""
import re, sys
from math import hypot, cos, sin, radians, atan2, degrees
from statistics import mean
from pypdf import PdfReader
from pypdf.generic import ContentStream

D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/"
SVGF = D + "C1_Void_380m2_layers.svg"
PDF = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/2601209-Campus Research Opportunity Spaces.pdf"
A = (-15.724, 5.275)
ANG = 12.4758
ux, uy = cos(radians(ANG)), sin(radians(ANG))
SC = 17.169513914538324


def P(s, t):
    x = A[0] + s * ux + t * uy
    y = A[1] + s * uy - t * ux
    return (round(10 * x, 2), round(-10 * y, 2))


def inv(x, y):
    dx, dy = x - A[0], y - A[1]
    return (dx * ux + dy * uy, dx * uy - dy * ux)


# ---- page-5 polygon -> (s,t)
pg = PdfReader(PDF).pages[4]
v = list(map(float, pg["/Annots"][4].get_object()["/Vertices"]))
pp = list(zip(v[::2], v[1::2]))
PCX, PCY = mean(x for x, y in pp), mean(y for x, y in pp)
M = lambda X, Y: (((X * .12 + 144.02) - PCX) / SC, ((Y * .12 + 134.46) - PCY) / SC)
POLY = [inv(((x - PCX) / SC), ((y - PCY) / SC)) for x, y in pp]


def inside(pt, poly=None):
    poly = poly or POLY
    x, y = pt
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))) / 2)


def tb(s):  # south boundary depth at s (first crossing from t=6 downward)
    best = None
    for i in range(len(POLY)):
        a, b = POLY[i], POLY[(i + 1) % len(POLY)]
        if (a[0] - s) * (b[0] - s) <= 0 and a[0] != b[0]:
            t = a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0])
            if t > 6.5:
                best = t if best is None else max(best, t)
    return best


# ---- EM east edge so that the EM allocation is 150 m2
def em_poly(xE):
    return [(0, 0), (xE, 0), (xE, tb(xE)), (6.14, 11.97), POLY[9], POLY[10], POLY[11]]


lo, hi = 8.0, 14.0
for _ in range(40):
    mid = (lo + hi) / 2
    if area(em_poly(mid)) < 150: lo = mid
    else: hi = mid
XE = round(lo, 2)
EMP = em_poly(XE)
E = round(XE - 0.2, 2)  # interior east edge of the EM rooms
SP0 = round(XE + 0.1, 2); SP1 = round(SP0 + 1.8, 2); SPM = (SP0 + SP1) / 2
SH0 = round(SP1 + 0.2, 2)
print("EM east edge", XE, "area", round(area(EMP), 1), "spine", SP0, SP1, "shared rooms from", SH0)

REC = dict(rooms=[], tools=[])
L = {}  # layer id -> list of svg strings
TT = {}  # texts, drawn on top of each layer's shapes
SLATE = "#334155"


def f2(x): return f"{x:.2f}".rstrip("0").rstrip(".")


def pathd(pts, close=True):
    return "M" + " L".join(f"{x:g},{y:g}" for x, y in (P(*p) for p in pts)) + (" Z" if close else "")


def shape(layer, pts, fill="none", fo=1.0, stroke=SLATE, sw=1.4, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    L[layer].append(f'<path d="{pathd(pts)}" fill="{fill}" fill-opacity="{fo}" stroke="{stroke}" stroke-width="{sw}"{d} stroke-linejoin="round"{extra}/>')


def rect(layer, s0, t0, s1, t1, **kw):
    shape(layer, [(s0, t0), (s1, t0), (s1, t1), (s0, t1)], **kw)


def poly_line(layer, pts, stroke, sw=0.8, dash=None, arrow=False, op=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    L[layer].append(f'<path d="{pathd(pts, False)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{op}"{d} stroke-linejoin="round" stroke-linecap="round"/>')
    if arrow:
        (xa, ya), (xb, yb) = P(*pts[-2]), P(*pts[-1])
        a = atan2(yb - ya, xb - xa)
        h = 3.2
        p1 = (xb - h * cos(a - .45), yb - h * sin(a - .45)); p2 = (xb - h * cos(a + .45), yb - h * sin(a + .45))
        L[layer].append(f'<path d="M{xb:g},{yb:g} L{p1[0]:.2f},{p1[1]:.2f} L{p2[0]:.2f},{p2[1]:.2f} Z" fill="{stroke}"/>')


def text(layer, s, t, lines, size=2.8, fill="#161a22", anchor="middle", weight=600, dy=None):
    if isinstance(lines, str): lines = [lines]
    x, y = P(s, t)
    dy = dy or size * 1.15
    y0 = y - (len(lines) - 1) * dy / 2 + size * 0.35
    spans = "".join(f'<tspan x="{x:g}" y="{y0 + i * dy:.2f}">{l}</tspan>' for i, l in enumerate(lines))
    TT.setdefault(layer, []).append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-family="Segoe UI, Arial, sans-serif" font-weight="{weight}" stroke="#fff" stroke-width="{size * .5:.2f}" paint-order="stroke" stroke-linejoin="round">{spans}</text>')


def circle(layer, s, t, r_m, **kw):
    x, y = P(s, t)
    a = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    L[layer].append(f'<circle cx="{x:g}" cy="{y:g}" r="{r_m * 10:g}" {a}/>')


def tool(layer, name, s0, t0, w, d, color, clr=0.0, reserve=False, size=2.1, sub=None):
    REC['tools'].append(dict(layer=layer, n=name.replace('|', ' '), s0=s0, t0=t0, w=w, d=d, color=color, reserve=reserve))
    if clr:
        rect(layer, s0 - clr, t0 - clr, s0 + w + clr, t0 + d + clr, fill="none", stroke=color, sw=0.45, dash="2 1.4", extra=' stroke-opacity="0.8"')
    rect(layer, s0, t0, s0 + w, t0 + d, fill="#ffffff", fo=0.92, stroke=color, sw=0.9, dash="2 1" if reserve else None)
    lines = name.split("|") + ([sub] if sub else [])
    text(layer, s0 + w / 2, t0 + d / 2, lines, size=size, weight=700, fill=color)


def check_in(name, s0, t0, s1, t1):
    ok = all(inside(p) for p in [(s0, t0 + .01), (s1, t0 + .01), (s0, t1), (s1, t1)] if p[1] > 0.05) or False
    pts = [(s0 + .02, t0 + .02), (s1 - .02, t0 + .02), (s1 - .02, t1 - .02), (s0 + .02, t1 - .02)]
    bad = [p for p in pts if not inside((p[0], max(p[1], 0.03)))]
    if bad: print("  !! outside void:", name, [(round(a, 2), round(b, 2)) for a, b in bad])


def room(layer, name, s0, t0, s1, t1, fill, sub=None, fo=0.16, size=2.8, dash=None, stroke=SLATE, sw=1.3, label=True, ly=None):
    check_in(name, s0, t0, s1, t1)
    REC['rooms'].append(dict(layer=layer, n=name.replace('|', ' '), s0=s0, t0=t0, s1=s1, t1=t1, fill=fill, label=label))
    rect(layer, s0, t0, s1, t1, fill=fill, fo=fo, stroke=stroke, sw=sw, dash=dash)
    if label:
        a = (s1 - s0) * (t1 - t0)
        lines = name.split("|") + ([sub] if sub else [])
        lines.append(f"{a:.1f} m&#178;")
        text(layer, (s0 + s1) / 2, ly if ly is not None else (t0 + t1) / 2, lines, size=size, fill="#0f172a")
    return (s1 - s0) * (t1 - t0)


def door(layer, p0, p1, n, label=None, color="#475569", lab_at=None):
    """hinge p0, other jamb p1, swing direction n (unit, in s,t)."""
    w = hypot(p1[0] - p0[0], p1[1] - p0[1])
    d = ((p1[0] - p0[0]) / w, (p1[1] - p0[1]) / w)
    X0, X1 = P(*p0), P(*p1)
    L[layer].append(f'<path d="M{X0[0]:g},{X0[1]:g} L{X1[0]:g},{X1[1]:g}" stroke="#ffffff" stroke-width="3" stroke-linecap="butt"/>')
    leaf = (p0[0] + w * n[0], p0[1] + w * n[1])
    pts = [(p0[0] + w * (cos(radians(a)) * d[0] + sin(radians(a)) * n[0]), p0[1] + w * (cos(radians(a)) * d[1] + sin(radians(a)) * n[1])) for a in range(0, 91, 10)]
    poly_line(layer, [p0, leaf], color, 0.7)
    poly_line(layer, pts, color, 0.4, dash="1.2 1")
    if label:
        ls, lt = lab_at or (leaf[0] + n[0] * .5, leaf[1] + n[1] * .5)
        text(layer, ls, lt, label, size=2.1, fill=color, weight=700)


# =============================================================== layers
for k in ("l20", "l21", "l22", "l23", "l24", "l25", "l26", "l27", "l28", "l0", "l01d"):
    L[k] = []
NAMES = {
    "l0": "00 Context - page 5 building linework (existing walls)",
    "l01d": "01d Existing wall + columns (page 5)",
    "l20": "20 Zoning - allocation (EM 150 m2, cleanroom 100 m2)",
    "l21": "21 Cleanroom (E-beam, litho, process, gowning)",
    "l22": "22 Cleanroom - future equipment cluster",
    "l23": "23 TEM suite (KRIOS, SPECTRA ULTRA, TALOS, cryo prep)",
    "l24": "24 SEM suite (SCIOS 1, SCIOS 3, APREO)",
    "l25": "25 Shared - spine, entrance, gas, chemicals, service corridors",
    "l26": "26 Safety - exits, doors, showers, eyewash, egress, detection",
    "l27": "27 MEP schematic - HVAC, exhaust, gases, power",
    "l28": "28 Area schedule + notes",
}
SCHED = []  # (zone, room, m2)

# ---------------- 00 context: page-5 linework inside the area
ap = pg["/Annots"][3].get_object()["/AP"]["/N"].get_object()
ops = ContentStream(ap, pg.pdf).operations
stack = [1.0]; scale = 1.0; col = None; cur = []; wall = []; fills = []
BOX = (-36, -26, 30, 22)  # model metres, y up
for a, o in ops:
    if o == b"q": stack.append(scale)
    elif o == b"Q": scale = stack.pop() if stack else 1.0
    elif o == b"cm": scale *= float(a[0])
    elif o == b"RG": col = round(float(a[0]), 2)
    elif o == b"m": cur = [(float(a[0]), float(a[1]))]
    elif o == b"l": cur.append((float(a[0]), float(a[1])))
    elif o in (b"S", b"f*", b"f", b"s"):
        if abs(scale - 0.12) < 1e-3 and len(cur) > 1:
            pts = [M(x, y) for x, y in cur]
            if all(BOX[0] < x < BOX[2] and BOX[1] < y < BOX[3] for x, y in pts):
                d = "M" + " L".join(f"{round(10 * x, 1):g},{round(-10 * y, 1):g}" for x, y in pts)
                if o == b"S" and col == 0.5: wall.append(d)
                elif o in (b"f*", b"f"): fills.append(d + " Z")
        cur = []
L["l0"].append(f'<path d="{" ".join(fills)}" fill="#e5e7eb" fill-opacity="0.9" stroke="#9ca3af" stroke-width="0.2"/>')
L["l0"].append(f'<path d="{" ".join(wall)}" fill="none" stroke="#6b7280" stroke-width="0.35" stroke-linejoin="round"/>')
print("context paths", len(wall), len(fills))

# ---------------- 01d existing wall + columns
WALL = (16.9, 6.2, 31.5, 6.6)
rect("l01d", *WALL, fill="#9ca3af", fo=0.85, stroke="#4b5563", sw=0.8)
for i in range(int((WALL[2] - WALL[0]) / 0.6)):  # hatch
    a = WALL[0] + 0.3 + i * 0.6
    poly_line("l01d", [(a, 6.6), (a + 0.4, 6.2)], "#4b5563", 0.3)
poly_line("l01d", [(14.5, 6.23), (16.9, 6.23)], "#4b5563", 0.8, dash="3 1.6")
text("l01d", 24.2, 6.4 + 0.0, "EXISTING WALL (page 5)", size=2.0, fill="#374151")
text("l01d", 15.7, 5.75, "beam / soffit line?", size=1.8, fill="#4b5563", weight=500)
for nm, s, t, w, d in [("COL", 7.6, 6.1, 1.2, .75), ("COL", 17.14, 6.78, 1.2, .76), ("COL", 31.0, 11.2, 1.0, 1.0), ("COL", 23.1, 9.73, 1.5, .41)]:
    rect("l01d", s - w / 2, t - d / 2, s + w / 2, t + d / 2, fill="#374151", fo=0.9, stroke="#111827", sw=0.6)
    text("l01d", s, t - d / 2 - 0.5, nm, size=1.8, fill="#374151")
text("l01d", 16, 14.6, "Wall and columns read from the page 5 markup; verify against the survey.", size=2.0, fill="#6b7280", weight=500)

# ---------------- 20 allocation
shape("l20", EMP, fill="#7c3aed", fo=0.07, stroke="#7c3aed", sw=1.8, dash="6 3")
text("l20", 3.0, 8.6, ["EM ALLOCATION", f"{area(EMP):.0f} m&#178; (max 150)"], size=3.2, fill="#6d28d9")
CRP = [(17.1, 0), (31.5, 0), (31.5, 6.2), (22.1, 6.2), (22.1, 6.8), (22.1, 10.5), (19.3, 10.5), (19.3, 6.8), (19.3, 6.2), (17.1, 6.2)]
shape("l20", CRP, fill="#0284c7", fo=0.07, stroke="#0284c7", sw=1.8, dash="6 3")
text("l20", 24.5, 8.2, ["CLEANROOM ALLOCATION", f"{14.4*6.2+(22.1-19.3)*(10.5-6.8):.0f} m&#178; (max 100)"], size=3.0, fill="#0369a1")
SHP = [(XE, 0), (17.1, 0), (17.1, 6.2), (19.3, 6.2), (19.3, 10.5), (22.1, 10.5), (22.1, 6.2), (31.5, 6.2)]
SCHED.append(("Zoning", "EM allocation (SEM + TEM + corridors)", area(EMP)))
SCHED.append(("Zoning", "Cleanroom allocation (bay + gowning/buffer)", 14.4*6.2+(22.1-19.3)*(10.5-6.8)))
print("cleanroom alloc", round(area(CRP), 1))

# ---------------- 24 SEM suite
Lr = "l24"
rect(Lr, 0.2, 0.2, E, 5.75, fill="#0e9aa7", fo=0.05, stroke="#0e9aa7", sw=0.8, dash="5 2")
room(Lr, "W egress passage", 0.2, 1.4, 1.4, 5.75, "#10b981", fo=0.14, size=1.9, label=False)
text(Lr, 0.8, 3.4, ["W", "egress"], size=1.7)
a = room(Lr, "SEM service corridor|(chillers, racks)", 1.4, 0.2, E, 1.4, "#94a3b8", size=1.9, label=False)
text(Lr, (1.4 + E) / 2, 0.8, "SEM technical service corridor", size=2.0)
w = round((E - 1.6 - 0.4) / 3, 2)
for i, nm in enumerate(["SCIOS 1", "SCIOS 3", "APREO"]):
    s0 = 1.6 + i * (w + .2)
    ar = room(Lr, nm + " room", s0, 1.6, s0 + w, 4.25, "#0e9aa7", fo=0.14, size=2.3, ly=1.95)
    SCHED.append(("SEM", nm + " room", ar))
    tool(Lr, nm, s0 + .5, 2.3, w - 1.0, 1.1, "#0e7490", clr=0.6, size=2.0, sub="(verify envelope)")
    rect(Lr, s0 + w - .7, 3.55, s0 + w - .1, 4.1, fill="#e2e8f0", stroke="#64748b", sw=0.5)  # rack
room(Lr, "Operator corridor", 1.4, 4.45, E, 5.75, "#a78bfa", fo=0.12, size=2.0, label=False)
text(Lr, (1.4 + E) / 2, 5.1, "Operator corridor + SEM workstations", size=2.0)
for i in range(3):
    s0 = 1.6 + i * (w + .2)
    rect(Lr, s0 + w / 2 - .6, 4.55, s0 + w / 2 + .6, 5.15, fill="#ddd6fe", stroke="#6d28d9", sw=0.5)
SCHED.append(("SEM", "SEM service corridor", (E - 1.4) * 1.2))
SCHED.append(("SEM", "Operator corridor", (E - 1.4) * 1.3))
SCHED.append(("SEM", "West egress passage", 1.2 * 5.55))

# ---------------- 23 TEM suite
Lr = "l23"
TT0, TT1 = 6.45, 10.7
tems = [("KRIOS", -1.5, 3.2, "KRIOS", 2.8, 2.4, 6.9), ("SPECTRA|ULTRA", 3.4, 7.3, "SPECTRA ULTRA", 2.4, 2.2, TT0), ("TALOS", 7.5, E, "TALOS", 2.0, 1.9, TT0)]
for lab, s0, s1, nm, tw, td, t0 in tems:
    ar = room(Lr, nm + " room", s0, t0, s1, TT1, "#57068c", fo=0.12, size=2.3, ly=t0 + .6 if t0 > 6.5 else TT0 + .6)
    SCHED.append(("TEM", nm + " room", ar))
    cs, ct = (s0 + s1) / 2, (t0 + TT1) / 2 + .4
    tool(Lr, lab, cs - tw / 2, ct - td / 2, tw, td, "#57068c", clr=0.8, size=2.0, sub="(verify envelope)")
    rect(Lr, s1 - .75, t0 + 0.75 if False else TT1 - .85, s1 - .15, TT1 - .15, fill="#e2e8f0", stroke="#64748b", sw=0.5)  # services rack
room(Lr, "TEM service corridor", -1.5, 10.9, E, 11.9, "#94a3b8", fo=0.2, size=2.0, label=False)
text(Lr, 4.4, 11.4, "TEM technical service corridor (cabinets, LN2 line, chillers' pipes)", size=1.9)
SCHED.append(("TEM", "TEM service corridor", (E + 1.5) * 1.0))
rect(Lr, -1.5, 5.75, E, 6.45, fill="#6b7280", fo=0.1, stroke="#6b7280", sw=0.6, dash="3 1.5")
text(Lr, 3.2, 6.1, "column line / beam zone (partition + pier at COL s 7.6)", size=1.6, fill="#4b5563", weight=500)
# TEM operator stations on the north side of each room
for lab, s0, s1, nm, tw, td, t0 in tems:
    rect(Lr, s0 + .3, t0 + .15 + (0 if t0 < 6.5 else .0) + (0.5 if t0 > 6.5 else 0), s0 + 1.1, t0 + .75 + (0.5 if t0 > 6.5 else 0), fill="#ddd6fe", stroke="#6d28d9", sw=0.4)
# cryo prep
CP = (SH0, 6.8, 17.0, 9.2)
ar = room(Lr, "CRYO PREP*", *CP, "#f59e0b", fo=0.2, size=2.3, ly=7.5)
SCHED.append(("TEM", "Cryo prep (LN2 dewar, O2 monitor, eyewash)", ar))
rect(Lr, CP[0] + .3, 8.3, CP[0] + 1.1, 8.9, fill="#fde68a", stroke="#b45309", sw=0.5)
text(Lr, CP[0] + .7, 8.6, "LN2", size=1.6, fill="#92400e")
rect(Lr, CP[0] + 1.5, 8.2, CP[0] + 3.0, 8.9, fill="#fde68a", stroke="#b45309", sw=0.5)
text(Lr, CP[0] + 2.25, 8.55, "plunge/prep", size=1.5, fill="#92400e")

# ---------------- 25 Shared
Lr = "l25"
ar = room(Lr, "SPINE", SP0, 0.2, SP1, 13.1, "#94a3b8", fo=0.18, size=2.4, label=False)
text(Lr, SPM, 3.6, ["SPINE", "(circulation + egress)"], size=2.0)
SCHED.append(("Shared", "Spine / main circulation", (SP1 - SP0) * 12.9))
ar = room(Lr, "GAS CABINET ROOM|(2 h rated)", SH0, 0.2, 17.0, 2.8, "#dc2626", fo=0.12, size=2.2)
SCHED.append(("Shared", "Gas cabinet room", ar))
ar = room(Lr, "CHEMICAL STORE|(flammables / acids)", SH0, 3.0, 17.0, 5.8, "#f97316", fo=0.14, size=2.2)
SCHED.append(("Shared", "Chemical store", ar))
SC0, SC1 = 10.7, 12.0
rect(Lr, SP1, SC0, 21.4, SC1, fill="#94a3b8", fo=0.16, stroke=SLATE, sw=1.0)
text(Lr, 19.0, 11.35, "SOUTH CORRIDOR (to gowning, to 6.31 m wall door)", size=1.9)
SCHED.append(("Shared", "South corridor", (21.4 - SP1) * 1.3))
GC = (22.3, 6.8, 31.4, 8.0)
rect(Lr, *GC, fill="#9ca3af", fo=0.3, stroke=SLATE, sw=1.0)
text(Lr, 25.4, 7.4, "GREY CORRIDOR / TOOL CHASE", size=1.9)
SCHED.append(("Shared", "Grey service corridor / chase", (GC[2] - GC[0]) * 1.2))
pass
pass
room(Lr, "Electrical distribution|(panel boards only)", 28.6, 8.2, 30.8, 9.2, "#eab308", fo=0.2, size=1.8, label=False)
text(Lr, 29.8, 8.85, ["LDB / panels"], size=1.7)
SCHED.append(("Shared", "Local distribution boards", 2.2 * 1.0))
text(Lr, SPM, 13.6, "MAIN ENTRANCE", size=2.2, fill="#065f46")
poly_line(Lr, [(SPM, 15.4), (SPM, 13.4)], "#065f46", 1.2, arrow=True)

# ---------------- 22 future cluster
Lr = "l22"
FC = (22.4, 8.2, 28.4, 9.5)
check_in("future cluster", *FC)
rect(Lr, *FC, fill="#f59e0b", fo=0.18, stroke="#b45309", sw=1.0, dash="3 1.5")
text(Lr, 25.4, 8.85, ["FUTURE EQUIPMENT CLUSTER", f"{(FC[2]-FC[0])*(FC[3]-FC[1]):.1f} m&#178; - phase 2 items (see note)"], size=1.9, fill="#92400e")
SCHED.append(("Cleanroom future", "Future equipment cluster (Deep RIE, PE-CVD, sputter, dicing, metrology/SEM)", (FC[2] - FC[0]) * (FC[3] - FC[1])))

# ---------------- 21 Cleanroom
Lr = "l21"
CO = "#0369a1"
rect(Lr, 17.1, 0, 31.5, 6.2, fill="#0ea5e9", fo=0.06, stroke=CO, sw=1.8)
ar = room(Lr, "E-BEAM LITHOGRAPHY|ROOM (ISO 6)", 17.3, 0.2, 21.1, 6.0, "#0ea5e9", fo=0.14, size=2.2, ly=5.0)
SCHED.append(("Cleanroom", "E-beam lithography room", ar))
tool(Lr, "E-beam lithography|/ nanolithography", 17.9, 1.0, 2.4, 2.6, CO, clr=0.8, size=1.8, sub="(model TBC)")
rect(Lr, 19.0, 4.1, 20.8, 4.7, fill="#e2e8f0", stroke="#64748b", sw=0.5)
text(Lr, 19.9, 4.4, "rack", size=1.5, fill="#475569")
ar = room(Lr, "YELLOW-LIGHT ZONE|(litho, ISO 5/6)", 21.3, 0.2, 26.6, 5.95, "#facc15", fo=0.26, size=2.2, ly=2.95)
SCHED.append(("Cleanroom", "Yellow-light litho zone", ar))
tool(Lr, "Laser writer|(DWL66+)", 21.4, 0.3, 2.0, 2.0, CO, clr=0.5, size=1.8)
tool(Lr, "Mask aligner|(MA8)", 23.7, 0.3, 1.4, 1.3, CO, clr=0.5, size=1.7)
tool(Lr, "Optical|microscope", 25.5, 0.3, 0.9, 0.9, CO, size=1.4)
for nm, s0, w_ in [("Spin coat|+ bake", 22.2, 1.6), ("Develop|bench", 24.0, 1.3), ("Wet etch /|lift-off", 25.4, 1.1)]:
    tool(Lr, nm, s0, 5.1, w_, 0.8, CO, size=1.3)
ar = room(Lr, "PROCESS BAY (ISO 7)", 26.8, 0.2, 31.4, 5.95, "#38bdf8", fo=0.12, size=2.2, ly=3.0)
SCHED.append(("Cleanroom", "Process bay", ar))
tool(Lr, "Fume|hood", 26.9, 0.3, 1.5, 0.8, CO, clr=0.4, size=1.4)
tool(Lr, "Nano-|scribe", 28.7, 0.3, 1.2, 1.0, CO, clr=0.4, size=1.4)
tool(Lr, "RTP", 26.9, 2.0, 0.9, 0.8, CO, size=1.4)
tool(Lr, "Plasma|cleaner", 28.0, 2.0, 0.6, 0.6, CO, size=1.1)
tool(Lr, "Surface|profiler", 28.8, 2.0, 0.8, 0.8, CO, size=1.2)
tool(Lr, "Ellips.|(reserve)", 29.8, 2.0, 0.6, 0.6, "#64748b", reserve=True, size=1.1)
tool(Lr, "Lesker|PVD75", 26.8, 4.6, 1.4, 1.2, CO, clr=0.3, size=1.5)
tool(Lr, "PE-ALD", 28.4, 4.6, 1.0, 1.2, CO, clr=0.3, size=1.5)
tool(Lr, "RIE", 29.6, 4.6, 0.8, 1.2, CO, clr=0.3, size=1.5)
rect(Lr, 30.5, 4.7, 31.4, 5.85, fill="#bbf7d0", fo=0.7, stroke="#15803d", sw=0.6)
text(Lr, 30.95, 5.28, ["SHOWER", "+ EW"], size=1.3, fill="#14532d")
rect(Lr, 30.4, 0.2, 31.4, 4.4, fill="#22c55e", fo=0.1, stroke="#16a34a", sw=0.5, dash="2 1.5")
text(Lr, 30.9, 2.3, ["egress", "lane"], size=1.3, fill="#15803d")
# gowning / buffer (south of existing wall)
G0 = (19.3, 6.8, 22.1, 10.5)
room(Lr, "BUFFER", 19.3, 6.8, 22.1, 8.6, "#84cc16", fo=0.2, size=1.9)
room(Lr, "GOWNING", 19.3, 8.8, 22.1, 10.5, "#84cc16", fo=0.2, size=1.9)
SCHED.append(("Cleanroom", "Buffer + gowning (south of existing wall)", (22.1 - 19.3) * (10.5 - 6.8)))
SCHED.append(("Cleanroom", "Bay total (north of existing wall)", 14.4 * 6.2))

# ---------------- 26 Safety
Lr = "l26"
GRN = "#15803d"; RED = "#dc2626"
def exitbox(s0, s1, t, lab):
    rect(Lr, s0, t - 0.35, s1, t + 0.35, fill="#16a34a", stroke="#14532d", sw=0.6)
    text(Lr, (s0 + s1) / 2, t - 1.4, [lab, "EXIT"], size=2.0, fill=GRN, weight=800)
exitbox(0.3, 1.3, 0.0, "F1"); exitbox(SPM - .6, SPM + .6, 0.0, "F2"); exitbox(30.4, 31.4, 0.0, "F3")
# doors
door(Lr, (0.3, 0.0), (1.3, 0.0), (0, -1))
door(Lr, (SPM - .6, 0.0), (SPM + .6, 0.0), (0, -1))
door(Lr, (30.4, 0.0), (31.4, 0.0), (0, -1))
door(Lr, (SPM - .6, 13.35), (SPM + .6, 13.35), (0, -1), "E0 entrance", GRN, (SPM + 2.2, 13.2))
door(Lr, (21.0, 6.4), (22.0, 6.4), (0, -1), "D1", "#0369a1", (21.5, 5.4))
door(Lr, (28.2, 6.4), (29.2, 6.4), (0, 1), "D2 service", "#475569", (28.7, 7.5))
door(Lr, (21.1, 3.0), (21.1, 4.0), (1, 0))
door(Lr, (26.6, 3.2), (26.6, 4.2), (1, 0))
door(Lr, (SP1 + 0.0, 11.0), (SP1 + 0.0, 11.9), (1, 0))
door(Lr, (SH0, 7.4), (SH0, 8.3), (-1, 0))
door(Lr, (SH0, 0.9), (SH0, 1.9), (-1, 0)); door(Lr, (SH0, 3.9), (SH0, 4.9), (-1, 0))
door(Lr, (E, 0.3), (E, 1.3), (1, 0)); door(Lr, (E, 4.5), (E, 5.5), (1, 0)); door(Lr, (E, 11.0), (E, 11.9), (1, 0))
door(Lr, (19.9, 10.5), (20.9, 10.5), (0, 1))
door(Lr, (26.0, 13.0 - 2.2 + 0.0), (27.0, 13.0 - 2.2 + 0.0), (0, 0)) if False else None
text(Lr, 26.6, 11.0, ["D3 service ingress", "(proposed, 8.26 m wall)"], size=1.7, fill="#475569")
poly_line(Lr, [(26.6, 9.9), (26.6, 10.5)], "#475569", 0.8)
for a_, b_, lab in [(0.2, 4.0, "")]:
    pass
# showers / eyewash
def shower(s, t, lab):
    circle(Lr, s, t, 0.3, fill="#22c55e", stroke="#14532d", stroke_width=0.5)
    text(Lr, s, t - 0.9, lab, size=1.6, fill="#14532d", weight=800)
def eyew(s, t, lab="EW"):
    circle(Lr, s, t, 0.22, fill="#3b82f6", stroke="#1e3a8a", stroke_width=0.5)
    text(Lr, s, t - 0.75, lab, size=1.4, fill="#1e3a8a", weight=800)
shower(30.95, 5.28, "SS1"); eyew(30.5, 4.45, "EW1")
shower(SP0 + 0.35, 7.0, "SS2"); eyew(SP0 + 0.35, 7.8, "EW2")
eyew(26.7, 4.85, "EW3"); eyew(SH0 + 0.4, 5.4, "EW4"); eyew(SH0 + 0.4, 7.2, "EW5")
for s, t, r_ in [(30.95, 5.28, 10), (SP0 + 0.35, 7.0, 10)]:
    circle(Lr, s, t, r_, fill="none", stroke="#22c55e", stroke_width=0.6, stroke_dasharray="4 3", stroke_opacity="0.7")
text(Lr, 24.8, -1.2, "dashed circles: 10 m reach from each shower (ANSI Z358.1 allows ~10 s walk)", size=1.7, fill="#15803d", weight=500)
# EPO, O2, fire extinguishers, strobes
def mark(s, t, lab, fill, col="#fff", r_=0.25):
    circle(Lr, s, t, r_, fill=fill, stroke="#111827", stroke_width=0.4)
    text(Lr, s, t + 0.0, lab, size=1.0, fill=col, weight=800)
for s, t, lab in [(21.5, 5.7, "EPO"), (30.1, 0.6, "EPO"), (21.4, 3.5, "EPO")]: mark(s, t, lab, RED, r_=0.3)
for s, t, lab in [(SH0 + 0.35, 0.55, "O2"), (SH0 + 0.35, 8.9, "O2"), (-1.2, 10.4, "O2")]: mark(s, t, lab, "#0ea5e9", r_=0.25)
text(Lr, 0.6, 10.1, "O2 (LN2 autofill)", size=1.3, fill="#0369a1")
for s, t in [(1.6, 0.6), (SPM, 1.0), (30.0, 0.6), (21.5, 4.6), (SPM, 12.4), (E - .3, 11.4), (E - .3, 5.0), (31.0, 7.7)]:
    rect(Lr, s - .25, t - .25, s + .25, t + .25, fill=RED, stroke="#7f1d1d", sw=0.3)
text(Lr, 33.3, 1.5, ["red sq. = extinguisher", "blue O2 = oxygen depletion", "red EPO = emergency off"], size=1.4, fill="#475569", anchor="start", weight=500)
# egress routes
routes = [
    ("CR", [(19.5, 3.5), (21.1, 3.5), (24, 3.7), (30.9, 3.7), (30.9, 0.4)]),
    ("GC", [(30.2, 7.4), (28.9, 7.4), (28.7, 6.2), (28.7, 3.7)]),
    ("TEM", [(2.8, 10.2), (2.8, 11.4), (SPM, 11.4), (SPM, 0.4)]),
    ("SEM", [(E - 1.0, 5.1), (0.8, 5.1), (0.8, 0.4)]),
    ("CRYO", [(SH0 + 1.5, 7.5), (SP1, 7.8), (SPM, 7.8)]),
]
dists = {}
for k_, pts in routes:
    ln = sum(hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    dists[k_] = ln
    poly_line(Lr, pts, "#16a34a", 0.9, dash="3 1.5", arrow=True)
text(Lr, 28.0, 2.75, f"to F3 ~{dists['CR']:.0f} m", size=1.5, fill=GRN)
text(Lr, 4.5, 11.1, f"TEM to F2 ~{dists['TEM']:.0f} m", size=1.5, fill=GRN)
text(Lr, 3.4, 4.7, f"SEM to F1 ~{dists['SEM']:.0f} m", size=1.5, fill=GRN)
# fire separation
for pts in ([(17.1, 0), (17.1, 6.4)], [(16.9, 6.7), (31.5, 6.7)], [(SH0, 0.2), (17.0, 0.2), (17.0, 5.8), (SH0, 5.8), (SH0, 0.2)]):
    poly_line(Lr, pts, "#b91c1c", 0.5, dash="1 1.2")
text(Lr, 13.0, 14.6, "red dotted = proposed fire separation (cleanroom 60 min, gas/chem 120 min)", size=1.6, fill="#b91c1c", weight=500)

# ---------------- 27 MEP
Lr = "l27"
BL = "#2563eb"
for s0 in (17.9, 21.4, 24.0, 27.0, 28.9):  # FFU grid
    for t0 in (0.5, 2.9):
        rect(Lr, s0, t0 + 0.0, s0 + 0.9, t0 + 0.9, fill="none", stroke="#7c3aed", sw=0.4, dash="1 0.8")
text(Lr, 22.0, -0.5, "FFU positions (schematic, ISO 7 ~ 15-20 % coverage; ISO 6 in litho/e-beam ~ 25 %)", size=1.5, fill="#7c3aed", weight=500)
poly_line(Lr, [(27.6, 1.0), (27.6, 0.2)], BL, 1.0, arrow=True)
text(Lr, 27.6, -0.4, "R1 solvent exhaust to roof", size=1.5, fill=BL)
poly_line(Lr, [(26.6, 7.4), (31.3, 7.4), (31.3, 6.9)], "#b45309", 1.0, dash="3 1.5", arrow=True)
text(Lr, 24.4, 7.85, "R2 toxic / process exhaust header (RIE, ALD, PVD pumps, abatement)", size=1.5, fill="#b45309")
poly_line(Lr, [(SH0 + 0.2, 1.0), (17.1, 1.0), (20.5, 1.0)], "#dc2626", 0.9, dash="2 1.2")
text(Lr, 19.0, 0.55, "specialty gas line (overhead, isolated from e-beam)", size=1.3, fill="#dc2626")
for s, t, lab in [(31.2, 3.2, "N2 / CDA / PCW / DI"), ]:
    text(Lr, 28.9, 4.3, lab + " drops along chase wall", size=1.4, fill=BL)
rect(Lr, 0.2, 0.0, E, 0.2, fill="#3b82f6", fo=0.5, stroke=BL, sw=0.3)
text(Lr, 4, -0.5, "EM supply: displacement / radiant, low velocity (<0.1 m/s at columns); no diffusers over microscopes", size=1.5, fill=BL, anchor="start")
text(Lr, 17.0, 14.8, "AHU-EM / AHU-CR, UPS and chillers: plant outside the void (>= 10 m from TEM rooms; see page 3 AHU rooms)", size=1.6, fill="#475569", anchor="start", weight=500)
for lab, s, t in [("PA CR +15 Pa", 26, 5.8 + 0.15), ("PA gowning +8 Pa", 20.7, 9.7), ("0 Pa corridors", 17.5, 11.4)]:
    pass
text(Lr, 24.2, 6.0, "pressure cascade: CR +15 Pa > buffer +8 Pa > corridor 0", size=1.3, fill=BL)

# ---------------- 28 schedule
Lr = "l28"
x0 = -215; y0 = 178
def tx(x, y, s_, size=3.6, w=500, fill="#161a22", anchor="start"):
    L[Lr].append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" font-family="Segoe UI, Arial, sans-serif">{s_}</text>')
tx(x0, y0, "AREA SCHEDULE (schematic, from the rectangles on the plan)", 5, 700)
y = y0 + 8
last = None
for z, nm, a_ in SCHED:
    if z != last:
        y += 2; tx(x0, y, z, 3.8, 700, "#57068c"); y += 5; last = z
    tx(x0 + 4, y, nm.replace("&", "&amp;"), 3.4); tx(x0 + 150, y, f"{a_:.1f}", 3.4, 600, anchor="end"); y += 4.4
notes = [
    "NOTES",
    "Tool footprints are placeholders scaled from the two concept PDFs; all clearances, envelopes and room sizes are subject to manufacturer verification.",
    "Cryo prep, gas room, gowning and the SE service rooms are subject to Facilities and EHS approval.",
    "Exits F1, F2, F3 are on the 31.54 m wall only. D3 (8.26 m wall) is proposed as a service/logistics ingress, not an emergency exit.",
    "Existing wall (page 5, s 17-31.5) is kept; D1 and D2 are proposed openings through it.",
    "EM allocation solved to 150 m2 and cleanroom to about 100 m2 (gowning counted inside).",
    "UPS, chillers and AHUs are assumed outside the void at least 10 m from the TEM rooms.",
    "Not for construction. Preliminary schematic layout only.",
]
yn = y0 + 8
for i, n_ in enumerate(notes):
    words = n_.split(" "); line = ""; first = True
    for wd in words:
        if len(line) + len(wd) > 78:
            tx(x0 + 175, yn, line, 3.3, 700 if i == 0 and first else 500); yn += 4.2; line = wd; first = False
        else: line = (line + " " + wd).strip()
    tx(x0 + 175, yn, line, 3.3, 700 if i == 0 else 500); yn += 5
print("schedule rows", len(SCHED), "bottom y", round(max(y, yn)))
BOTTOM = max(y, yn) + 10

# ---------------- 3D data for the viewer
import json as _json, os as _os
def _h(n):
    n = n.upper()
    for k, v in [("KRIOS", 3.5), ("SPECTRA", 3.2), ("TALOS", 2.6), ("SCIOS", 2.2), ("APREO", 2.2), ("FUME", 2.5), ("WET", 2.5), ("NANO", 2.5)]:
        if k in n: return v
    return 1.5
LAY = dict(A=list(A), ANG=ANG, wallH=3.0,
           rooms=[r for r in REC["rooms"]] + [
               dict(layer="l25", n="SOUTH CORRIDOR", s0=SP1, t0=10.7, s1=21.4, t1=12.0, fill="#94a3b8", label=True),
               dict(layer="l25", n="GREY CORRIDOR / TOOL CHASE", s0=GC[0], t0=GC[1], s1=GC[2], t1=GC[3], fill="#9ca3af", label=True),
               dict(layer="l22", n="FUTURE EQUIPMENT CLUSTER", s0=FC[0], t0=FC[1], s1=FC[2], t1=FC[3], fill="#f59e0b", label=True)],
           tools=[dict(t, h=_h(t["n"])) for t in REC["tools"]],
           exits=[dict(n="F1", s0=0.3, s1=1.3), dict(n="F2", s0=SPM - .6, s1=SPM + .6), dict(n="F3", s0=30.4, s1=31.4)],
           showers=[],
           eyewash=[])
_json.dump(LAY, open(_os.path.join(r"C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/_build", "layout3d.json"), "w"), indent=1)
print("3D layout json:", len(LAY["rooms"]), "rooms", len(LAY["tools"]), "tools")
if _os.environ.get("LAYOUT_JSON_ONLY"): raise SystemExit(0)

# ---------------- assemble
order = ["l0", "l01d", "l20", "l25", "l22", "l21", "l23", "l24", "l27", "l26", "l28"]
out = ["<!--LAYOUT-BEGIN-->"]
for k in order:
    vis = ' style="display:none"' if k in ("l0", "l27", "l20") else ""
    out.append(f'<g inkscape:groupmode="layer" inkscape:label="{NAMES[k]}" id="lay-{k}"{vis}>\n' + "\n".join(L[k] + TT.get(k, [])) + "\n</g>")
out.append("<!--LAYOUT-END-->")
block = "\n".join(out)
svg = open(SVGF, encoding="utf-8").read()
svg = re.sub(r"<!--LAYOUT-BEGIN-->.*?<!--LAYOUT-END-->\n?", "", svg, flags=re.S)
H = max(400, int(BOTTOM + 181))
svg = re.sub(r'viewBox="-220 -181 445 \d+"', f'viewBox="-220 -181 445 {H}"', svg)
svg = re.sub(r'height="\d+mm"', f'height="{H}mm"', svg, count=1)
svg = re.sub(r'(<rect\s+x="-220"\s+y="-181"\s+width="445"\s+height=")\d+(")', rf"\g<1>{H}\2", svg, count=1)
svg = svg.replace("</svg>", block + "\n</svg>")
open(SVGF, "w", encoding="utf-8").write(svg)
print("written", len(svg), "viewBox height", H)
