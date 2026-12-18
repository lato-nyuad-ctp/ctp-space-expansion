"""Extract the Micro-fabrication CTP (green box) and its surroundings from ERBC1FFSec2-MF.pdf.
Plan frame: u = east, v = south, metres, origin = top-left of the green room when the sheet is turned to read upright
(page x,y -> u = (y - Y0) * S, v = (x - X0) * S)."""
import json, sys
from collections import Counter, defaultdict
from pypdf import PdfReader
from pypdf.generic import ContentStream

PDF = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\ERBC1FFSec2-MF.pdf"
OUT = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2\microfab\_build\geom.json"
S = 0.1504           # m per PDF point (dimension strings fit 150.4 mm/pt)
X0, Y0 = 128.0, 98.4  # green room corner in page points
ROOM = (128.0, 98.4, 188.5, 168.4)
WIN = (X0 - 70, Y0 - 55, X0 + 135, Y0 + 125)  # page window x0,y0,x1,y1

pg = PdfReader(PDF).pages[0]
ops = ContentStream(pg.get_contents(), pg.pdf).operations


def mul(a, b):
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3], a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]


ctm = [1, 0, 0, 1, 0, 0]; st = []; sc = (0, 0, 0); fc = (0, 0, 0); lw = 1.0
path = []; cur = None
items = []  # dict: kind, w, col, cmds [(op, pts...)]
T = lambda x, y: (ctm[0]*x+ctm[2]*y+ctm[4], ctm[1]*x+ctm[3]*y+ctm[5])
inwin = lambda p: WIN[0] <= p[0] <= WIN[2] and WIN[1] <= p[1] <= WIN[3]
for a, o in ops:
    if o == b"q": st.append((ctm[:], sc, fc, lw))
    elif o == b"Q":
        if st: ctm, sc, fc, lw = st.pop()
    elif o == b"cm": ctm = mul([float(x) for x in a], ctm)
    elif o == b"RG": sc = tuple(round(float(x), 2) for x in a)
    elif o == b"rg": fc = tuple(round(float(x), 2) for x in a)
    elif o == b"w": lw = float(a[0]) * (abs(ctm[0]) + abs(ctm[1]))
    elif o == b"m": cur = [("M", T(float(a[0]), float(a[1])))]; path.append(cur)
    elif o == b"l" and cur is not None: cur.append(("L", T(float(a[0]), float(a[1]))))
    elif o == b"c" and cur is not None: cur.append(("C", T(float(a[0]), float(a[1])), T(float(a[2]), float(a[3])), T(float(a[4]), float(a[5]))))
    elif o == b"h" and cur is not None: cur.append(("Z",))
    elif o == b"re":
        x, y, w, h = map(float, a)
        cur = [("M", T(x, y)), ("L", T(x+w, y)), ("L", T(x+w, y+h)), ("L", T(x, y+h)), ("Z",)]; path.append(cur)
    elif o in (b"S", b"s", b"f", b"f*", b"B", b"b", b"B*"):
        kinds = []
        if o in (b"S", b"s", b"B", b"b", b"B*"): kinds.append(("stroke", sc))
        if o in (b"f", b"f*", b"B", b"b", b"B*"): kinds.append(("fill", fc))
        for sp in path:
            pts = [p for c in sp if c[0] != "Z" for p in c[1:]]
            if not pts or not any(inwin(p) for p in pts): continue
            for k, col in kinds:
                items.append({"k": k, "w": round(lw, 3), "c": col, "cmds": sp})
        path = []; cur = None
    elif o == b"n": path = []; cur = None

print("items in window", len(items))
cnt = Counter((i["k"], i["c"], round(i["w"], 1)) for i in items)
for key, n in cnt.most_common(25): print(key, n)
json.dump({"n": len(items)}, open(OUT, "w"))
import pickle
pickle.dump(items, open(OUT.replace("geom.json", "items.pkl"), "wb"))
