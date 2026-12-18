import { readFileSync, writeFileSync } from "node:fs";
const D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/";
const SVG = "C1_Void_380m2_layers_EM_cleanroom.svg";
const css = `:root{--ink:#161a22;--ink2:#4b5363;--line:#e3e6eb;--accent:#57068c;--soft:#f1e8fa}
*{box-sizing:border-box}html,body{margin:0;min-height:100%;font:14px/1.5 "Segoe UI",Inter,system-ui,sans-serif;color:var(--ink);background:#f5f6f8}
a{color:var(--accent)}main{max-width:900px;margin:0 auto;padding:40px 20px 60px}h1{margin:0 0 4px;font-size:26px}p.lead{color:var(--ink2);margin:0 0 24px}
h2.sec{margin:38px 0 4px;font-size:22px;padding-bottom:6px;border-bottom:2px solid var(--accent)}p.seclead{color:var(--ink2);margin:6px 0 16px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.card{display:block;background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px;text-decoration:none;color:inherit;box-shadow:0 1px 2px rgba(16,24,40,.06)}
.card:hover{border-color:var(--accent);box-shadow:0 8px 24px rgba(87,6,140,.14)}.card h3{margin:0 0 6px;font-size:18px;color:var(--accent)}.card p{margin:0 0 10px;color:var(--ink2)}
.card span{font-weight:600;font-size:13px}.sub{margin-top:18px;font-size:13px;color:var(--ink2)}.note{margin-top:30px;font-size:12px;color:#7a8292}`;
const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CTP space plans: C1 Void and Kinesis</title><style>${css}</style></head><body><main>
<h1>CTP space plans</h1>
<p class="lead">NYU Abu Dhabi &mdash; Core Technology Platforms space proposals.</p>

<h2 class="sec">C1 Void &middot; Level 00</h2>
<p class="seclead">NYUAD Campuswide Layout &mdash; Opportunity Spaces for Research. Area: up to 380 m&sup2; (polygon by scale 383.9 m&sup2;), about 32.5 &times; 19.0 m.</p>
<div class="cards">
<a class="card" href="C1_Void_380m2.html"><h3>3D viewer</h3><p>Interactive model: orbit, zoom, 67 scale benches, scale bar, wall lengths, bench-to-bench gaps, bench-to-wall clearances and the existing wall and columns.</p><span>Open the 3D viewer &rarr;</span></a>
<a class="card" href="plan.html"><h3>Layered plan: EM + cleanroom</h3><p>The 2D plan with toggleable layers: proposed cleanroom, TEM and SEM suites, shared rooms, safety and egress, MEP schematic and area schedule, over the outline, grids and dimensions.</p><span>Open the plan &rarr;</span></a>
</div>
<p class="sub">Also: <a href="C1_Void_380m2_empty.html">3D viewer without benches</a> &middot; <a href="${SVG}" download>Download the layered SVG (Inkscape)</a></p>

<h2 class="sec">Micro-fabrication CTP &middot; ERB C1 First Floor</h2>
<p class="seclead">Cleanroom layout (schematic) in the existing 10.5 &times; 9.1 m Micro-fabrication CTP room: gowning, photolitho, metrology, corridor and etch &amp; deposition, with emergency exit and safety shower.</p>
<div class="cards">
<a class="card" href="microfab/MicroFab_CTP_3D.html"><h3>3D viewer</h3><p>Interactive model with walls, equipment, clearances, doors, exits, safety and the sheet linework as an underlay.</p><span>Open the 3D viewer &rarr;</span></a>
<a class="card" href="microfab/MicroFab_CTP_plan.html"><h3>Layered plan (SVG)</h3><p>The 2D plan with toggleable layers: rooms, equipment, clearances, safety, MEP, dimensions and area schedule.</p><span>Open the plan &rarr;</span></a>
</div>
<p class="sub">Also: <a href="microfab/MicroFab_CTP_layers.svg" download>Download the layered SVG (Inkscape)</a></p>

<h2 class="sec">EM Mat &amp; Microscopy &middot; ERB C1 B2</h2>
<p class="seclead">RM 201 Analytical &amp; EM Lab (the whole light-blue zone of the sheet) and RM 202 Analytical &amp; Materials Lab, 15.4 &times; 10.7 m overall, with the devices from the CTP EM Mat &amp; microscopy lab drawing mapped onto the B2 sector sheet. One door per room; utilities are placeholder blocks: 12 in the utility section of RM 201 and 8 in the parking area.</p>
<div class="cards">
<a class="card" href="em-b2/EM_B2_RM201_202_3D.html"><h3>3D viewer</h3><p>Interactive model with walls, Scios, Quanta, Apreo, Raman, AFM, NanoIndent, Ellipsometer and the bench scopes, plus the utility placeholder blocks (RM 201 section and parking area) and the sheet linework as an underlay.</p><span>Open the 3D viewer &rarr;</span></a>
<a class="card" href="em-b2/EM_B2_RM201_202_plan.html"><h3>Layered plan (SVG)</h3><p>The 2D plan with toggleable layers: sheet underlay, utility placeholder blocks, rooms, walls and doors, devices per room, dimensions and the device schedule.</p><span>Open the plan &rarr;</span></a>
</div>
<p class="sub">Also: <a href="em-b2/EM_B2_RM201_202_layers.svg" download>Download the layered SVG (Inkscape)</a></p>

<h2 class="sec">Transition to C1 Void &middot; Level 00</h2>
<p class="seclead">How today&rsquo;s CTP spaces move into the C1 Void cleanroom and EM suites, device by device. Micro-fabrication and EM Mat &amp; Microscopy.</p>
<div class="cards">
<a class="card" href="transition/MicroFab_to_C1Void.html"><h3>Micro-fabrication &rarr; C1 Void</h3><p>An animated transition: today&rsquo;s devices move from the CTP room to their place in the C1 Void cleanroom, phase by phase, then the devices that do not exist today appear. Both plans at the same scale.</p><span>Open the transition &rarr;</span></a>
<a class="card" href="transition/EM_to_C1Void.html"><h3>EM Mat &amp; Microscopy &rarr; C1 Void</h3><p>The same animation for the EM rooms: Scios, Quanta, Apreo and the Talos move to the SEM and TEM suites, KRIOS and SPECTRA ULTRA appear, and the instruments with no place in C1 Void yet stay behind.</p><span>Open the transition &rarr;</span></a>
</div>

<h2 class="sec">Kinesis Plan</h2>
<p class="seclead">Kinesis drone research space concepts for the Water Tanks, Basement 2.</p>
<div class="cards">
<a class="card" href="kinesis/modular_halls.html"><h3>Modular experiment halls</h3><p>Water Tanks B2 concept: two compartments set up as modular halls, with configurations for flight, open volume, industrial plant and terrain.</p><span>Open the 3D model &rarr;</span></a>
<a class="card" href="kinesis/KINESIS_Water_Tanks_pitch.html"><h3>Kinesis Water Tanks pitch</h3><p>The pitch for the Kinesis space in the Water Tanks, Basement 2.</p><span>Open the pitch &rarr;</span></a>
</div>

<p class="note">C1 Void and Micro-fabrication layouts are drawing-derived concepts from sheet 5 of "2601209-Campus Research Opportunity Spaces.pdf", scaled from the benches drawn on the sheet, not surveyed. Tool footprints are placeholders subject to manufacturer verification. Not for construction.</p>
</main></body></html>`;
writeFileSync(D + "contents.html", html, "utf8");
console.log("index", html.length);
