"""Read the device rectangles from 'CTP EM Mat & microscopy lab prop03 220701.svg' -> devices_svg.json (metres, SVG frame).
Scale: 6.9 m = lab width (257.0 units) -> 37.25 units/m; 10.6 m = height (400.6) -> 37.8; use 37.5."""
import json, os, re
import xml.etree.ElementTree as E
HERE = os.path.dirname(os.path.abspath(__file__))
SVG = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\CTP EM Mat & microscopy lab prop03 220701.svg"
K = 37.5
NS = "{http://www.w3.org/2000/svg}"
INK = "{http://www.inkscape.org/namespaces/inkscape}label"
root = E.parse(SVG).getroot()
TX, TY = -504.02807, -117.70519


def own(el):
    """rect corners in the layer frame (before the layer translate) incl. the rect's own transform"""
    x, y, w, h = (float(el.get(k)) for k in ("x", "y", "width", "height"))
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    t = el.get("transform") or ""
    m = re.match(r"(scale|rotate)\(([^)]*)\)", t)
    out = []
    for px, py in pts:
        if m and m.group(1) == "scale":
            s = [float(v) for v in m.group(2).split(",")]
            sx, sy = s[0], s[-1]
            px, py = px * sx, py * sy
        elif m and m.group(1) == "rotate":
            from math import cos, sin, radians
            a = radians(float(m.group(2)))
            px, py = px * cos(a) - py * sin(a), px * sin(a) + py * cos(a)
        out.append((px + TX, py + TY))
    xs = [p[0] for p in out]; ys = [p[1] for p in out]
    return min(xs), min(ys), max(xs), max(ys)


def rects(g):
    return [r for r in g.iter(NS + "rect")]


def texts(g):
    res = []
    for t in g.iter(NS + "text"):
        s = "".join(t.itertext()).strip()
        if not s: continue
        x, y = float(t.get("x")), float(t.get("y"))
        tr = t.get("transform") or ""
        m = re.match(r"rotate\(([^)]*)\)", tr)
        if m:
            from math import cos, sin, radians
            a = radians(float(m.group(1))); x, y = x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)
        res.append((s, x + TX, y + TY))
    return res


layers = {g.get(INK): g for g in root.iter(NS + "g") if g.get(INK)}
out = {"rooms": {}, "devices": [], "util": [], "misc": []}
for nm in ("mat lab", "Ultility room TEM"):
    x0, y0, x1, y1 = own(rects(layers[nm])[0])
    out["rooms"][nm] = dict(x0=x0, y0=y0, x1=x1, y1=y1, w=(x1 - x0) / K, d=(y1 - y0) / K)
X0 = out["rooms"]["mat lab"]["x0"]; Y0 = out["rooms"]["mat lab"]["y0"]
for nm in ("Scios", "Raman", "NanoIndent", "AFM", "SEM", "Ellipsometer", "Apreo", "misc", "James desk", "mat james office"):
    g = layers[nm]
    rs = [own(r) for r in rects(g)]
    for i, (a, b, c, d) in enumerate(rs):
        out["devices"].append(dict(layer=nm, i=i, x0=a, y0=b, x1=c, y1=d))
    out.setdefault("text", {})[nm] = texts(g)
ug = layers["utilities"]
out["util"] = [dict(x0=a, y0=b, x1=c, y1=d) for a, b, c, d in (own(r) for r in rects(ug))]
out["text"]["utilities"] = texts(ug)
out["circles"] = [dict(cx=float(e.get("cx")) + TX, cy=float(e.get("cy")) + TY, r=float(e.get("rx"))) for e in root.iter(NS + "ellipse")]   # Air Comp (green) + N2 Cyl (yellow) in the TEM utility room
json.dump(out, open(os.path.join(HERE, "devices_svg.json"), "w"), indent=1)
for nm, r in out["rooms"].items(): print(nm, {k: round(v, 1) for k, v in r.items()})
for d in out["devices"]:
    print(d["layer"], d["i"], "u %.2f-%.2f  v %.2f-%.2f  (%.2f x %.2f m)" % ((d["x0"] - X0) / K, (d["x1"] - X0) / K, (d["y0"] - Y0) / K, (d["y1"] - Y0) / K, (d["x1"] - d["x0"]) / K, (d["y1"] - d["y0"]) / K))
print("util rects", len(out["util"]))
for t in sum(out["text"].values(), []): print(t[0], round((t[1] - X0) / K, 2), round((t[2] - Y0) / K, 2))
