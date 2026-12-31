"""Works made up appeals on the packet screen from the upload button to the final print, pressing the real buttons.

    python3 tests/check_screen.py

It follows the Needs you list one line at a time, the way staff do, and checks that each line lands on its own box, that the list empties,
and that the packet then prints without the word Draft. The made up petition is the one from check_petition.py. Needs reportlab, Pillow, and poppler. Nothing real is used.
"""
import http.server, os, re, tempfile, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHOTS = os.environ.get("SHOTS"); bad = []
src = open(os.path.join(ROOT, "tests", "check_petition.py"), encoding="utf-8").read(); W = {"__file__": os.path.join(ROOT, "tests", "check_petition.py")}; exec(src[:src.index("def ck(")], W)
def ck(n, v, note=""):
    print(("ok    " if v else "FAIL  ") + n + (f"  {note}" if note and not v else "")); v or bad.append(n)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), W["Q"]); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f"http://127.0.0.1:{srv.server_port}/index.html"
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
    b = p.chromium.launch(**({"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {})); g = b.new_page(viewport=dict(width=1440, height=900)); g.set_default_timeout(120000); er = []; g.on("pageerror", lambda e: er.append(str(e)[:300])); E = g.evaluate
    g.route(re.compile(r"^https?://(?!127\.0\.0\.1)"), lambda r: r.abort())
    def load(): g.goto(URL); g.wait_for_function("() => window.__app && __app.S.D.parcels.length > 5000"); g.wait_for_timeout(400)
    def shot(n): SHOTS and g.screenshot(path=os.path.join(SHOTS, n + ".png"))
    needs = lambda: E("() => [...document.querySelectorAll('#pkneed>ul button')].map(b => [b.dataset.v, b.innerText.split('\\n')[0]])")
    head = lambda: g.inner_text("#pkneed .sk-bar span").upper()
    dup = lambda: E("() => { const n = {}; for (const e of document.querySelectorAll('#pkl [data-f],#pkl [data-c]')) { const k = (e.dataset.f || e.dataset.c) + '|' + (e.dataset.i || '') + '|' + (e.value && e.type === 'radio' ? e.value : ''); n[k] = (n[k] || 0) + 1; } return Object.keys(n).filter(k => n[k] > 1); }")
    paper = lambda: E("() => { const f = document.createElement('iframe'); f.style.cssText = 'position:fixed;left:-9999px;width:816px;height:1056px'; document.body.append(f); const r = __app.pkPages(f.contentDocument, false), t = f.contentDocument.body.innerText; f.remove(); return [r.n, (t.match(/DRAFT, not final/g) || []).length, /undefined|NaN|\\[object/.test(t), t]; }")
    load(); a = E("() => { const A = __app; for (let i = 40; ; i += 1777) { const p = A.S.D.parcels[i]; if (p.use !== 'Single family' || !p.av || !(p.tsf > 900) || !p.lot || !/^\\d/.test(p.addr)) continue; A.pick(p.id, false); if (A.chosen().length === 5) return {parcel: p.id, addr: p.addr, av: p.av, acres: (p.lot / 43560).toFixed(2)}; } }")
    cm = E("() => { const A = __app, o = []; for (const p of A.S.D.parcels) { const s = p.sales && p.sales[0]; if (!s || !s.ok || p.use !== 'Single family' || s.pk || !/^P/.test(p.id) || p.id.length < 6 || !/^\\d+ [A-Z]/i.test(p.addr) || p.addr.length > 24 || s.t < Date.UTC(2025, 3, 1)) continue; o.push([p.id, p.addr, (p.lot / 43560 || .2).toFixed(2), '$' + s.price.toLocaleString('en-US'), new Date(s.t).toLocaleDateString('en-US', {timeZone: 'UTC'})]); if (o.length === 5) break; } return o; }")
    o_ = E("() => __app.S.D.parcels.filter((q, i) => i > 3000 && q.use === 'Single family' && q.sf && /^[1-9]\\d+ [A-Z][a-z]+ [A-Z][a-z]+$/.test(q.addr)).slice(0, 6).map(q => [q.id, q.addr])"); m = lambda l, t: dict(land=l, imp=t - l, tot=t); L = round(a["av"] * .4)
    D = dict(parcel=a["parcel"], name="MADE UP OWNER", street="100 Example St", city="MOUNT VERNON", zip="98273", addr=a["addr"], acres=a["acres"], A=m(130000, 300000), B=m(120000, 280000), N=m(L, a["av"]), county=o_[0], mls=[(o_[i][1], o_[i][0], p_, d) for i, p_, d in ((1, 455000, "03/25/2026"), (2, 466000, "06/11/2026"))], comps=cm); pdf = W["make"](D, tmp)

    print("The way in"); load(); shot("w1_home")
    ck("the opening screen has the upload button, in view, as its one main button", E("() => { const x = document.querySelector('[data-a=apdf]').getBoundingClientRect(); return x.top > 0 && x.bottom < innerHeight && document.querySelectorAll('#list button.go').length === 1; }"))
    with g.expect_file_chooser() as fc: g.click("[data-a=apdf]")
    fc.value.set_files(pdf); g.wait_for_selector("#pkneed"); g.wait_for_function("() => __app.pk().pet"); g.wait_for_timeout(1500); shot("w2_open")
    ck("the upload opens the packet for that home", E("() => __app.pk().base") == a["parcel"]); ck("beside the petition's own pages", E("() => document.querySelectorAll('#pkr figure img').length") >= 3)

    print("\nWhat shows at first"); n = E("() => [...document.querySelectorAll('#pkl .pkse')].map(s => [...s.querySelectorAll('button,select,input,textarea,summary')].filter(e => e.checkVisibility()).length)")
    ck("each sale is one line with no more than two things to press", max(n) <= 2, str(n)); ck("no sale and no section is open", not g.query_selector(".pkse.on") and not g.query_selector(".pkrow[open]")); ck("a long list shows five lines and a way to see the rest", len(needs()) <= 6)
    ck("no box is on the screen twice", not dup(), str(dup()))
    ck("no office line is set, so there is no suggestion", not g.query_selector("#pkneed [data-v=adv]"))

    print("\nWhat counts as confirmed")
    r = E("""() => { const A = __app, out = []; for (const e of A.pk().comps) { const p = A.S.D.parcels.find(q => q.id === e.snap.id), s = p.sales.find(z => z.t === e.snap.sale.t && z.price === e.snap.sale.price); out.push([!!(s && s.ok && (s.pt || s.ct) === 'VALID SALE'), e.ok]); } return out; }""")
    ck("a sale coded valid is confirmed from the start, and no other is", all(a == b for a, b in r) and any(a for a, b in r), str(r))
    print("\nSwap and add"); g.click('.pksb[data-i="0"]'); g.wait_for_timeout(500); ck("a sale opens in place", len(g.query_selector_all(".pkse.on")) == 1); g.click('.pksb[data-i="1"]'); g.wait_for_timeout(300); ck("one at a time", len(g.query_selector_all(".pkse.on")) == 1)
    k0 = E("() => __app.pk().comps.map(e => e.snap.id)"); out = k0[1]; g.click(".pkse.on [data-p=swap]"); g.wait_for_timeout(600); shot("w3_swap"); t = g.inner_text(".pktb"); ck("the table shows this home, the sale that would leave, and the packet", "This home" in t and "Sale 2" in t and "Sale 1" in t)
    r = E("() => { const A = __app; return [...document.querySelectorAll('.pktb [data-p=swin]')].slice(0, 4).map(b => [b.dataset.id, b.closest('tr').cells[8].innerText]); }"); into = r[0][0]; g.click(f'.pktb [data-p=swin][data-id="{into}"]'); g.wait_for_timeout(800); k1 = E("() => __app.pk().comps.map(e => [e.snap.id, __app.rateOf(e)])")
    ck("the swap takes one out and puts one in", out not in [x[0] for x in k1] and into in [x[0] for x in k1] and len(k1) == len(k0)); ck("its rating is the one the table showed", dict(map(tuple, k1))[into] == r[0][1], str((dict(map(tuple, k1))[into], r[0]))); ck("the packet comes back", bool(g.query_selector("#pkp iframe"))); g.click("#pkw [data-p=undo]"); ck("undo puts it back", E("() => __app.pk().comps.map(e => e.snap.id)") == k0)
    g.click("[data-p=addt]"); g.wait_for_timeout(600); g.click(".pktb [data-p=add] >> nth=0"); g.wait_for_timeout(600); ck("add adds one", E("() => __app.pk().comps.length") == len(k0) + 1); g.click("#pkw [data-p=undo]"); g.wait_for_timeout(300)

    print("\nDown the list"); wrong = []; seen = []
    for _ in range(60):
        L_ = needs()
        if not L_: break
        v, t = L_[0]; seen.append(t); g.click("#pkneed>ul button >> nth=0"); g.wait_for_timeout(250); f = E("() => { const e = document.activeElement; return [e.dataset.p || '', e.dataset.f || '', e.dataset.c || '', e.type || '', e.value || '', e.checkVisibility()]; }")
        here = f[5] and (f[0] in ("okk", "rate") if v.startswith("sale:") else v in (f[1], f[2]))
        if not here: wrong.append((v, t, f)); break
        if f[0]: g.keyboard.press("Enter")
        elif f[3] == "checkbox": g.keyboard.press("Space")
        else: g.keyboard.press("Control+A"); g.keyboard.type(re.sub(r"\[[^\]]*\]", "made up words", f[4]).strip() or "Made up")
        g.wait_for_timeout(500)
    ck("every line lands on its own box", not wrong, str(wrong)); ck("the list empties", "NOTHING LEFT" in head(), head() + str(needs())); g.wait_for_timeout(500); shot("w4_done"); ck("the button says Print", g.inner_text("#pkw [data-p=print]") == "Print")
    ck("every sale is ready", E("() => [...document.querySelectorAll('.pkst')].every(x => x.innerText.trim() === 'Ready')")); r = paper(); ck("no page says Draft, and nothing is broken", r[1] == 0 and not r[2]); ck("what was typed is on it", "made up words" in r[3]); print("      ", len(seen), "lines")

    print("\nFrom the paper to its box"); g.click("[data-p=show][data-v=paper]"); g.wait_for_timeout(700); f = g.frame_locator("#pkp iframe")
    for k in E("() => [...new Set([...document.querySelector('#pkp iframe').contentDocument.querySelectorAll('[data-go]')].map(e => e.dataset.go))]"):
        f.locator(f'[data-go="{k}"]').first.dispatch_event("click"); g.wait_for_timeout(350); h = E("() => [document.activeElement.dataset.f || document.activeElement.dataset.c || '', document.activeElement.checkVisibility()]"); ck(f"{k}, with one section open", len(g.query_selector_all(".pkrow[open]")) <= 1 and h[1] and (h[0] == k or h[0].split(".")[0] == k.split(".")[0] or (k.startswith("rec.") and h[0] == "same")), str(h))

    print("\nThe other letters"); 
    for d in ("stip", "wd", "ack", "oral", "packet"):
        g.select_option("#pkw header [data-c=doc]", d); g.wait_for_timeout(600); ck(f"{d}: no box twice, and it prints", not dup() and paper()[0] >= 1 and not paper()[2], str(dup())); ck(f"{d}: sales show only where they are used", bool(g.query_selector("#pksh")) == (d in ("stip", "packet")))
    g.click("#pks_sent"); g.click("#pkl [data-p=mail]"); g.click(".pkse .pksb >> nth=0"); n0 = E("() => __app.pk().comps.length"); g.click(".pkse.on [data-p=rem]"); ck("locked sales stay", E("() => __app.pk().comps.length") == n0)

    print("\nComing back"); g.wait_for_timeout(800); load(); ck("the opening screen offers to keep working on it", a["addr"].split(",")[0] in g.inner_text("[data-a=apre]")); g.click("[data-a=apre]"); g.wait_for_selector("#pkneed"); ck("and opens it as it was", E("() => __app.pk().base") == a["parcel"] and "NOTHING LEFT" in head())
    for w in (1366, 1920): g.set_viewport_size(dict(width=w, height=768)); g.wait_for_timeout(400); ck(f"nothing runs off the side at {w} wide", E("() => ['pkl', 'pkr'].every(i => { const e = document.getElementById(i); return e.scrollWidth <= e.clientWidth + 1; }) && document.querySelector('#pkw header').scrollWidth <= innerWidth"))
    ck("no page errors", not er, str(er)); b.close()
print("problems", len(bad)); assert not bad
