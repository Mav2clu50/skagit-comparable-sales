"""Checks the public page the way a phone uses it: the loading order, the Back button, size of every target, fit, the report, and my location.

    python3 src/build.py && python3 src/build.py public
    python3 tests/check_phone.py

Needs Playwright with Chrome. Set CHROME to its path if it is not found.
"""
import http.server, os, re, sys, threading, time
from playwright.sync_api import sync_playwright
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []; HOME = "P83149"
def ok(name, v, note=""):
    print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note and not v else ""), flush=True); v or bad.append(name)
READY = "() => window.__app && !document.getElementById('dat').textContent && __app.S.D.parcels.length > 5000"
page_ = open(os.path.join(root, "public.html"), encoding="utf-8").read(); cut = [page_.index(f'id="d{i}"') for i in (0, 1, 2)]
# a server that hands the page over in pieces, and waits to be told before each part of the homes
gate = [threading.Event() for _ in range(3)]; breaks = [False]
class Slow(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        s.send_response(200); s.send_header("Content-Type", "text/html; charset=utf-8"); s.end_headers(); a = 0
        try:
            for c, w in zip(cut + [len(page_)], [None, *gate]):
                if w: w.wait(60)
                t = page_[a:c]; a = c
                if breaks[0] and w is gate[1]: t = t[:400] + "</script><script>window.part_(1)</script>"
                s.wfile.write(t.encode()); s.wfile.flush()
        except OSError: pass
    def log_message(*a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Slow); threading.Thread(target=srv.serve_forever, daemon=True).start(); SLOW = f"http://127.0.0.1:{srv.server_port}/"
SMALL = """() => { const R = document.querySelector('dialog[open]') || document.body, o = []; for (const e of R.querySelectorAll('button,a[href],select,input,summary')) { const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (!r.width || !r.height || s.visibility === 'hidden' || e.closest('[hidden]')) continue; if (r.height < 43.5) o.push([(e.innerText || e.id || e.ariaLabel || '').trim().slice(0, 30), Math.round(r.height)]); } return o; }"""
WIDE = "() => { const d = document.querySelector('dialog[open]'), l = document.getElementById('list'); return Math.max(document.documentElement.scrollWidth, l.scrollWidth, d ? d.scrollWidth : 0) - innerWidth; }"
with sync_playwright() as p:
    path = os.environ.get("CHROME"); b = p.chromium.launch(args=["--no-proxy-server"], **({"executable_path": path} if path else {}))
    def page(w=390, h=844, url=None, wait=True, **k):
        c = b.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, **k); g = c.new_page(); g.errs = []; g.on("pageerror", lambda e: g.errs.append(str(e)[:200]))
        g.route(re.compile(r"^https://"), lambda r: r.abort()); g.set_default_timeout(60000); g.goto(url or "file://" + os.path.join(root, "public.html"), wait_until="commit"); wait and (g.wait_for_function(READY), g.wait_for_timeout(300)); return g
    say = lambda g: g.inner_text("#list").replace("\n", " ")
    # ----- loading -----
    g = page(url=SLOW, wait=False); g.wait_for_selector(".ldg h2"); ok("it says it is loading before any homes arrive", "Loading Skagit homes" in say(g), say(g)[:80]); g.fill("#q", "627 n wa")
    gate[0].set(); g.wait_for_selector("#ac button"); ok("a search works once the addresses are in, and what was typed is not lost", "627 N Waugh" in g.inner_text("#ac")); ok("no sales are shown yet", not g.query_selector(".prow"))
    g.tap("#ac button"); g.wait_for_timeout(150); ok("it says which home it is working on", "Getting the sales for 627 N Waugh" in say(g), say(g)[:80])
    gate[1].set(); g.wait_for_selector(".prow"); ok("the sales show before the lot lines are in", g.evaluate("() => !!document.getElementById('dat').textContent && __app.S.subj.id") == HOME); first = g.evaluate("() => __app.chosen().map(r => r.c.id + r.score)")
    g.evaluate("() => __app.openRep()"); g.wait_for_timeout(200); ok("the report waits for the lot lines", not g.evaluate("() => document.getElementById('dlg').open")); gate[2].set(); g.wait_for_function(READY); g.wait_for_selector("dialog[open] #rp"); ok("then it opens by itself", True)
    g.evaluate("() => { document.getElementById('dlg').close(); __app.pick('P26520', false); __app.pick('" + HOME + "', false); }"); ok("the lot lines do not change the sales", g.evaluate("() => __app.chosen().map(r => r.c.id + r.score)") == first and not g.errs, str(g.errs)); g.context.close()
    breaks[0] = True; g = page(url=SLOW, wait=False); g.wait_for_selector("text=Try again"); ok("a part that is cut off gives a message and a button", "did not finish loading" in say(g)); g.context.close()
    # ----- Back -----
    g = page(); st = lambda: g.evaluate("() => ({ dlg: document.getElementById('dlg').open, map: document.body.classList.contains('mapv'), h: location.hash.slice(1).split('&')[0], n: document.querySelectorAll('.prow').length })"); back = lambda: (g.go_back(), g.wait_for_timeout(350), st())[2]
    def find(t): g.fill("#q", t); g.wait_for_selector("#ac button"); g.tap("#ac button"); g.wait_for_selector(".prow"); g.wait_for_timeout(250)
    find("627 n waugh"); g.tap("#nCmp"); g.wait_for_timeout(250); s = back(); ok("Back closes Compare and keeps the home", not s["dlg"] and s["h"] == HOME and s["n"] > 5, str(s))
    g.tap("#nMap"); g.wait_for_timeout(400); s = back(); ok("Back closes the map and keeps the home", not s["map"] and s["h"] == HOME, str(s))
    g.tap("#nMap"); g.wait_for_timeout(300); g.tap("#nCmp"); g.wait_for_timeout(300); s = back(); ok("Back from a window over the map goes to the map", s["map"] and not s["dlg"], str(s)); s = back(); ok("and then to the list", not s["map"] and s["h"] == HOME, str(s))
    for _ in range(3): g.tap("#nRep"); g.wait_for_timeout(300); g.tap("#dlg .dh button >> nth=-1"); g.wait_for_timeout(300)
    s = st(); ok("closing windows with the button leaves nothing behind", not s["dlg"] and s["h"] == HOME, str(s)); g.evaluate("() => __app.pick('P26520')"); g.wait_for_timeout(300); s = back(); ok("Back after a second home returns to the first", s["h"] == HOME and s["n"] > 5, str(s))
    n = g.evaluate("() => __app.chosen().length"); g.tap("#nCmp"); g.wait_for_timeout(250); g.tap("#dlg .dh button >> nth=-1"); g.wait_for_timeout(300); g.evaluate("() => document.querySelector('.prow.in .rm2').click()"); g.wait_for_timeout(300); s = back(); ok("changing the sales does not add a step", s["h"] != HOME or s["n"] == 0 or g.evaluate("() => __app.chosen().length") == n - 1, str(s)); ok("no errors", not g.errs, str(g.errs)); g.context.close()
    g = page(url="file://" + os.path.join(root, "public.html") + "#" + HOME); g.tap("#nCmp"); g.wait_for_timeout(300); s = back(); ok("Back from Compare on a link someone sent stays on the page", not s["dlg"] and s["h"] == HOME, str(s)); g.context.close()
    # ----- fit and touch -----
    SEE = (("start", None), ("home", f"__app.pick('{HOME}')"), ("open sale", "document.querySelector('.prow summary').click()"), ("Compare", "__app.openCmp()"), ("report", "__app.openRep()"), ("filters", "__app.openFil()"), ("details", "__app.openDet(__app.S.subj)"), ("help", "__app.openHelp()"), ("map", "document.getElementById('dlg').close(); document.getElementById('nMap').click()"), ("map box", "__app.V.x = __app.S.subj.x; __app.V.y = __app.S.subj.y; __app.V.s = .5; __app.draw()"))
    for name, w, h, big in (("390 wide", 390, 844, 0), ("320 wide", 320, 568, 0), ("sideways", 844, 390, 0), ("text at 200 percent", 390, 844, 200), ("zoomed to 200 percent", 195, 422, 0)):
        g = page(w, h); big and g.add_style_tag(content=f"html{{font-size:{big}%}}"); g.evaluate("() => dispatchEvent(new Event('resize'))"); lo, wd = [], []
        for n, js in SEE:
            js and g.evaluate("() => { " + js + " }"); g.wait_for_timeout(350)
            if n == "map box": r = g.evaluate("() => { const r = document.getElementById('map').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }"); g.touchscreen.tap(*r); g.wait_for_timeout(300); x = g.evaluate("() => { const e = document.getElementById('pop'), r = e.getBoundingClientRect(), n = document.getElementById('nav').getBoundingClientRect(); return [e.hidden, Math.round(r.left), Math.round(r.right), Math.round(n.top - r.bottom)]; }"); ok(f"{name}: the box for a home sits at the bottom, edge to edge", x[0] is False and x[1] <= 0 and x[2] >= w and abs(x[3]) < 3, str(x))
            lo += [(n, *t) for t in g.evaluate(SMALL)]; v = g.evaluate(WIDE); v > 1 and wd.append((n, v))
        ok(f"{name}: every link and button is 44 pixels tall", not lo, str(lo[:6])); ok(f"{name}: nothing runs off the side", not wd, str(wd)); ok(f"{name}: no errors", not g.errs, str(g.errs)); g.context.close()
    # ----- what a phone leaves out, and Compare -----
    g = page(); g.evaluate(f"() => __app.pick('{HOME}')"); g.wait_for_timeout(300); vis = lambda s: g.evaluate("s => [...document.querySelectorAll(s)].some(e => e.offsetHeight > 0)", s); ok("no step bar and no Address or Parcel switch", not vis(".stp") and not vis("#by")); ok("Remove waits inside the sale, and Add is in its row", not vis(".prow.in:first-of-type > button") and vis(".prow.ad > button"))
    for t in ("P83149", "83149", "p 83149"): g.fill("#q", t); g.wait_for_timeout(250); ok(f"one box finds the parcel {t}", "627 N Waugh" in g.inner_text("#ac"))
    g.keyboard.press("Escape"); g.evaluate("() => { __app.openCmp(); document.getElementById('dlg').scrollTop = 200; }"); g.wait_for_timeout(250); top = g.evaluate("() => { const d = document.getElementById('dlg').getBoundingClientRect(), t = document.querySelector('.tabs5').getBoundingClientRect(); return t.top - d.top; }"); ok("the sale tabs stay in view", 40 < top < 80, str(top)); g.tap("[data-ci='2']"); g.wait_for_timeout(200); ok("a tab keeps the place", abs(g.evaluate("() => document.getElementById('dlg').scrollTop") - 200) < 40)
    k = g.evaluate("() => __app.chosen().length"); g.evaluate("() => { __app.openCmp(); }"); nx = 0
    while g.query_selector("[data-d=cn]"): g.evaluate("() => document.querySelector('[data-d=cn]').click()"); nx += 1
    ok("Next goes to the last sale, which offers the report", nx == k - 3 and g.query_selector("dialog [data-d=rep]") is not None, f"{nx} of {k}"); av = g.evaluate("() => __app.S.subj.av"); ok("this home's column shows its assessed value and no other home's", f"{av:,}" in g.inner_text("dialog .duo"))
    # ----- report -----
    g.evaluate("() => __app.openRep()"); g.wait_for_timeout(500); r = g.evaluate("() => { const e = document.getElementById('rp'); return [e.offsetHeight, e.parentElement.scrollWidth - e.parentElement.clientWidth]; }"); ok("the report shows on the phone and fits", r[0] > 900 and r[1] < 2, str(r)); m = g.evaluate("() => { const r = document.getElementById('rp').shadowRoot, i = r.querySelector('.mp'), b = i.getBoundingClientRect(), o = r.querySelector('.ft').getBoundingClientRect().left, d = document.createRange(); d.selectNodeContents(r.querySelector('.ft b')); return [b.width / b.height / (i.naturalWidth / i.naturalHeight), d.getBoundingClientRect().left - o]; }"); ok("the whole map shows, not a cropped piece", abs(m[0] - 1) < .03, str(m)); ok("the last lines are in from the edge", m[1] >= 10, str(m)); g.evaluate("() => { window.print = () => { window.PR = [document.title, document.body.className]; }; document.querySelector('[data-d=pr]').click(); }"); g.wait_for_function("() => window.PR"); pr = g.evaluate("() => PR"); ok("the PDF is named for the home", pr[0] == "Comparables 627 N Waugh Rd", str(pr)); ok("printing gives one letter page", len(re.findall(rb"/Type\s*/Page\b", g.pdf(prefer_css_page_size=True))) == 1); g.evaluate("() => dispatchEvent(new Event('afterprint'))"); ok("everything comes back after printing", g.evaluate("() => !document.getElementById('prt') && !document.body.classList.contains('prt') && document.getElementById('dlg').open")); ok("no errors", not g.errs, str(g.errs)); g.context.close()
    # ----- my location -----
    lot = {"latitude": 48.43163, "longitude": -122.29357}; g = page(permissions=["geolocation"], geolocation=lot); g.tap("[data-a=here]"); g.wait_for_selector("#pop:not([hidden])"); ok("my location opens the map at a lot", g.evaluate("() => document.body.classList.contains('mapv')"), g.inner_text("#pop")[:60]); keep = g.evaluate("() => JSON.stringify(localStorage) + location.href"); ok("the location is not saved", "48.43" not in keep and "122.29" not in keep)
    ok('no errors', not g.errs, str(g.errs)); g.context.close(); g = page(permissions=['geolocation'], geolocation={'latitude': 47.6, 'longitude': -122.33}); g.tap('[data-a=here]'); g.wait_for_timeout(700); m = g.inner_text("#toast"); ok("outside the county it says so", "not in Skagit County" in m, m); g.context.close()
    g = page(); g.tap("[data-a=here]"); g.wait_for_timeout(700); ok("without permission it asks for an address", "Type an address instead" in g.inner_text("#toast"), g.inner_text("#toast")); g.context.close()
    # ----- the head of the page -----
    ok("a texted link has a title, a line, and a picture", all(x in page_[:6000] for x in ('property="og:title"', 'property="og:description"', 'property="og:image"', "<title>Comparable Sales, Skagit County Assessor</title>")) and os.path.exists(os.path.join(root, "social.png")))
    b.close()
print("\n" + (f"{len(bad)} failed: " + "; ".join(bad) if bad else "All passed")); sys.exit(bool(bad))
