"""Transition animation: Micro-fabrication CTP (ERB C1 First Floor, today) -> C1 Void Level 00 cleanroom.
Devices move from their place today to their place in C1 Void; devices that do not exist today appear afterwards, in phases.
Reads microfab/_build/layout.json (today) and _build/layout3d.json (C1 Void proposal); writes ../MicroFab_to_C1Void.html"""
import json, os
from html import escape as esc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE)) + os.sep          # .../c-void-380m2/
MF = json.load(open(ROOT + "microfab/_build/layout.json", encoding="utf-8"))
C1 = json.load(open(ROOT + "_build/layout3d.json", encoding="utf-8"))
OUT = os.path.dirname(HERE) + os.sep + "MicroFab_to_C1Void.html"

GRP = {"photo": ("#f59e0b", "Photolitho"), "metro": ("#0ea5e9", "Metrology"), "etch": ("#8b5cf6", "Etch + deposition")}
GREEN = "#34d399"
MAP = [("Fume hood 1", "Fume hood", "merge"), ("Fume hood 2", "Fume hood", "merge"), ("Nanoscribe", "Nano- scribe", "move"),
       ("Mask aligner", "Mask aligner (MA8)", "move"), ("Laser writer", "Laser writer (DWL66+)", "move"),
       ("Surface profiler", "Surface profiler", "move"), ("Optical microscope", "Optical microscope", "move"),
       ("Vision 300 RIE", "RIE", "move"), ("Kurt Lesker PVD75", "Lesker PVD75", "move"),
       ("Wet bench", "Wet etch / lift-off", "move"), ("Plasma cleaner", "Plasma cleaner", "move")]
SHORT_T = {"Nano- scribe": "Nanoscribe", "Surface profiler": "Profiler", "Plasma cleaner": "Plasma", "Optical microscope": "Opt. mic.", "Spin coat + bake": "Spin", "Develop bench": "Develop",
           "Wet etch / lift-off": "Wet etch", "Lesker PVD75": "PVD75", "Ellips. (reserve)": "Ellips.", "Mask aligner (MA8)": "Mask aligner", "Laser writer (DWL66+)": "Laser writer",
           "E-beam lithography / nanolithography": "E-beam", "Fume hood": "Fume hood"}
SHORT_M = {"Kurt Lesker PVD75": "PVD75", "Vision 300 RIE": "RIE", "Optical microscope": "Opt. mic.", "Surface profiler": "Profiler", "Plasma cleaner": "Plasma"}
DISPLAY = {"Nano- scribe": "Nanoscribe", "Ellips. (reserve)": "Ellipsometer (reserve)", "E-beam lithography / nanolithography": "E-beam lithography"}
dn = lambda n: DISPLAY.get(n, n)

mf_eq = {e["n"]: e for e in MF["eq"]}
c1_tool = {t["n"]: t for t in C1["tools"] if t["layer"] == "l21"}
mapped_c1 = {m[1] for m in MAP}
NEW = [t for n, t in c1_tool.items() if n not in mapped_c1]

SC = 44.0
L0 = (60, 160)                                   # today plan origin (px)
R0 = (60 + MF["W"] * SC + 150, 160)              # C1 Void plan origin (px)
S0, T0, SW, TH = 17.0, 0.0, 14.6, 12.2
ROOMCOL = {"E-BEAM LITHOGRAPHY ROOM (ISO 6)": "#16a34a", "YELLOW-LIGHT ZONE (litho, ISO 5/6)": "#eab308", "PROCESS BAY (ISO 7)": "#8b5cf6",
           "BUFFER": "#64748b", "GOWNING": "#64748b", "GREY CORRIDOR / TOOL CHASE": "#64748b", "FUTURE EQUIPMENT CLUSTER": "#d97706", "SOUTH CORRIDOR": "#64748b"}
SHORT_R = {"E-BEAM LITHOGRAPHY ROOM (ISO 6)": "E-beam room (ISO 6)", "YELLOW-LIGHT ZONE (litho, ISO 5/6)": "Yellow-light litho (ISO 5/6)", "PROCESS BAY (ISO 7)": "Process bay (ISO 7)",
           "BUFFER": "Buffer", "GOWNING": "Gowning", "GREY CORRIDOR / TOOL CHASE": "Grey corridor / tool chase", "FUTURE EQUIPMENT CLUSTER": "Future equipment", "SOUTH CORRIDOR": "South corridor"}
