"""Transition animation: EM Mat & Microscopy (ERB C1 B2, RM 201 + RM 202, today) -> C1 Void Level 00 EM suites (SEM + TEM rooms).
Devices with a place in the C1 Void proposal move; devices that exist only in C1 Void appear afterwards; devices without a place there stay behind.
Reads em-b2/_build/layout.json and _build/layout3d.json; writes ../EM_to_C1Void.html"""
import json, os
from html import escape as esc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE)) + os.sep
EM = json.load(open(ROOT + "em-b2/_build/layout.json", encoding="utf-8"))
C1 = json.load(open(ROOT + "_build/layout3d.json", encoding="utf-8"))
OUT = os.path.dirname(HERE) + os.sep + "EM_to_C1Void.html"

SEM, TEM, STAY = "#0ea5e9", "#f43f5e", "#8b5cf6"
# today's device -> C1 Void tool (None = no place in the C1 Void proposal)
MAP = [("Scios", "SCIOS 1", 1, SEM), ("Quanta", "SCIOS 3", 1, SEM), ("Apreo", "APREO", 1, SEM), ("TEM Talos", "TALOS", 2, TEM)]
STAYS = ["Raman", "AFM", "NanoIndent", "Ellipsometer", "CPD / ACE600 / Coater / SamplePrep bench", "MScope", "VScope"]
SHORT = {"CPD / ACE600 / Coater / SamplePrep bench": "Prep bench", "NanoIndent": "NanoInd.", "Ellipsometer": "Ellips.", "TEM Talos": "Talos"}
FURN = ["Desk 1 + monitor", "Desk 2 + monitor", "Desk 3 + monitor", "Chair", "Bench 0.8 m", "Desk"]
dev_by = {e["n"]: e for e in EM["dev"]}
tools = {t["n"]: t for t in C1["tools"] if t["layer"] in ("l23", "l24")}
NEWT = [("KRIOS", 3), ("SPECTRA ULTRA", 3)]

SC = 44.0
L0 = (50, 160)
S0, T0 = -1.7, 0.0
SW, TH = 13.0, 12.2
R0 = (50 + EM["W"] * SC + 120, 160)
ROOMCOL = {"SCIOS 1 room": "#0ea5e9", "SCIOS 3 room": "#0ea5e9", "APREO room": "#0ea5e9", "KRIOS room": "#f43f5e", "SPECTRA ULTRA room": "#f43f5e", "TALOS room": "#f43f5e",
           "SEM service corridor (chillers, racks)": "#64748b", "Operator corridor": "#64748b", "TEM service corridor": "#64748b", "W egress passage": "#64748b"}
SHORT_R = {"SEM service corridor (chillers, racks)": "SEM service corridor", "TEM service corridor": "TEM service corridor", "W egress passage": "", "CRYO PREP*": "Cryo prep"}


def em_static():
    o = []
    for r in EM["rooms"]:
        pts = " ".join(f"{L0[0] + x * SC:.1f},{L0[1] + y * SC:.1f}" for x, y in r["poly"])
        col = "#%06x" % r["ch"]
        o.append(f'<polygon points="{pts}" fill="{col}" fill-opacity=".2"/>')
        lx, ly = r["lp"]
        # label in free spots (not under devices)
        lab = {"r201": (2.1, 6.0), "r202": (12.0, 2.3)}[r["id"]]
        o.append(f'<text x="{L0[0] + lab[0] * SC:.1f}" y="{L0[1] + lab[1] * SC:.1f}" class="rn" text-anchor="middle" font-size="12">{esc(r["n"])}</text><text x="{L0[0] + lab[0] * SC:.1f}" y="{L0[1] + lab[1] * SC + 14:.1f}" class="rn" text-anchor="middle" font-size="11" opacity=".8">{esc(r["sub"])}</text>')
    for w in EM["walls"]:
        o.append(f'<line x1="{L0[0] + w[0] * SC:.1f}" y1="{L0[1] + w[1] * SC:.1f}" x2="{L0[0] + w[2] * SC:.1f}" y2="{L0[1] + w[3] * SC:.1f}" class="wl" stroke-width="{0.15 * SC:.1f}"/>')
    for d in EM["doors"]:
        a, b = d["p0"], d["p1"]
        o.append(f'<line x1="{L0[0] + a[0] * SC:.1f}" y1="{L0[1] + a[1] * SC:.1f}" x2="{L0[0] + b[0] * SC:.1f}" y2="{L0[1] + b[1] * SC:.1f}" stroke="#16a34a" stroke-width="3"/>')
    for n in FURN:   # furniture stays, muted
        e = dev_by[n]
        x, y, w, d = e["parts"][0]
        o.append(f'<rect x="{L0[0] + x * SC:.1f}" y="{L0[1] + y * SC:.1f}" width="{w * SC:.1f}" height="{d * SC:.1f}" fill="#94a3b8" fill-opacity=".22" stroke="#94a3b8" stroke-width="1"/>')
    return "\n".join(o)


