import json, os
from statistics import mean
from math import hypot
from pypdf import PdfReader
from pypdf.generic import ContentStream
S = r'C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/_build/'
P = r'C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/2601209-Campus Research Opportunity Spaces.pdf'
OUT = r'C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/'
pg = PdfReader(P).pages[4]
ap = pg['/Annots'][3].get_object()['/AP']['/N'].get_object()
ops = ContentStream(ap, pg.pdf).operations
color = None; paths = []; cur = []
for a, o in ops:
    if o == b'RG': color = tuple(float(x) for x in a)
    elif o == b'm': cur = [(float(a[0]), float(a[1]))]
    elif o == b'l': cur.append((float(a[0]), float(a[1])))
    elif o in (b'S', b's', b'f', b'f*'):
        if color == (1.0, 0.0, 0.0) and cur: paths.append(cur)
        cur = []
# bench pts -> page points
benches = [[(x*.12+144.02, y*.12+134.46) for x, y in p[:4]] for p in paths]
sc = []
for b in benches:
    L = [hypot(b[(i+1) % 4][0]-b[i][0], b[(i+1) % 4][1]-b[i][1]) for i in range(4)]
    sc += [min(L)/.8, max(L)/1.8]
scale = mean(sc)
v = list(map(float, pg['/Annots'][4].get_object()['/Vertices']))
poly = list(zip(v[::2], v[1::2]))
cx = mean(x for x, y in poly); cy = mean(y for x, y in poly)
m = lambda p: [round((p[0]-cx)/scale, 3), round((p[1]-cy)/scale, 3)]
polyM = [m(p) for p in poly]
benchM = [[m(p) for p in b] for b in benches]
area = abs(sum(polyM[i][0]*polyM[(i+1) % len(polyM)][1]-polyM[(i+1) % len(polyM)][0]*polyM[i][1] for i in range(len(polyM)))/2)
# benches inside polygon check
def inside(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c = not c
    return c
ins = sum(inside([mean(q[0] for q in b), mean(q[1] for q in b)], polyM) for b in benchM)
print('scale', scale, 'area', area, 'benches', len(benchM), 'centroids inside', ins)
def pdist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay
    t = max(0, min(1, ((p[0]-ax)*dx+(p[1]-ay)*dy)/(dx*dx+dy*dy or 1)))
    q = (ax+t*dx, ay+t*dy); return hypot(p[0]-q[0], p[1]-q[1]), q
def segdist(s1, s2):
    best = (1e9, None, None)
    for p, (a, b), flip in ((s1[0], s2, 0), (s1[1], s2, 0), (s2[0], s1, 1), (s2[1], s1, 1)):
        d, q = pdist(p, a, b)
        if d < best[0]: best = (d, p, q) if not flip else (d, q, p)
    return best
def edges(pts): return [(pts[i], pts[(i+1) % len(pts)]) for i in range(len(pts))]
def rectdist(e1, e2):
    best = (1e9, None, None)
    for a in e1:
        for b in e2:
            r = segdist(a, b)
            if r[0] < best[0]: best = r
    return best
n = len(benchM); par = list(range(n))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
BE = [edges(b) for b in benchM]
for i in range(n):
    for j in range(i+1, n):
        if rectdist(BE[i], BE[j])[0] < 0.08: par[f(i)] = f(j)
groups = {}
for i in range(n): groups.setdefault(f(i), []).append(i)
G = [sum((BE[i] for i in ids), []) for ids in groups.values()]
print('tables', len(G))
gaps = {}; clear = []
PE = edges(polyM)
for i in range(len(G)):
    best = None
    for j in range(len(G)):
        if i == j: continue
        r = rectdist(G[i], G[j])
        if best is None or r[0] < best[0][0]: best = (r, j)
    r, j = best; gaps[tuple(sorted((i, j)))] = r
    clear.append(rectdist(G[i], PE))
rr = lambda r: [round(r[1][0], 3), round(r[1][1], 3), round(r[2][0], 3), round(r[2][1], 3), round(r[0], 2)]
gapL = [rr(r) for r in gaps.values()]
clrL = [rr(r) for r in clear]
def outn(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; Ln = hypot(dx, dy); nx, ny = dy/Ln, -dx/Ln
    mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
    if inside((mx+nx*0.1, my+ny*0.1), polyM): nx, ny = -nx, -ny
    return round(nx, 4), round(ny, 4)
wallL = [[a[0], a[1], b[0], b[1], round(hypot(b[0]-a[0], b[1]-a[1]), 2), *outn(a, b)] for a, b in PE]
print('gaps', len(gapL), 'clear', len(clrL), 'walls', wallL)
from math import cos as _c, sin as _s, radians as _r
_A=(-15.724,5.275); _ux,_uy=_c(_r(12.4758)),_s(_r(12.4758))
def _m(s,t): return (_A[0]+s*_ux+t*_uy, _A[1]+s*_uy-t*_ux)
XR=[]
for (s0,t0,s1,t1,h) in [(16.9,6.2,31.5,6.6,3.5),(7.0,5.725,8.2,6.475,3.5),(16.54,6.4,17.74,7.16,3.5),(30.5,10.7,31.5,11.7,3.5),(22.35,9.525,23.85,9.935,3.5)]:
    cx,cy=_m((s0+s1)/2,(t0+t1)/2); XR.append([round(cx,3),round(cy,3),round(s1-s0,3),round(t1-t0,3),h])
LAYJ = json.load(open(S + 'layout3d.json', encoding='utf-8'))
data = json.dumps({'lay': LAYJ, 'xr': XR, 'poly': polyM, 'benches': benchM, 'area': round(area, 1), 'gaps': gapL, 'clear': clrL, 'walls': wallL})
three = open(S+'three.min.js', encoding='utf-8').read()
orbit = open(S+'OrbitControls.js', encoding='utf-8').read()
html = open(S+'tpl.html', encoding='utf-8').read()
html = html.replace('/*THREE*/', three).replace('/*ORBIT*/', orbit).replace('/*DATA*/', data)
os.makedirs(OUT, exist_ok=True)
open(OUT+'C1_Void_380m2.html', 'w', encoding='utf-8').write(html.replace('/*NOB*/', 'false'))
open(OUT+'C1_Void_380m2_empty.html', 'w', encoding='utf-8').write(html.replace('/*NOB*/', 'true'))
print('written', len(html)); import sys; sys.exit(0)  # the layered SVG is now maintained by build_layout.py (do not regenerate)

# ---------------- SVG export (Inkscape layers). 1 m = 10 user units (= 1 mm at 1:100)
U = 10
allx = [p[0] for p in polyM]; ally = [p[1] for p in polyM]
minx, maxx, miny, maxy = min(allx), max(allx), min(ally), max(ally)
pad = 6
vx, vy = (minx-pad)*U, (-(maxy+pad))*U
vw, vh = (maxx-minx+2*pad)*U, (maxy-miny+2*pad+9)*U
X = lambda x: round(x*U, 1)
Y = lambda y: round(-y*U, 1)
def path(pts, close=True): return 'M ' + ' L '.join(f'{X(a)},{Y(b)}' for a, b in pts) + (' Z' if close else '')
def text(x, y, s, col, size=5, anchor='middle'):
    return (f'<text x="{X(x)}" y="{Y(y)}" font-size="{size}" text-anchor="{anchor}" fill="{col}" font-family="Segoe UI, Arial, sans-serif" '
            f'font-weight="600" stroke="#fff" stroke-width="1.6" paint-order="stroke" stroke-linejoin="round">{s}</text>')
def layer(i, label, body): return f'<g inkscape:groupmode="layer" inkscape:label="{label}" id="{i}">\n{body}\n</g>\n'
L = []
L.append(layer('l-outline', '01 Outline C1 Void (purple)',
  f'<path d="{path(polyM)}" fill="#7b2cbf" fill-opacity="0.35" stroke="#57068c" stroke-width="1.2"/>'))
from math import floor, ceil
def clipline(horizontal, c):
    # intersections of grid line (y=c if horizontal else x=c) with polygon edges, paired into inside segments
    ts = []
    for (a, b) in PE:
        p1, p2 = (a[1], b[1]) if horizontal else (a[0], b[0])
        if (p1 > c) != (p2 > c):
            t = (c-p1)/(p2-p1)
            ts.append(a[0]+t*(b[0]-a[0]) if horizontal else a[1]+t*(b[1]-a[1]))
    ts.sort()
    return [(ts[i], ts[i+1]) for i in range(0, len(ts)-1, 2)]
gx0 = floor(minx/0.5)*0.5; gy0 = floor(miny/0.5)*0.5
minor = []; major = []
k = 0
while gx0+k*0.5 <= maxx:
    c = gx0+k*0.5
    for s0, s1 in clipline(False, c):
        (major if abs(c/5-round(c/5)) < 1e-6 else minor).append(f'M {X(c)},{Y(s0)} L {X(c)},{Y(s1)}')
    k += 1
k = 0
while gy0+k*0.5 <= maxy:
    c = gy0+k*0.5
    for s0, s1 in clipline(True, c):
        (major if abs(c/5-round(c/5)) < 1e-6 else minor).append(f'M {X(s0)},{Y(c)} L {X(s1)},{Y(c)}')
    k += 1
L.append(layer('l-grid', '01b Grid 0.5 m (floor area, major every 5 m)',
  f'<path id="grid-minor" d="{" ".join(minor)}" stroke="#9ca3af" stroke-width="0.15" fill="none"/>\n'
  f'<path id="grid-major" d="{" ".join(major)}" stroke="#6b7280" stroke-width="0.35" fill="none"/>'))
print('grid segs', len(minor), len(major))
# ---- grid parallel to the 31.54 m wall (rotated frame, origin = wall start)
wl = max(wallL, key=lambda w: w[4]); o0 = (wl[0], wl[1])
ux, uy = (wl[2]-wl[0])/wl[4], (wl[3]-wl[1])/wl[4]; nx_, ny_ = -uy, ux
fwd = lambda p: ((p[0]-o0[0])*ux+(p[1]-o0[1])*uy, (p[0]-o0[0])*nx_+(p[1]-o0[1])*ny_)
back = lambda s, t: (o0[0]+s*ux+t*nx_, o0[1]+s*uy+t*ny_)
RP = [fwd(p) for p in polyM]; RE = edges(RP)
def rclip(horizontal, c):
    ts = []
    for a, b in RE:
        p1, p2 = (a[1], b[1]) if horizontal else (a[0], b[0])
        if (p1 > c) != (p2 > c):
            t = (c-p1)/(p2-p1); ts.append(a[0]+t*(b[0]-a[0]) if horizontal else a[1]+t*(b[1]-a[1]))
    ts.sort(); return [(ts[i], ts[i+1]) for i in range(0, len(ts)-1, 2)]
rs_ = [p[0] for p in RP]; rt_ = [p[1] for p in RP]
rmin = []; rmaj = []
def addr(a, b, c, horizontal):
    pa = back(a, c) if horizontal else back(c, a); pb = back(b, c) if horizontal else back(c, b)
    (rmaj if abs(c/5-round(c/5)) < 1e-6 else rmin).append(f'M {X(pa[0])},{Y(pa[1])} L {X(pb[0])},{Y(pb[1])}')
k = ceil(min(rs_)/0.5)
while k*0.5 <= max(rs_):
    c = k*0.5
    for s0, s1 in rclip(False, c): addr(s0, s1, c, False)
    k += 1
k = ceil(min(rt_)/0.5)
while k*0.5 <= max(rt_):
    c = k*0.5
    for s0, s1 in rclip(True, c): addr(s0, s1, c, True)
    k += 1
from math import degrees, atan2
ang = degrees(atan2(uy, ux))
L.append(layer('l-grid-wall', '01c Grid 0.5 m parallel to 31.54 m wall (%.1f deg, origin at wall start)' % ang,
  f'<path id="gridw-minor" d="{" ".join(rmin)}" stroke="#0891b2" stroke-opacity="0.7" stroke-width="0.15" fill="none"/>\n'
  f'<path id="gridw-major" d="{" ".join(rmaj)}" stroke="#0e7490" stroke-width="0.35" fill="none"/>'))
print('wall-grid segs', len(rmin), len(rmaj), 'angle', ang)
L.append(layer('l-benches', '02 Benches 67 (1.8 x 0.8 m)',
  '\n'.join(f'<path d="{path(b)}" fill="#ffffff" fill-opacity="0.55" stroke="#dc2626" stroke-width="0.6"/>' for b in benchM)))
wb = []
for w in wallL:
    mx, my = (w[0]+w[2])/2, (w[1]+w[3])/2; dx, dy = w[2]-w[0], w[3]-w[1]; Ln = hypot(dx, dy)
    nx, ny = w[5], w[6]
    o = 1.2; a = (w[0]+nx*o, w[1]+ny*o); b = (w[2]+nx*o, w[3]+ny*o)
    wb.append(f'<path d="{path([(w[0],w[1]),a,b,(w[2],w[3])],False)}" fill="none" stroke="#2563eb" stroke-width="0.5"/>')
    wb.append(text(mx+nx*(o+0.9), my+ny*(o+0.9)-0.3, f'{w[4]:.2f} m', '#2563eb'))
L.append(layer('l-walls', '03 Dimensions - wall lengths', '\n'.join(wb)))
def dl(arr, col):
    o = []
    for d in arr:
        o.append(f'<path d="{path([(d[0],d[1]),(d[2],d[3])],False)}" stroke="{col}" stroke-width="0.6" fill="none"/>')
        for q in ((d[0],d[1]),(d[2],d[3])): o.append(f'<circle cx="{X(q[0])}" cy="{Y(q[1])}" r="1" fill="{col}"/>')
        o.append(text((d[0]+d[2])/2, (d[1]+d[3])/2-0.8, f'{d[4]:.2f} m', col, 4.5))
    return '\n'.join(o)
L.append(layer('l-gaps', '04 Dimensions - bench to bench gaps', dl(gapL, '#16a34a')))
L.append(layer('l-clear', '05 Dimensions - bench to wall clearance', dl(clrL, '#ea580c')))
ov = [f'<path d="{path([(minx,miny-2),(maxx,miny-2)],False)}" stroke="#dc2626" stroke-width="0.6" fill="none"/>',
      text((minx+maxx)/2, miny-2.8, f'{maxx-minx:.1f} m', '#dc2626', 5.5),
      f'<path d="{path([(maxx+2,miny),(maxx+2,maxy)],False)}" stroke="#dc2626" stroke-width="0.6" fill="none"/>',
      text(maxx+3.2, (miny+maxy)/2, f'{maxy-miny:.1f} m', '#dc2626', 5.5, 'start')]
L.append(layer('l-overall', '06 Dimensions - overall', '\n'.join(ov)))
sy = miny-6; sb = []
for k in range(4):
    sb.append(f'<rect x="{X(minx+k*2.5)}" y="{Y(sy)-2.5}" width="{2.5*U}" height="5" fill="{"#161a22" if k%2==0 else "#fff"}" stroke="#161a22" stroke-width="0.5"/>')
for m_ in (0, 5, 10): sb.append(text(minx+m_, sy-1.2, f'{m_}' + (' m' if m_ == 10 else ''), '#161a22', 5))
sb.append(text(minx+5, sy+1.8, 'Scale bar 10 m (1 m = 10 units, 1:100 at mm)', '#161a22', 4))
L.append(layer('l-scale', '07 Scale bar', '\n'.join(sb)))
L.append(layer('l-title', '08 Title', text(minx, maxy+4.5, 'C1 Void - Level 00 - up to 380 m2 (polygon by scale %.1f m2). Drawing-derived, not surveyed.' % area, '#161a22', 6, 'start')))
svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
       f'width="{round(vw)}mm" height="{round(vh)}mm" viewBox="{round(vx)} {round(vy)} {round(vw)} {round(vh)}">\n'
       f'<rect x="{round(vx)}" y="{round(vy)}" width="{round(vw)}" height="{round(vh)}" fill="#ffffff"/>\n' + ''.join(L) + '</svg>\n')
open(OUT+'C1_Void_380m2_layers.svg', 'w', encoding='utf-8').write(svg)
print('svg', len(svg))