LBLPOS = {"YELLOW-LIGHT ZONE (litho, ISO 5/6)": 0.52, "PROCESS BAY (ISO 7)": 0.62}


def mf_static():
    o = []
    for r in MF["rooms"]:
        u0, v0, u1, v1 = r["r"]
        col = "#%06x" % r["ch"]
        o.append(f'<rect x="{L0[0] + u0 * SC:.1f}" y="{L0[1] + v0 * SC:.1f}" width="{(u1 - u0) * SC:.1f}" height="{(v1 - v0) * SC:.1f}" fill="{col}" fill-opacity=".22"/>')
        o.append(f'<text x="{L0[0] + (u0 + u1) / 2 * SC:.1f}" y="{L0[1] + (v0 + 0.5) * SC:.1f}" class="rn" text-anchor="middle" font-size="12">{esc(r["n"])}</text>')
    for w in MF["walls"]:
        o.append(f'<line x1="{L0[0] + w[0] * SC:.1f}" y1="{L0[1] + w[1] * SC:.1f}" x2="{L0[0] + w[2] * SC:.1f}" y2="{L0[1] + w[3] * SC:.1f}" class="wl" stroke-width="{0.15 * SC:.1f}"/>')
    for d in MF["doors"]:
        a, b = d["p0"], d["p1"]
        dash = ' stroke-dasharray="5 4"' if d["kind"] == "drape" else ""
        o.append(f'<line x1="{L0[0] + a[0] * SC:.1f}" y1="{L0[1] + a[1] * SC:.1f}" x2="{L0[0] + b[0] * SC:.1f}" y2="{L0[1] + b[1] * SC:.1f}" stroke="{"#7c3aed" if d["kind"] == "drape" else "#16a34a"}" stroke-width="3"{dash}/>')
    return "\n".join(o)


def c1_static():
    o = []
    for r in C1["rooms"]:
        if r["n"] not in ROOMCOL: continue
        s0, s1 = max(r["s0"], S0), r["s1"]
        if s1 <= S0: continue
        col = ROOMCOL[r["n"]]
        x, y, w, h = R0[0] + (s0 - S0) * SC, R0[1] + (r["t0"] - T0) * SC, (s1 - s0) * SC, (r["t1"] - r["t0"]) * SC
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="2" stroke-opacity=".9"/>')
        ly = y + h * LBLPOS.get(r["n"], 1.0) - (8 if r["n"] not in LBLPOS else 0)
        o.append(f'<text x="{x + w / 2:.1f}" y="{ly:.1f}" class="rn" text-anchor="middle" font-size="12">{esc(SHORT_R[r["n"]])}</text>')
    return "\n".join(o)


def mf_box(e): return [round(L0[0] + e["u"] * SC, 1), round(L0[1] + e["v"] * SC, 1), round(e["w"] * SC, 1), round(e["d"] * SC, 1)]
def c1_box(t): return [round(R0[0] + (t["s0"] - S0) * SC, 1), round(R0[1] + (t["t0"] - T0) * SC, 1), round(t["w"] * SC, 1), round(t["d"] * SC, 1)]


PH_OF = {"photo": 1, "metro": 2, "etch": 3}
dev = []
for i, (a, b, kind) in enumerate(MAP):
    e, t = mf_eq[a], c1_tool[b]
    dev.append(dict(id=f"d{i}", n=a, to_n=dn(b), short=SHORT_M.get(a, a), col=GRP[e["room"]][0], phase=PH_OF[e["room"]], frm=mf_box(e), to=c1_box(t), merge=(kind == "merge" and a.endswith("2")),
                    ctr_to=[round(c1_box(t)[0] + c1_box(t)[2] / 2, 1), round(c1_box(t)[1] + c1_box(t)[3] / 2, 1)]))
# safety shower: today in the etch & deposition room, in C1 Void at the east end of the process bay (shower SS1 on the C1 Void plan, centre s 30.95 m, t 5.28 m)
SH = MF["shower"]
SH_TO = dict(s0=30.4, t0=4.78, w=1.0, d=1.0)
sh_to = c1_box(SH_TO)
dev.append(dict(id="dsh", n="Safety shower", to_n="Shower SS1", short="Shower", col="#0d9488", phase=3, frm=mf_box(dict(u=SH["u"], v=SH["v"], w=SH["w"], d=SH["d"])), to=sh_to, merge=False, safety=True,
                ctr_to=[round(sh_to[0] + sh_to[2] / 2, 1), round(sh_to[1] + sh_to[3] / 2, 1)]))
