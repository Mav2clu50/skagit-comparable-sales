"""Checks the maker, make/index.html, and the pages it makes.

    python3 src/make/build_make.py
    python3 tests/check_make.py

Needs Playwright with Chrome. Set CHROME to its path if it is not found. The counties here are made up, apart from one check that puts Skagit's public homes through a made page to see that it picks the same sales.
"""
import base64, functools, gzip, http.server, json, os, re, struct, sys, tempfile, threading
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); sys.path.insert(0, os.path.join(here, "make")); import hard_county
bad = []; tmp = tempfile.mkdtemp(); rd = lambda f: open(f, encoding="utf-8").read()
def ok(name, v, note=""): print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note else "")); v or bad.append(name)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=tmp)); threading.Thread(target=web.serve_forever, daemon=True).start()  # a browser gives a location only to a real web address
MAKE = "file://" + os.path.join(root, "make", "index.html"); READY = "() => window.__app && __app.S.D.parcels.length"
with sync_playwright() as p:
    path = os.environ.get("CHROME"); b = p.chromium.launch(**({"executable_path": path} if path else {}))
    def tab(w=1100, h=900):
        c = b.new_context(viewport={"width": w, "height": h}, accept_downloads=True); g = c.new_page(); g.errs = []; g.asks = []; g.set_default_timeout(200000)
        c.on("request", lambda r: g.asks.append(r.url) if r.url.startswith("http") else None); g.on("pageerror", lambda e: g.errs.append(str(e))); return g
    def load(g, sel, to):
        with g.expect_download() as d: g.click(sel)
        f = os.path.join(tmp, to); d.value.save_as(f); return f
    wide = lambda g: g.evaluate("document.documentElement.scrollWidth - innerWidth")

    # the practice county, on a computer and two phones
    for w in (1100, 390, 320):
        g = tab(w); g.goto(MAKE); o = [wide(g)]; g.click("#next"); ok(f"asks for a name first, {w} wide", g.is_visible("#e-place") and g.evaluate("document.activeElement.id") == "i-place"); g.click("#prac")
        for _ in range(2): o.append(wide(g)); g.click("#next"); g.wait_for_timeout(100)
        g.wait_for_selector("text=What was read"); o.append(wide(g)); g.click("#next"); o.append(wide(g)); f = load(g, "#dl", f"practice{w}.html")
        ok(f"practice county makes a page, {w} wide", not g.errs and max(o) <= 0, f"{g.errs} sideways {o}"); ok("the maker asks no other site for anything", not g.asks, str(g.asks))

    # the hard county
    files, T = hard_county.make(tmp); g = tab(); g.goto(MAKE); g.fill("#i-place", "City of St. Mary's & Oak"); g.press("#i-place", "Tab"); g.fill("#i-office", "Finance, Assessment `Division` ${x}"); g.fill("#i-phone", "330.555.0199")
    g.click("#next"); g.set_input_files("#files", files); g.wait_for_selector(".files li:nth-child(3)"); g.click("#next"); ok("asks whether a basement is counted before going on", g.is_disabled("#next")); g.click("#bs [data-b=no]")
    ok("letter grades are left for the office to answer", g.evaluate("['A','B','C'].every(v => pickd('q', v) === '')")); ok("number sale codes are left for the office to answer", not g.evaluate("pickd('sale', '01')"))
    g.check('input[data-v="01"]'); [g.select_option(f'select[data-k=q][data-v="{v}"]', x) for v, x in (("A", "5"), ("B", "4"), ("C+", "3.5"), ("C", "3"), ("D", "2"))]
    g.click("#next"); g.wait_for_selector("text=What was read"); t1 = g.inner_text("#main"); ok("says a sale had no property", "1 sales are for parcels that are not in your property file" in t1); g.click("#next"); hard = load(g, "#dl", "hard.html"); ans = load(g, "#sv", "answers.json"); ok("hard county ran with no errors", not g.errs, str(g.errs))
    ok("answers hold no property records", not re.search(r"A\d{4}|MAIN|\$\d", rd(ans)), rd(ans)[:0])
    g = tab(); g.goto(MAKE); g.set_input_files("#ans", ans); g.wait_for_selector("text=Your answers are loaded"); g.click("#next"); g.set_input_files("#files", files); g.wait_for_selector(".files li:nth-child(3)"); g.click("#next"); g.click("#next"); g.wait_for_selector("text=What was read"); ok("next year's run from the saved answers gives the same result", g.inner_text("#main") == t1)
    h = rd(hard); ok("no owner name in the finished page", "SECRET" not in h and "Secret" not in h)
    g = tab(1300); g.goto("file://" + hard); g.wait_for_function(READY); g.wait_for_timeout(800)
    P = g.evaluate("() => __app.S.D.parcels.map(p => ({id: p.id, use: p.use, size: p.tsf || null, x: p.x, s: p.sales.map(s => [new Date(s.t).toISOString().slice(0, 10), s.price, s.ok])}))")
    USE = {"R1": "Single family", "R2": "2 to 4 units", "RC": "Condo", "RV": "Residential land", "MH": "Manufactured home", "C1": "Commercial", "X9": "Other"}
    ok("every property came through with its number, kind, and size", len(P) == len(T) and all(q["id"] in T and q["use"] == USE[T[q["id"]]["type"][:2]] and q["size"] == T[q["id"]]["size"] for q in P), f"{len(P)}")
    ok("every sale came through with its date, price, and code", all(q["s"] == [[str(d), pr, c == "01" and pr >= 1000] for d, pr, c in T[q["id"]]["sales"]] for q in P), f"{sum(len(q['s']) for q in P)} sales")
    d = g.evaluate("() => { const f = i => __app.PARC(i), a = f('00-000-A0000.00'), b = f('19-001-A0059.00'); return Math.hypot(a.x - b.x, a.y - b.y); }"); ok("a map in degrees gives the right distance", abs(d - 6534) < 40, f"{d:.0f} feet, against 6,534 from the length of a degree on the WGS84 ellipsoid")
    ok("the page finishes loading and shows its controls", not g.evaluate("document.body.classList.contains('wait')") and g.is_visible("#per") and g.is_visible("#mapside"))
    g.click("[data-by=parcel]"); r = []
    for v in ("05-000-A0005.00", "05000a0005", "5 000 a0005"): g.fill("#q", v); g.wait_for_timeout(400); r.append("05-000-A0005.00" in g.inner_text("#ac"))
    ok("a parcel number is found however it is typed", all(r)); g.keyboard.press("Enter"); g.wait_for_timeout(400); u = g.evaluate("location.hash"); g2 = tab(); g2.goto("file://" + hard + u); g2.wait_for_function(READY); g2.wait_for_timeout(800); ok("a shared link opens the same home", g2.evaluate("__app.S.subj && __app.S.subj.id") == "05-000-A0005.00")
    g.evaluate("() => { const A = __app; for (const q of A.S.D.parcels) { A.pick(q.id, false); if (A.chosen().length > 4) break; } }")
    said = g.inner_text("body")
    for f in ("openCmp", "openHow", "openHelp", "openFil", "openMenu", "openRep"): g.evaluate(f"() => __app.{f}()"); g.evaluate("() => document.querySelectorAll('details').forEach(d => d.open = true)"); said += g.inner_text("#dlg"); g.keyboard.press("Escape")
    said += re.sub(r"<style.*?</style>|<[^>]+>", " ", g.evaluate("() => { __app.S.repAll = true; return __app.repFull(); }"), flags=re.S)
    for w in ("416-1780", "Skagit County Assessor", "Board of Equalization", "State law", "July 1", "PACS", "yearly study", "Español", "undefined", "NaN", "Prototype"): ok(f"a made page never says '{w}'", w not in said)
    ok("Skagit is named only as where the tool came from", all(re.match(r"Skagit County, Washington", said[m.start():m.start() + 26]) for m in re.finditer("Skagit", said)))
    c = b.new_context(viewport={"width": 390, "height": 844}, geolocation={"latitude": 40.80025, "longitude": -81.49792}, permissions=["geolocation"]); m = c.new_page(); me = []; m.on("pageerror", lambda e: me.append(str(e))); m.goto(f"http://127.0.0.1:{web.server_port}/hard.html"); m.wait_for_function(READY); m.wait_for_timeout(600)
    ok("on a phone one box finds an address or a parcel number", m.get_attribute("#q", "placeholder") == "Address or parcel number" and wide(m) <= 0); m.click("[data-a=here]"); m.wait_for_timeout(900); ok("use my location finds the lot, when the map came in degrees", "110 Main St" in m.inner_text("#pop"), m.inner_text("#pop")[:60].replace("\n", " "))
    m.evaluate("() => { const A = __app; for (const q of A.S.D.parcels) { A.pick(q.id); if (A.chosen().length > 4) break; } }"); m.wait_for_timeout(400); m.screenshot(path="/tmp/made_phone.png"); m.go_back(); ok("a made page works on a phone with no errors", not me, str(me))
    m = tab(390, 844); m.goto("file://" + os.path.join(tmp, "practice390.html")); m.wait_for_function(READY); m.wait_for_timeout(500); ok("no location button when the page cannot know where it is", m.locator("[data-a=here]").count() == 0 and m.evaluate("document.getElementById('zme').hidden"))
    ok("a made page asks no other site for anything", not g.asks and not g.errs, str(g.asks + g.errs))

    # the rules did not change on the way. Skagit's public homes go into a made page, and both pages have to pick the same sales once Skagit's areas are turned off
    g = tab(1300); g.route(re.compile("^https?://"), lambda r: r.abort()); g.goto("file://" + os.path.join(root, "public.html")); g.wait_for_function("() => window.__app && __app.S.D.parcels.length > 5000 && !document.getElementById('dat').textContent"); g.wait_for_timeout(1500)
    data = g.evaluate("""() => { const o = __app.packHomes(__app.S.D.parcels, "December 1, 2026").o; let s = ""; for (let i = 0; i < o.length; i += 32768) s += String.fromCharCode.apply(null, o.subarray(i, i + 32768)); return btoa(s); }""")
    raw = base64.b64decode(data); n = struct.unpack("<I", raw[:4])[0]; J = json.loads(raw[4:4 + n]); J["id"] = [f"P{i}" for i in J["id"]]; J["rt"] = 0; J["pub"] = 1
    j = json.dumps(J, separators=(",", ":")).encode(); new = base64.b64encode(gzip.compress(struct.pack("<I", len(j)) + j + raw[4 + n:], 1)).decode(); f = os.path.join(tmp, "same.html")
    open(f, "w", encoding="utf-8").write(re.sub(r'(id="dat">)[^<]*(?=</script>)', lambda m: m.group(1) + new, rd(os.path.join(tmp, "practice1100.html")), count=1))
    PICK = """() => { const A = __app, S = A.S, o = {}; S.cfg.cycles = {}; A.HOUSE().cycles = {}; const L = S.D.parcels.filter((p, i) => i % 149 === 5 && p.av && !(p.cy === undefined && 0)); for (const p of L.slice(0, 400)) { A.pick(p.id, false); o[p.id] = A.chosen().map(r => r.c.id + ':' + Math.round(r.score || 0)); } return o; }"""
    R = []
    for u in (f, os.path.join(root, "public.html")): g = tab(1300); g.route(re.compile("^https?://"), lambda r: r.abort()); g.goto("file://" + u); g.wait_for_function("() => window.__app && __app.S.D.parcels.length > 5000 && !document.getElementById('dat').textContent"); g.wait_for_timeout(1500); R.append(g.evaluate(PICK))
    diff = [k for k in R[1] if R[0].get(k) != R[1][k]]; ok("a made page picks the same sales as Skagit's page", len(R[1]) == 400 and not diff, f"{len(R[1])} homes, {len(diff)} differ {[(k, R[0].get(k), R[1][k]) for k in diff[:2]]}")
    b.close()
print("\nAll passed." if not bad else f"\n{len(bad)} failed: " + "; ".join(bad)); sys.exit(bool(bad))
