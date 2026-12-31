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
packet.js, petition.js, packet-screen.js and batch.js, and is cut out of the public page. The build stops if any of it is left.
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
        r = g.evaluate("() => { const o = {id: []}, K = ['ls', 'vg', 'bk', 'cy', 'vt', 'view']; for (const k of K) o[k] = []; for (const p of __app.S.D.parcels) { o.id.push(+p.id.slice(1)); for (const k of K) o[k].push(p[k] || p[k] === 0 ? p[k] : null); } /* sales of several parcels, and whether the parcels sit side by side */ const at = new Map(__app.S.D.parcels.map((p, i) => [p.id, i])), seen = new Set(); o.near = []; for (const p of __app.S.D.parcels) for (const s of p.sales) if (s.pk && !seen.has(s)) { seen.add(s); const t = s.pk.touch; o.near.push([t === true ? 1 : t === false ? 0 : 2, ...s.pk.ids.map(i => at.get(i))]); } return o; }"); b.close()
    raw = gzip.decompress(base64.b64decode(d)); n = struct.unpack("<I", raw[:4])[0]; J = json.loads(raw[4:4 + n])
    if J["id"] != r["id"]: sys.exit("The office page holds different homes. Run python3 src/build.py first.")
    for k in ("lf", "lh", "bv"): J["c"].pop(k, None)
    for k in ("sub", "pl", "ob"): J["w"].pop(k, None)
    for k in ("ls", "vg", "bk", "cy", "vt"): J["c"][k] = r[k]
    W = [None]; at = {None: 0}
    for v in r["view"]:
        if v not in at: at[v] = len(W); W.append(v)
    J["s"] = [x[:6] if len(x) > 5 and x[5] else x[:5] for x in J["s"]]; J.pop("t", None)  # the office's sale types stay in the office page
    J["w"]["view"] = [[at[v] for v in r["view"]], W]; J["pub"] = 1
    j = json.dumps(J, separators=(",", ":"), ensure_ascii=False).encode()
    return base64.b64encode(gzip.compress(struct.pack("<I", len(j)) + j + raw[4 + n:], 9, mtime=0)).decode(), r["near"]

def in_parts(d, near):
    """Splits the public homes in three, so a phone can search before everything has arrived: addresses first, then the homes and sales,
    then the outlines of the lots. near says which sales of several parcels sit side by side, which the page would otherwise need the outlines for."""
    import gzip, struct
    raw = gzip.decompress(base64.b64decode(d)); n = struct.unpack("<I", raw[:4])[0]; J = json.loads(raw[4:4 + n]); B = raw[4 + n:]; o = 0
    def vi():
        nonlocal o
        v = 0; s = 0
        while True:
            c = B[o]; o += 1; v |= (c & 127) << s; s += 7
            if c < 128: break
        return -((v + 1) >> 1) if v & 1 else v >> 1
    def put(b, v):
        v = -v * 2 - 1 if v < 0 else v * 2
        while v > 127: b.append(v & 127 | 128); v >>= 7
        b.append(v)
    pos, lots = bytearray(), bytearray()
    for _ in range(J["n"]):
        m = vi(); put(pos, 1 if m else 0)
        if not m: continue
        put(pos, vi()); put(pos, vi()); put(lots, max(m, 0))
        for _ in range(2 * max(m, 0)): put(lots, vi())
    if o != len(B): sys.exit("The lot outlines did not unpack cleanly.")
    first = {"n": J["n"], "asof": J["asof"], "id": [b - a for a, b in zip([0] + J["id"], J["id"])], "addr": J["addr"], "c": {k: J["c"].pop(k) for k in ("sf", "tsf")}, "w": {k: J["w"].pop(k) for k in ("city", "reg", "use")}}
    for k in ("n", "asof", "id", "addr"): J.pop(k)
    J["near"] = near
    def blob(j, b=b""):
        j = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
        return base64.b64encode(gzip.compress(struct.pack("<I", len(j)) + j + bytes(b), 9, mtime=0)).decode()
    return [blob(first), blob(J, pos), blob({}, lots)]

SOCIAL = "https://mav2clu50.github.io/skagit-comparable-sales/social.png"  # the picture a texted link shows. It has to be a full address
HEAD = f'''<meta name="description" content="See what homes like yours sold for in Skagit County, Washington. Looking here never changes your value.">
<meta name="theme-color" content="#1D4F7A"><meta property="og:type" content="website"><meta property="og:site_name" content="Skagit County Assessor">
<meta property="og:title" content="What did homes like yours sell for?"><meta property="og:description" content="Comparable sales from the Skagit County Assessor. Looking here never changes your value.">
<meta property="og:image" content="{SOCIAL}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Skagit County seal, and the words What did homes like yours sell for?"><meta name="twitter:card" content="summary_large_image">'''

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
t = t.replace("/*PACKET*/", rd("group.js") + rd("ownerview.js") + public_rule() + rd("packet.js") + rd("petition.js") + rd("packet-screen.js") + rd("batch.js") if view == "office" else "")  # the sales summary and appeal packets go inside app.js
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
    # the page itself comes first, then its homes in three parts. A small script after each part hands it over as soon as it lands
    parts = in_parts(*public_data(data))
    after = "".join(f'<script type="text/plain" id="d{i}">{p}</script>\n<script>window.part_&&part_({i})</script>\n' for i, p in enumerate(parts))
    data = "loading"; print("parts, in MB:", [round(len(p) * .75 / 1e6, 2) for p in parts])
else: after = ""
t = t.replace("/*VIEW*/", view).replace("/*DATA*/", data).replace("<!--PARTS-->", after)
t = t.replace("<title>Skagit comparable sales</title>", ("<title>Skagit comparable sales, office view</title>" if view == "office" else "<title>Comparable Sales, Skagit County Assessor</title>\n" + HEAD) + "\n<meta name=\"robots\" content=\"noindex\">")
if view == "public": t = t.replace('<body class="sk">', '<body class="sk pub home wait">')
if view == "public":
    seen = re.sub(r'<script[^>]* id="d(?:at|\d)">[^<]*</script>', "", t).replace(SOCIAL, "")
    left = [w for w in ("stipulat", "appeal packet", "petition", "packet", "adv.", "openSet", "openData", "index.html", "github", "office view") if w in seen.lower() or w in seen]
    if left: sys.exit("Office only text is still in the public page: " + ", ".join(left))
out = os.path.join(root, "index.html" if view == "office" else "public.html")
open(out, "w", encoding="utf-8").write(t); print(out, len(t))