NEWPH = {"E-beam lithography / nanolithography": 4, "Spin coat + bake": 5, "Develop bench": 5, "RTP": 6, "PE-ALD": 6, "Ellips. (reserve)": 6}
new = [dict(id=f"n{i}", n=dn(t["n"]), short=SHORT_T.get(t["n"], t["n"]), phase=NEWPH[t["n"]], to=c1_box(t), reserve=bool(t["reserve"])) for i, t in enumerate(NEW)]
PHASES = [
    dict(t="Today", s="Micro-fabrication CTP, ERB C1 First Floor: 11 devices in five rooms", n="Next: photolitho moves"),
    dict(t="Phase 1 · Photolitho moves", s="Nanoscribe, mask aligner and laser writer go to the yellow-light zone and process bay; the two fume hoods merge into one hood"),
    dict(t="Phase 2 · Metrology moves", s="Surface profiler and optical microscope leave the metrology room for the process bay and the yellow-light zone"),
    dict(t="Phase 3 · Etch + deposition moves", s="RIE, PVD75, wet bench, plasma cleaner and the safety shower move into the process bay and wet-etch position"),
    dict(t="Phase 4 · New: e-beam lithography", s="Not in today’s room: the e-beam tool appears in its own ISO 6 room"),
    dict(t="Phase 5 · New: litho support", s="Not in today’s room: spin coat + bake and the develop bench join the yellow-light zone"),
    dict(t="Phase 6 · New: process-bay tools", s="Not in today’s room: RTP, PE-ALD and a reserved ellipsometer footprint complete the process bay"),
]
mf_area = sum(r["a"] for r in MF["rooms"])
c1_area = sum((r["s1"] - r["s0"]) * (r["t1"] - r["t0"]) for r in C1["rooms"] if r["layer"] == "l21")

data = dict(dev=dev, new=new, phases=PHASES, total_c1=len(c1_tool), total_mf=len(MF["eq"]))
html = open(HERE + os.sep + "tpl.html", encoding="utf-8").read()
H = max(MF["H"] * SC, TH * SC) + 200
rep = {"/*PLAN_MF*/": mf_static(), "/*PLAN_C1*/": c1_static(), "/*DATA*/": json.dumps(data, ensure_ascii=False, separators=(",", ":")),
       "/*PAGE_TITLE*/": "Micro-fabrication CTP: transition to C1 Void, Level 00", "/*HDR_B*/": "Micro-fabrication CTP &rarr; C1 Void &middot; Level 00",
       "/*HDR_S*/": "Transition, device by device &middot; schematic, same scale for both plans",
       "/*LEFT_T*/": f"TODAY &middot; Micro-fabrication CTP &middot; {mf_area:.1f} m&sup2;", "/*RIGHT_T*/": f"C1 VOID &middot; Level 00 cleanroom &middot; {c1_area:.1f} m&sup2;",
       "/*LEGEND*/": '<span><i style="background:#f59e0b"></i>Photolitho</span><span><i style="background:#0ea5e9"></i>Metrology</span><span><i style="background:#8b5cf6"></i>Etch + deposition</span><span><i style="background:#0d9488"></i>Safety shower</span><span><i style="background:#16a34a"></i>New: not in today&rsquo;s room</span><span><i style="border:2px dashed #7a8292;background:none"></i>vacated spot</span>',
       "/*FOOT_L*/": "Micro-fabrication CTP, ERB C1 First Floor, to C1 Void Level 00 &middot; device footprints are placeholders to verify with vendors",
       "/*L0X*/": f"{L0[0]:.0f}", "/*R0X*/": f"{R0[0]:.0f}", "/*SVG_H*/": f"{H:.0f}", "/*MF_AREA*/": f"{mf_area:.1f}", "/*C1_AREA*/": f"{c1_area:.1f}"}
for k, v in rep.items(): html = html.replace(k, v)
open(OUT, "w", encoding="utf-8").write(html)
print("written", len(html), "moves", len(dev), "new", [n["n"] for n in new])
