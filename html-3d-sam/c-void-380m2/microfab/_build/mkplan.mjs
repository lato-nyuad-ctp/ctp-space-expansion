// Builds MicroFab_CTP_plan.html from the C1 Void plan template (pages.mjs) and MicroFab_CTP_layers.svg
import { readFileSync, writeFileSync } from "node:fs";
const ROOT = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/";
let s = readFileSync(ROOT + "_build/pages.mjs", "utf8");
const rep = (a, b) => { if (!s.includes(a)) throw new Error("missing: " + a.slice(0, 60)); s = s.split(a).join(b); };
rep('const D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/";', 'const D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/microfab/";');
rep('"C1_Void_380m2_layers_EM_cleanroom.svg", "utf8"', '"MicroFab_CTP_layers.svg", "utf8"');
rep("<title>C1 Void, Level 00 - layered plan (up to 380 m2)</title>", "<title>Micro-fabrication CTP, ERB C1 First Floor - layered plan</title>");
rep("<b>C1 Void &middot; Level 00 &middot; layered plan</b><small>NYUAD Campuswide Layout - Opportunity Spaces for Research &middot; up to 380 m&sup2;</small>", "<b>Micro-fabrication CTP &middot; ERB C1 First Floor &middot; layered plan</b><small>Cleanroom layout (schematic) &middot; 10.53 x 9.10 m &middot; from ERBC1FFSec2-MF.pdf and MicroFab_Cleanroom layout.pdf</small>");
rep('<a class="btn" href="index.html">&larr; Main page</a><a class="btn" href="C1_Void_380m2.html">3D viewer</a><a class="btn" href="C1_Void_380m2_layers_EM_cleanroom.svg" download>', '<a class="btn" href="../index.html">&larr; Main page</a><a class="btn" href="MicroFab_CTP_3D.html">3D viewer</a><a class="btn" href="MicroFab_CTP_layers.svg" download>');
rep('<button class="btn" id="wall">Level to 31.54 m wall</button>', '<button class="btn" id="wall">Rotate 90&deg;</button>');
rep("tween({a:shortest(12.476)},450)", "tween({a:shortest(90)},450)");
rep("var home=[-190,-140,385,300]", "var home=[-22,-32,165,175]");
rep("-m[1]/10]", "m[1]/10]");
rep("<p>Scale: 1 m = 10 units (1:100 at mm). Distances are scaled from the 67 benches drawn on the sheet (1.8 x 0.8 m); drawing-derived, not surveyed.</p>", "<p>Scale: 1 m = 10 units (1:100 at mm), taken from the vector sheet (150.4 mm per PDF point). The room layout is schematic: tool footprints and clearances are placeholders to verify with vendors. Not surveyed.</p>");


s = s.replace(/const index = readFileSync\(D \+ "index.html", "utf8"\);\n/, "");
s = s.replace('writeFileSync(D + "plan.html", plan, "utf8");', 'writeFileSync(D + "MicroFab_CTP_plan.html", plan, "utf8");');
s = s.replace(/console\.log\("plan", plan\.length, "index kept", index\.length\);/, 'console.log("microfab plan", plan.length);');
writeFileSync(ROOT + "microfab/_build/_pages_mf.mjs", s, "utf8");
console.log("generated _pages_mf.mjs");
