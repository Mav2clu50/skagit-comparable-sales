"""Builds the one page tool from its parts.

    python3 src/build.py            office view, written to index.html
    python3 src/build.py public     public view, written to public.html

The homes are packed inside the page. They come from src/homes.gz when that file is there,
and otherwise from the index.html already in the repository, so a code change never needs the raw data.
Office defaults can be changed for everyone by saving a settings file from the page as src/house.json.
"""
import base64, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
rd = lambda f: open(os.path.join(here, f), encoding="utf-8").read()
b64 = lambda f: base64.b64encode(open(os.path.join(here, f), "rb").read()).decode()
view = "public" if "public" in sys.argv[1:] else "office"
sheet = rd("skagit-tool-style.css"); look, fonts = sheet.split("/* Fonts, built in", 1)  # the shared Skagit style, with its fonts at the end
t = rd("tpl.html").replace("/*FONTS*/", "/* Fonts, built in" + fonts).replace("/*STYLE*/", look + rd("look.css"))
for key, f in [("I18N", "i18n.js"), ("ESDICT", "es.js"), ("ENGINE", "engine.js"), ("BASE", "base.js"), ("SAMPLE", "sample.js"), ("IO", "io.js"), ("PACK", "pack.js"), ("FIND", "find.js"), ("APP", "app.js")]:
    t = t.replace(f"/*{key}*/", rd(f))
t = t.replace("/*TABLES*/", rd("landtables.js") + rd("county.js"))
t = t.replace("/*PACKET*/", rd("packet.js") + rd("petition.js"))  # appeal packets go inside app.js
t = t.replace("/*SEAL*/", b64("seal.png"))
house = "{}"
if os.path.exists(os.path.join(here, "house.json")):
    h = json.loads(rd("house.json")); house = json.dumps(h.get("cfg", h))
t = t.replace("/*HOUSE*/{}", house)
if os.path.exists(os.path.join(here, "homes.gz")):
    data = b64("homes.gz")
else:
    old = open(os.path.join(root, "index.html"), encoding="utf-8").read()
    data = re.search(r'<script[^>]* id="dat">([^<]*)</script>', old).group(1).strip()
t = t.replace("/*VIEW*/", view).replace("/*DATA*/", data)
t = t.replace("<title>Skagit comparable sales</title>", f"<title>Skagit comparable sales, {view} view</title>\n<meta name=\"robots\" content=\"noindex\">")
out = os.path.join(root, "index.html" if view == "office" else "public.html")
open(out, "w", encoding="utf-8").write(t); print(out, len(t))
