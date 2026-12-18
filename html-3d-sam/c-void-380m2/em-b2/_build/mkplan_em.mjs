// Builds EM_B2_RM201_202_plan.html from the C1 Void plan template (pages.mjs) and EM_B2_RM201_202_layers.svg
import { readFileSync, writeFileSync } from "node:fs";
const ROOT = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/";
let s = readFileSync(ROOT + "_build/pages.mjs", "utf8");
const rep = (a, b) => { if (!s.includes(a)) throw new Error("missing: " + a.slice(0, 60)); s = s.split(a).join(b); };
rep('const D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/";', 'const D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/em-b2/";');
rep('"C1_Void_380m2_layers_EM_cleanroom.svg", "utf8"', '"EM_B2_RM201_202_layers.svg", "utf8"');
rep("<title>C1 Void, Level 00 - layered plan (up to 380 m2)</title>", "<title>EM Mat &amp; Microscopy, ERB C1 B2 RM 201 + 202 - layered plan</title>");
rep("<b>C1 Void &middot; Level 00 &middot; layered plan</b><small>NYUAD Campuswide Layout - Opportunity Spaces for Research &middot; up to 380 m&sup2;</small>", "<b>EM Mat &amp; Microscopy &middot; ERB C1 B2 &middot; RM 201 + RM 202 &middot; layered plan</b><small>Layout (schematic) &middot; 15.4 x 10.7 m &middot; from ERBC1B1EM201_202.pdf and the CTP EM Mat &amp; microscopy lab SVG</small>");
rep('<a class="btn" href="index.html">&larr; Main page</a><a class="btn" href="C1_Void_380m2.html">3D viewer</a><a class="btn" href="C1_Void_380m2_layers_EM_cleanroom.svg" download>', '<a class="btn" href="../index.html">&larr; Main page</a><a class="btn" href="EM_B2_RM201_202_3D.html">3D viewer</a><a class="btn" href="EM_B2_RM201_202_layers.svg" download>');
rep('<button class="btn" id="wall">Level to 31.54 m wall</button>', '<button class="btn" id="wall">Rotate 90&deg;</button>');
rep("tween({a:shortest(12.476)},450)", "tween({a:shortest(90)},450)");
rep("var home=[-190,-140,385,300]", "var home=[-45,-45,420,290]");
rep("-m[1]/10]", "m[1]/10]");
rep("<p>Scale: 1 m = 10 units (1:100 at mm). Distances are scaled from the 67 benches drawn on the sheet (1.8 x 0.8 m); drawing-derived, not surveyed.</p>", "<p>Scale: 1 m = 10 units (1:100 at mm), taken from the vector sheet (0.1504 m per PDF point) and the SVG (37.5 units per metre). Device footprints are traced from the SVG; door positions are assumed. Not surveyed.</p>");
// ---- mark furniture / devices tool
const ui = readFileSync(ROOT + "em-b2/_build/marks_ui.html", "utf8");
const inj = readFileSync(ROOT + "em-b2/_build/marks_inject.js", "utf8");
rep("<h2>Measure</h2>", ui + "<h2>Measure</h2>");
rep("render();window.__plan=", inj + "\nrender();window.__plan=");
rep("overlay.querySelectorAll('text').forEach(function(t){t.setAttribute('transform','rotate('+(-angle)+' '+t.getAttribute('x')+' '+t.getAttribute('y')+')')});",
    "[].concat([].slice.call(overlay.querySelectorAll('text')),marksG?[].slice.call(marksG.querySelectorAll('text')):[]).forEach(function(t){t.setAttribute('transform','rotate('+(-angle)+' '+t.getAttribute('x')+' '+t.getAttribute('y')+')')});");
rep("if(!ptrs[e.pointerId]){if(measuring&&mpts.length===1)drawMeasure(m);readout();return}", "if(!ptrs[e.pointerId]){if(measuring&&mpts.length===1)drawMeasure(m);if(marking)ghost(m);readout();return}");
rep("if(tap&&measuring)addMeasure(e);", "if(tap&&measuring)addMeasure(e);else if(tap&&marking)addMark(e);");
rep("if(!measuring)zoomAt(1.8,e.clientX,e.clientY)", "if(!measuring&&!marking)zoomAt(1.8,e.clientX,e.clientY)");
rep("addEventListener('keydown',function(e){var s=", "addEventListener('keydown',function(e){if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;var s=");


s = s.replace(/const index = readFileSync\(D \+ "index.html", "utf8"\);\n/, "");
s = s.replace('writeFileSync(D + "plan.html", plan, "utf8");', 'writeFileSync(D + "EM_B2_RM201_202_plan.html", plan, "utf8");');
s = s.replace(/console\.log\("plan", plan\.length, "index kept", index\.length\);/, 'console.log("em plan", plan.length);');
writeFileSync(ROOT + "em-b2/_build/_pages_em.mjs", s, "utf8");
console.log("generated _pages_em.mjs");
