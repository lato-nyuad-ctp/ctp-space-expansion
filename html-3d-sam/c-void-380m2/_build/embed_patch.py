"""Hide the 'Main page' links when a page is shown inside the slide show iframe (idempotent). Run after rebuilding any page."""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep
PAGES = ["C1_Void_380m2.html", "C1_Void_380m2_empty.html", "plan.html", "microfab/MicroFab_CTP_3D.html", "microfab/MicroFab_CTP_plan.html",
         "em-b2/EM_B2_RM201_202_3D.html", "em-b2/EM_B2_RM201_202_plan.html", "transition/MicroFab_to_C1Void.html", "transition/EM_to_C1Void.html",
         "kinesis/modular_halls.html", "kinesis/KINESIS_Water_Tanks_pitch.html"]
SNIP = "<script>/*embed*/if(window.top!==window.self){document.querySelectorAll('a').forEach(function(a){if(/Main page/.test(a.textContent))a.style.display='none'})}</script>"
for p in PAGES:
    s = open(R + p, encoding="utf-8").read()
    if "/*embed*/" in s: print("already", p); continue
    i = s.rfind("</body>")
    assert i > 0, p
    open(R + p, "w", encoding="utf-8").write(s[:i] + SNIP + s[i:])
    print("patched", p)
