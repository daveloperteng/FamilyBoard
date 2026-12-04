"""Build the Kindle family board.
usage: python3 build_kindle.py <events_dir> <attrib_dir> <google.json> <template.html> <out.html> [--full]
--full wraps the page as a complete HTML document (for GitHub Pages); omit it for the claude.ai artifact.
events_dir / attrib_dir: ArtifactData list out_dir folders (one JSON per doc).
google.json: [{"cal": "<calendar id>", "t": title, "date": "YYYY-MM-DD", "s": "HH:MM", "e": "HH:MM", "allDay": bool}]
"""
import json, glob, sys, datetime
ev_dir, at_dir, gfile, tpl, out = sys.argv[1:6]
def docs(d):
    for f in sorted(glob.glob(d + "/*.json")):
        x = json.load(open(f)); yield x.get("data", x)
LABEL = {"da.teng.dt@gmail.com": "Da's calendar", "zzwanforever@gmail.com": "Zhong's calendar"}
evs = []
for d in docs(ev_dir):
    ppl = d.get("people") or ([d["person"]] if d.get("person") else [])
    title, en = d.get("title", ""), d.get("titleEn", "")
    if en and en.lower() not in title.lower() and any(ord(c) > 0x2e80 for c in title):
        title += " · " + en
    evs.append({"p": ppl, "t": title, "d": d.get("days") or [], "x": d.get("dates") or [],
                "s": d.get("start", ""), "e": d.get("end", ""), "dr": d.get("driver", "")})
att = {}
for a in docs(at_dir):
    ppl = a.get("people") or ([a["person"]] if a.get("person") else [])
    att[(a.get("calId", ""), a.get("title", "").strip())] = ppl
HINTS = {"amber": ["amber", "欣欣"], "avery": ["avery", "悦悦"], "aiden": ["aiden", "棒棒"]}
for g in json.load(open(gfile)):
    ppl = att.get((g["cal"], g["t"].strip())) or [k for k, hs in HINTS.items() if any(h in g["t"].lower() for h in hs)]
    evs.append({"p": ppl, "t": g["t"].strip(), "x": [g["date"]], "d": [], "s": g.get("s", ""), "e": g.get("e", ""),
                "all": bool(g.get("allDay")), "src": LABEL.get(g["cal"], "Google"), "dr": ""})
data = json.dumps(evs, ensure_ascii=False).replace("<", "\\u003c")
stamp = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-8))).strftime("%b %-d, %-I:%M %p")
html = open(tpl).read().replace("__DATA__", data).replace("__STAMP__", stamp)
if "--full" in sys.argv[6:]:
    html = ('<!doctype html><html><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>\n' + html + '\n</body></html>')
open(out, "w").write(html)
print(len(evs), "items")
