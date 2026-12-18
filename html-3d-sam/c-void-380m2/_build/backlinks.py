import re
D = "C:/data/AI-LLM-stuff/ctp-space-expansion/drawings-pdf/html-3d-sam/c-void-380m2/"
MARK = "<!--back-to-main-->"

def pill(href, side="left"):
    return (MARK + '<a href="' + href + '" id="back-to-main" style="position:fixed;'+side+':12px;bottom:12px;z-index:2147483000;'
            'padding:7px 13px;border-radius:99px;background:rgba(87,6,140,.92);color:#fff;font:600 13px/1.2 Segoe UI,Arial,sans-serif;'
            'text-decoration:none;box-shadow:0 2px 10px rgba(0,0,0,.25);opacity:.85" '
            'onmouseover="this.style.opacity=1" onmouseout="this.style.opacity=.85">&larr; Main page</a>')

for f, href, side in [("kinesis/modular_halls.html", "../index.html", "right"), ("kinesis/KINESIS_Water_Tanks_pitch.html", "../index.html", "left")]:
    s = open(D + f, encoding="utf-8").read()
    s = re.sub(re.escape(MARK) + r'<a href="[^"]*" id="back-to-main".*?</a>', "", s, flags=re.S)
    i = s.rfind("</body>")
    assert i > 0, f
    s = s[:i] + pill(href, side) + s[i:]
    open(D + f, "w", encoding="utf-8").write(s)
    print("added to", f, len(s))
