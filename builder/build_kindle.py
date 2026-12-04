"""Build the Kindle family board.
usage: python3 build_kindle.py <events_dir> <attrib_dir> <google.json> <template.html> <out.html> [--full]
--full wraps the page as a complete HTML document (for GitHub Pages); omit it for the claude.ai artifact.
events_dir / attrib_dir: ArtifactData list out_dir folders (one JSON per doc).
google.json: [{"cal": "<calendar id>", "t": title, "date": "YYYY-MM-DD", "s": "HH:MM", "e": "HH:MM", "allDay": bool}]
"""
import json, glob, sys, datetime, os, re
ev_dir, at_dir, gfile, tpl, out = sys.argv[1:6]
def docs(d):
    for f in sorted(glob.glob(d + "/*.json")):
        x = json.load(open(f)); yield x.get("data", x)
LABEL = {"da.teng.dt@gmail.com": "Da's calendar", "zzwanforever@gmail.com": "Zhong's calendar"}
CJK = re.compile(r"[\u2e80-\u9fff]")
TR_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "translations.json")
TR = json.load(open(TR_FILE)) if os.path.exists(TR_FILE) else {}
missing = set()
def zh(title):
    """Chinese line for an English title, from translations.json; records titles still missing."""
    t = title.strip()
    if CJK.search(t):
        return ""
    if TR.get(t):
        return TR[t]
    missing.add(t)
    return ""
evs = []
for d in docs(ev_dir):
    ppl = d.get("people") or ([d["person"]] if d.get("person") else [])
    title, en = d.get("title", ""), d.get("titleEn", "")
    if en and en.lower() not in title.lower() and any(ord(c) > 0x2e80 for c in title):
        title += " · " + en
    evs.append({"p": ppl, "t": title, "z": zh(title), "d": d.get("days") or [], "x": d.get("dates") or [],
                "s": d.get("start", ""), "e": d.get("end", ""), "dr": d.get("driver", "")})
att = {}
for a in docs(at_dir):
    ppl = a.get("people") or ([a["person"]] if a.get("person") else [])
    att[(a.get("calId", ""), a.get("title", "").strip())] = ppl
HINTS = {"amber": ["amber", "欣欣"], "avery": ["avery", "悦悦"], "aiden": ["aiden", "棒棒"]}
for g in json.load(open(gfile)):
    ppl = att.get((g["cal"], g["t"].strip())) or [k for k, hs in HINTS.items() if any(h in g["t"].lower() for h in hs)]
    evs.append({"p": ppl, "t": g["t"].strip(), "z": zh(g["t"]), "x": [g["date"]], "d": [], "s": g.get("s", ""), "e": g.get("e", ""),
                "all": bool(g.get("allDay")), "dr": ""})
data = json.dumps(evs, ensure_ascii=False).replace("<", "\\u003c")
stamp = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-8))).strftime("%b %-d, %-I:%M %p")
html = open(tpl).read().replace("__DATA__", data).replace("__STAMP__", stamp)
if "--full" in sys.argv[6:]:
    # Old Kindle browsers have no CSS variables: inline the light-theme values and drop theme blocks.
    m = re.search(r":root\s*\{([^}]*)\}", html)
    vals = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", m.group(1))) if m else {}
    html = re.sub(r"\s*@media \(prefers-color-scheme: dark\) \{.*?\}\s*\}", "", html, count=1, flags=re.S)
    html = re.sub(r"\s*:root\[data-theme=\"dark\"\] \{[^}]*\}", "", html, count=1)
    html = re.sub(r"var\((--[\w-]+)\)", lambda x: vals.get(x.group(1), x.group(0)), html)
    html = html.replace("box-sizing: border-box;", "-webkit-box-sizing: border-box; box-sizing: border-box;")
    html = html.replace("<title>Family Week Board</title>\n", "", 1)
    html = ('<!doctype html><html><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Family Week Board</title></head><body>\n' + html + '\n</body></html>')
open(out, "w").write(html)
miss_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "missing_translations.json")
json.dump(sorted(missing), open(miss_file, "w"), ensure_ascii=False, indent=1)
print(len(evs), "items;", len(missing), "titles missing a Chinese translation" + (" -> " + miss_file if missing else ""))