def c1_static():
    o = []
    for r in C1["rooms"]:
        if r["n"] not in ROOMCOL: continue
        col = ROOMCOL[r["n"]]
        s0 = max(r["s0"], S0)
        x, y, w, h = R0[0] + (s0 - S0) * SC, R0[1] + (r["t0"] - T0) * SC, (r["s1"] - s0) * SC, (r["t1"] - r["t0"]) * SC
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="2" stroke-opacity=".9"/>')
        nm = SHORT_R.get(r["n"], r["n"])
        if nm and w > 60:
            o.append(f'<text x="{x + w / 2:.1f}" y="{y + h - 8:.1f}" class="rn" text-anchor="middle" font-size="12">{esc(nm)}</text>')
    return "\n".join(o)


def box_em(e): x, y, w, d = e["parts"][0]; return [round(L0[0] + x * SC, 1), round(L0[1] + y * SC, 1), round(w * SC, 1), round(d * SC, 1)]
def box_c1(t): return [round(R0[0] + (t["s0"] - S0) * SC, 1), round(R0[1] + (t["t0"] - T0) * SC, 1), round(t["w"] * SC, 1), round(t["d"] * SC, 1)]


dev = []
for i, (a, b, ph, col) in enumerate(MAP):
    dev.append(dict(id=f"d{i}", n=a, to_n=b, short=SHORT.get(a, a), col=col, phase=ph, frm=box_em(dev_by[a]), to=box_c1(tools[b]), merge=False))
for i, a in enumerate(STAYS):
    dev.append(dict(id=f"s{i}", n=a, to_n="", short=SHORT.get(a, a), col=STAY, phase=99, frm=box_em(dev_by[a]), to=box_em(dev_by[a]), merge=False, stay=4))
new = [dict(id=f"n{i}", n=n, short=n.title() if n != "KRIOS" else "KRIOS", phase=ph, to=box_c1(tools[n]), reserve=False) for i, (n, ph) in enumerate(NEWT)]
new[1]["short"] = "SPECTRA"
PHASES = [
    dict(t="Today", s="EM Mat & Microscopy, ERB C1 B2: RM 201 Analytical & EM Lab and RM 202 Analytical & Materials Lab, 11 instruments"),
    dict(t="Phase 1 · SEMs move", s="Scios, Quanta and Apreo go to the three SEM rooms of the C1 Void suite (Scios 1, Scios 3, Apreo); the Quanta takes the Scios 3 position"),
    dict(t="Phase 2 · TEM Talos moves", s="The Talos block moves to its own TEM room in C1 Void"),
    dict(t="Phase 3 · New: KRIOS and SPECTRA ULTRA", s="Not in today’s rooms: two more TEM rooms, for the KRIOS and the SPECTRA ULTRA"),
    dict(t="Phase 4 · Stays behind", s="Raman, AFM, NanoIndent, ellipsometer, prep bench and scopes have no place in C1 Void yet, so they stay in RM 202"),
]
em_area = sum(r["a"] for r in EM["rooms"])
c1_area = sum((r["s1"] - r["s0"]) * (r["t1"] - r["t0"]) for r in C1["rooms"] if r["n"] in ROOMCOL and r["layer"] in ("l23", "l24") and r["n"].endswith("room"))
data = dict(dev=dev, new=new, phases=PHASES, total_c1=len(MAP) + len(NEWT), total_mf=len(MAP) + len(STAYS))
H = max(EM["H"] * SC, TH * SC) + 200
html = open(HERE + os.sep + "tpl.html", encoding="utf-8").read()
rep = {"/*PAGE_TITLE*/": "EM Mat & Microscopy: transition to C1 Void, Level 00", "/*HDR_B*/": "EM Mat &amp; Microscopy &rarr; C1 Void &middot; Level 00",
       "/*HDR_S*/": "Transition, instrument by instrument &middot; schematic, same scale for both plans",
       "/*LEFT_T*/": f"TODAY &middot; ERB C1 B2 &middot; RM 201 + RM 202 &middot; {em_area:.1f} m&sup2;", "/*RIGHT_T*/": f"C1 VOID &middot; Level 00 &middot; SEM + TEM suites &middot; {c1_area:.1f} m&sup2; of instrument rooms",
       "/*LEGEND*/": '<span><i style="background:#0ea5e9"></i>SEM</span><span><i style="background:#f43f5e"></i>TEM</span><span><i style="background:#16a34a"></i>New: not in today&rsquo;s rooms</span><span><i style="background:#94a3b8"></i>Stays behind (no place in C1 Void yet)</span><span><i style="border:2px dashed #7a8292;background:none"></i>vacated spot</span>',
       "/*FOOT_L*/": "EM Mat &amp; Microscopy, ERB C1 B2, to C1 Void Level 00 &middot; furniture (grey) is not part of the move &middot; positions are placeholders",
       "/*PLAN_MF*/": em_static(), "/*PLAN_C1*/": c1_static(), "/*DATA*/": json.dumps(data, ensure_ascii=False, separators=(",", ":")),
       "/*L0X*/": f"{L0[0]:.0f}", "/*R0X*/": f"{R0[0]:.0f}", "/*SVG_H*/": f"{H:.0f}"}
for k, v in rep.items(): html = html.replace(k, v)
open(OUT, "w", encoding="utf-8").write(html)
print("written", len(html), "moves", [(d["n"], d["to_n"]) for d in dev if d["phase"] < 99], "stay", STAYS, "new", NEWT, "areas", round(em_area, 1), round(c1_area, 1))
