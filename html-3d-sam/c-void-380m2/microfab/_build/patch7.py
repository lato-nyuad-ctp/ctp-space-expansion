import re
R = r"C:\data\AI-LLM-stuff\ctp-space-expansion\drawings-pdf\html-3d-sam\c-void-380m2" + "\\"
MB = R + r"microfab\_build" + "\\"
CB = R + r"_build" + "\\"
def edit(path, pairs, regex=False):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        assert a in s, (path[-30:], a[:70])
        s = s.replace(a, b, 1)
    open(path, "w", encoding="utf-8").write(s)

# ---------------- Micro-fabrication CTP: heights 2.5 m (fume hoods, wet bench, Nanoscribe), 1.5 m (the rest)
edit(MB + "build_microfab.py", [
    ('("Fume hood 1", "photo", 0.15, 0.9, 0.9, 1.5, 2.4,', '("Fume hood 1", "photo", 0.15, 0.9, 0.9, 1.5, 2.5,'),
    ('("Fume hood 2", "photo", 0.15, 2.5, 0.9, 1.5, 2.4,', '("Fume hood 2", "photo", 0.15, 2.5, 0.9, 1.5, 2.5,'),
    ('("Nanoscribe", "photo", 1.8, 0.2, 1.4, 1.0, 1.8,', '("Nanoscribe", "photo", 1.8, 0.2, 1.4, 1.0, 2.5,'),
    ('("Mask aligner", "photo", 3.4, 0.2, 1.5, 1.1, 1.7,', '("Mask aligner", "photo", 3.4, 0.2, 1.5, 1.1, 1.5,'),
    ('("Laser writer", "photo", 2.6, 2.9, 1.6, 1.2, 1.6,', '("Laser writer", "photo", 2.6, 2.9, 1.6, 1.2, 1.5,'),
    ('("Optical microscope", "metro", 4.2, 8.3, 0.9, 0.8, 1.6,', '("Optical microscope", "metro", 4.2, 8.3, 0.9, 0.8, 1.5,'),
    ('("Vision 300 RIE", "etch", 6.6, 0.3, 1.5, 1.4, 1.9,', '("Vision 300 RIE", "etch", 6.6, 0.3, 1.5, 1.4, 1.5,'),
    ('("Kurt Lesker PVD75", "etch", 8.6, 0.3, 1.6, 1.3, 2.0,', '("Kurt Lesker PVD75", "etch", 8.6, 0.3, 1.6, 1.3, 1.5,'),
    ('("Wet bench", "etch", 6.5, 5.9, 0.9, 2.4, 2.2,', '("Wet bench", "etch", 6.5, 5.9, 0.9, 2.4, 2.5,'),
    ('("Plasma cleaner", "etch", 9.6, 6.0, 0.7, 0.8, 1.4,', '("Plasma cleaner", "etch", 9.6, 6.0, 0.7, 0.8, 1.5,'),
])
# 3D viewer: no safety shower, eyewash, EPO / extinguisher / gas-detector markers (exits, doors and egress routes stay)
q = open(MB + "mf_tpl.html", encoding="utf-8").read()
# shower block
i = q.index("var sh=D.shower;")
j = q.index("// ---- safety")
q = q[:i] + q[j:]
# eyewash + safety markers inside the safety IIFE
a = q.index("(function(){var ew=D.eyewash;")
b = q.index(" D.routes.forEach(function(r){ln(gSafe")
q = q[:a] + "(function(){\n" + q[b:]
q = q.replace("<label><input type=\"checkbox\" id=\"c-safe\" checked> Safety: shower, eyewash, EPO, extinguishers, egress</label>", "<label><input type=\"checkbox\" id=\"c-safe\" checked> Egress routes to the emergency exit</label>")
open(MB + "mf_tpl.html", "w", encoding="utf-8").write(q)

# ---------------- C1 Void viewer: same heights for the cleanroom devices; no showers / eyewash
edit(CB + "build_layout.py", [
    ('("KRIOS", 3.5), ("SPECTRA", 3.2), ("TALOS", 2.6), ("SCIOS", 2.2), ("APREO", 2.2), ("E-BEAM", 2.1), ("FUME", 2.4), ("PVD", 2.0),\n                 ("ALD", 1.8), ("RIE", 1.8), ("LASER", 1.6), ("MASK", 1.7), ("NANO", 1.8), ("MICROSCOPE", 1.6), ("SPIN", 0.95), ("DEVELOP", 0.95), ("WET", 0.95)]:',
     '("KRIOS", 3.5), ("SPECTRA", 3.2), ("TALOS", 2.6), ("SCIOS", 2.2), ("APREO", 2.2), ("FUME", 2.5), ("WET", 2.5), ("NANO", 2.5)]:'),
    ("    return 1.3\n", "    return 1.5\n"),
    ("           showers=[dict(n=\"SS1\", s=30.95, t=5.28), dict(n=\"SS2\", s=SP0 + 0.35, t=7.0)],\n", "           showers=[],\n"),
    ("           eyewash=[dict(n=\"EW1\", s=30.5, t=4.45), dict(n=\"EW2\", s=SP0 + 0.35, t=7.8), dict(n=\"EW3\", s=26.7, t=4.85), dict(n=\"EW4\", s=SH0 + 0.4, t=5.4), dict(n=\"EW5\", s=SH0 + 0.4, t=7.2)])",
     "           eyewash=[])"),
])
edit(CB + "tpl.html", [("Exits, showers, eyewash</label>", "Emergency exits (F1-F3)</label>")])
print("patched")
