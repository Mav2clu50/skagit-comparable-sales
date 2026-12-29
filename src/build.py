"""Builds the one page tool from its parts.

    python3 src/build.py            office view, written to index.html
    python3 src/build.py public     public view, written to public.html

The homes are packed inside the page. They come from src/homes.gz when that file is there,
and otherwise from the index.html already in the repository, so a code change never needs the raw data.
Each page has its own version number, in src/versions.json, and its own standard settings, in src/settings-office.js and
src/settings-public.js. A settings file saved from the office page can stand in for them: src/house.json for the office page,
src/house-public.json for the public page. Neither one reaches the other page.
The respond or stipulate lines are taken out of that file on the way in, because anything built here is public.

The two pages are separate files. Office only code sits between /*OFFICE*/ and /*/OFFICE*/ in src, or in group.js, ownerview.js,
packet.js and petition.js, and is cut out of the public page. The build stops if any of it is left.
"""
import base64, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
rd = lambda f: open(os.path.join(here, f), encoding="utf-8").read()
b64 = lambda f: base64.b64encode(open(os.path.join(here, f), "rb").read()).decode()

def public_data(d):
    """Takes the land tables, codes, and steps out of the homes, and puts in only the answers: view, bank, home site value, and cycle.
    The office page works those out, so build it first. Needs Playwright with Chrome."""
    import gzip, struct
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        path = os.environ.get("CHROME")
        try: b = p.chromium.launch(**({"executable_path": path} if path else {}))
        except Exception: b = p.chromium.launch(channel="chrome")
        g = b.new_page(); g.set_default_timeout(300000); g.route(re.compile(r"^https?://"), lambda r: r.abort())
        g.goto("file://" + os.path.join(root, "index.html")); g.wait_for_function("() => window.__app && !document.getElementById('dat').textContent && __app.S.D.parcels.length > 5000")
        r = g.evaluate("() => { const o = {id: []}, K = ['ls', 'vg', 'bk', 'cy', 'vt', 'view']; for (const k of K) o[k] = []; for (const p of __app.S.D.parcels) { o.id.push(+p.id.slice(1)); for (const k of K) o[k].push(p[k] || p[k] === 0 ? p[k] : null); } return o; }"); b.close()
    raw = gzip.decompress(base64.b64decode(d)); n = struct.unpack("<I", raw[:4])[0]; J = json.loads(raw[4:4 + n])
    if J["id"] != r["id"]: sys.exit("The office page holds different homes. Run python3 src/build.py first.")
    for k in ("lf", "lh", "bv"): J["c"].pop(k, None)
    for k in ("sub", "pl"): J["w"].pop(k, None)
    for k in ("ls", "vg", "bk", "cy", "vt"): J["c"][k] = r[k]
    W = [None]; at = {None: 0}
    for v in r["view"]:
        if v not in at: at[v] = len(W); W.append(v)
    J["w"]["view"] = [[at[v] for v in r["view"]], W]; J["pub"] = 1
    j = json.dumps(J, separators=(",", ":"), ensure_ascii=False).encode()
    return base64.b64encode(gzip.compress(struct.pack("<I", len(j)) + j + raw[4 + n:], 9, mtime=0)).decode()

def public_rule():
    """The public page's standard settings, under other names, so the office page can show what an owner sees."""
    f = os.path.join(here, "house-public.json"); h = json.loads(rd("house-public.json")) if os.path.exists(f) else {}
    return rd("settings-public.js").replace("const DEF=", "const DEFP=") + "const BAKEDP=" + json.dumps(h.get("cfg", h)) + ";\n"

view = "public" if "public" in sys.argv[1:] else "office"
sheet = rd("skagit-tool-style.css"); look, fonts = sheet.split("/* Fonts, built in", 1)  # the shared Skagit style, with its fonts at the end
t = rd("tpl.html").replace("/*FONTS*/", "/* Fonts, built in" + fonts).replace("/*STYLE*/", look + rd("look.css"))
for key, f in [("I18N", "i18n.js"), ("ESDICT", "es.js"), ("ENGINE", "engine.js"), ("BASE", "base.js"), ("SAMPLE", "sample.js"), ("IO", "io.js"), ("PACK", "pack.js"), ("FIND", "find.js"), ("APP", "app.js")]:
    t = t.replace(f"/*{key}*/", rd(f))
# the public page never gets the land tables or the modifiers. Its homes come with the answers already worked out
stub = "const LYR=0,LTAB={},LMOD={},LTM={},LTS={},LTV={};\n"
t = t.replace("/*TABLES*/", (rd("landtables.js") if view == "office" else stub) + rd("landvalue.js") + rd("county.js"))
t = t.replace("/*MAPCOLOR*/", rd("mapcolor.js"))  # the Color by box, with its editor on the office page
t = t.replace("/*REPORT*/", rd("report.js"))  # the reports
t = t.replace("/*WIDER*/", rd("wider.js"))  # the wider search, and links, of the public page
t = t.replace("/*PACKET*/", rd("group.js") + rd("ownerview.js") + public_rule() + rd("packet.js") + rd("petition.js") if view == "office" else "")  # the sales summary and appeal packets go inside app.js
OPEN, SHUT = "/*OFFICE*/", "/*/OFFICE*/"
def cut(t, keep):
    """Keeps or removes everything between the office marks. The marks themselves never reach the page."""
    if re.search(re.escape(OPEN) + r"(?:(?!" + re.escape(SHUT) + r").)*?" + re.escape(OPEN), t, re.S) or t.count(OPEN) != t.count(SHUT):
        sys.exit("An office mark in src is not closed, or one is inside another.")
    return re.sub(re.escape(OPEN) + r"(.*?)" + re.escape(SHUT), (lambda m: m.group(1)) if keep else "", t, flags=re.S)
t = t.replace("/*SETTINGS*/\n", rd(f"settings-{view}.js"))  # and its own standard settings
t = cut(t, view == "office")
t = t.replace("/*SEAL*/", b64("seal.png"))
t = t.replace("/*VER*/", json.loads(rd("versions.json"))[view])  # each page has its own version number
house = "{}"; mine = "house.json" if view == "office" else "house-public.json"
if os.path.exists(os.path.join(here, mine)):
    h = json.loads(rd(mine)); cfg = h.get("cfg", h); cfg.pop("adv", None); house = json.dumps(cfg)
t = t.replace("/*HOUSE*/{}", house)
if os.path.exists(os.path.join(here, "homes.gz")):
    data = b64("homes.gz")
else:
    old = open(os.path.join(root, "index.html"), encoding="utf-8").read()
    data = re.search(r'<script[^>]* id="dat">([^<]*)</script>', old).group(1).strip()
if view == "public":
    data = public_data(data)
t = t.replace("/*VIEW*/", view).replace("/*DATA*/", data)
t = t.replace("<title>Skagit comparable sales</title>", f"<title>Skagit comparable sales, {view} view</title>\n<meta name=\"robots\" content=\"noindex\">")
if view == "public":
    seen = re.sub(r'<script[^>]* id="dat">[^<]*</script>', "", t)
    left = [w for w in ("stipulat", "appeal packet", "petition", "packet", "adv.", "openSet", "openData", "index.html", "github", "office view") if w in seen.lower() or w in seen]
    if left: sys.exit("Office only text is still in the public page: " + ", ".join(left))
out = os.path.join(root, "index.html" if view == "office" else "public.html")
open(out, "w", encoding="utf-8").write(t); print(out, len(t))
