"""Checks that the office page and the public page are really separate.

    python3 src/build.py && python3 src/build.py public
    python3 tests/check_views.py

Needs Playwright with Chrome. Set CHROME to its path if it is not found. Nothing here uses real people or petitions.
"""
import os, re, sys
from playwright.sync_api import sync_playwright
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, v, note=""):
    print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note else "")); v or bad.append(name)

txt = {v: re.sub(r'<script[^>]* id="d(?:at|[0-2])">[^<]*</script>|content="https://[^"]*/social\.png"', "", open(os.path.join(root, f), encoding="utf-8").read()) for v, f in (("office", "index.html"), ("public", "public.html"))}
for w in ("stipulat", "petition", "appeal packet", "PKSTD", "openSet", "openData", "saveHouse", "adv:", "index.html", "github", "office view"):
    ok(f"public file has no '{w}'", w.lower() not in txt["public"].lower())
m = re.search(r"adv:\{[^}]*\}", txt["office"]).group(0)
ok("office file holds no respond or stipulate numbers", not re.search(r"\d", m), m)
ok("office marks are gone from both files", all("OFFICE*/" not in t for t in txt.values()))

READY = "() => window.__app && __app.S.D.parcels.length > 5000"
PICKS = """n => { const A = __app, S = A.S, o = {}; const L = S.D.parcels.filter((p, i) => i % 101 === 7 && p.av && p.sf); for (const p of L.slice(0, n)) { A.pick(p.id, false); o[p.id] = A.chosen().map(r => r.c.id + ':' + Math.round(r.score || 0)); } return o; }"""
with sync_playwright() as p:
    path = os.environ.get("CHROME"); b = p.chromium.launch(**({"executable_path": path} if path else {}))
    def page(f, w=1300, h=900, **k):
        c = b.new_context(viewport={"width": w, "height": h}, **k); g = c.new_page(); g.errs = []; g.on("pageerror", lambda e: g.errs.append(str(e)))
        g.route(re.compile(r"^https?://"), lambda r: r.abort()); g.set_default_timeout(120000); g.goto("file://" + os.path.join(root, f)); g.wait_for_function(READY); return g
    labels = "() => [...document.querySelectorAll('button,a')].filter(x => x.offsetParent).map(x => x.innerText.trim())"

    o, u = page("index.html"), page("public.html")
    ok("office page links to the public page", o.evaluate("() => { const a = document.getElementById('vw'); return !!a.offsetParent && a.getAttribute('href') === 'public.html' && a.target === '_blank'; }"))
    ok("public page has no link or button to the office", not u.evaluate("() => document.getElementById('vw')") and not any(re.search("office view|settings|appeal|load county", x, re.I) for x in u.evaluate(labels)))
    for q in ("?view=office", "#office"):
        u.goto("about:blank"); u.goto("file://" + os.path.join(root, "public.html") + q); u.wait_for_function(READY); ok(f"public page stays public with {q}", u.evaluate("() => __app.S.pub"))
    ok("public page has no office functions to call", not u.evaluate("() => ['pkStart','petStart','advise','openSet','openData','setView'].filter(k => k in __app).length"))
    # each page has its own settings, so the office page borrows the public page's here. With the same settings, the shared rules have to give the same sales
    o.evaluate("c => { Object.assign(__app.S.cfg, c, {nbg: []}); }", u.evaluate("() => JSON.parse(JSON.stringify(__app.S.cfg))"))
    a, c = o.evaluate(PICKS, 150), u.evaluate(PICKS, 150); call = u.evaluate("ids => ids.filter(i => __app.noCmp(__app.PARC(i)))", list(a)); back = o.evaluate("ids => ids.filter(i => { __app.pick(i, false); return __app.S.rx; })", list(a)); a = {k: v for k, v in a.items() if k not in call and k not in back}; full = [k for k in a if len(a[k]) >= 5]; d = [k for k in full if sorted(a[k]) != sorted(c.get(k))]
    ok("with the same settings, both pages pick the same sales when five are close", not d and len(full) > 100, f"{len(full)} homes, {len(d)} differ")
    # each page looks further in its own way when it comes up short, so homes where the office page did are left out. The public page looks further when the office page comes up short. It only adds, and never drops a close match
    short = [k for k in a if len(a[k]) < 5]; ok("the wider search keeps every close match", all(set(a[k]) <= set(c[k]) and len(c[k]) >= len(a[k]) for k in short), f"{len(short)} homes")

    # the public page from start to finish, on a computer and a phone, in both languages
    for w, h, n in ((1300, 900, "computer"), (390, 844, "phone")):
        g = page("public.html", w, h); pid = g.evaluate("() => { const A = __app; for (const p of A.S.D.parcels) { if (!p.av || !p.sf || p.use !== 'Single family') continue; A.pick(p.id, false); if (A.chosen().length === 5) return p.id; } }")
        g.evaluate("() => __app.openMenu()"); t = g.inner_text("#dlg"); ok(f"public menu, {n}", not re.search("office|packet|settings|load county", t, re.I), t.replace("\n", ", ")[:110]); g.keyboard.press("Escape")
        for f in ("openCmp", "openRep", "openHow", "openHelp", "openFil"): g.evaluate(f"() => __app.{f}()"); g.keyboard.press("Escape")
        g.evaluate("() => { const s = document.getElementById('list'); __app.openDet(__app.S.subj); }"); g.keyboard.press("Escape")
        g.evaluate("() => { __app.book(); __app.setLang('es'); __app.openRep(); }"); ok(f"public report in Spanish, {n}", g.evaluate("() => document.documentElement.lang") == "es")
        ok(f"public page ran with no errors, {n}", not g.errs, "; ".join(g.errs)[:200])

    # the office lines start empty, can be typed, are kept, and can be cleared
    g = page("index.html"); A0 = "() => { __app.pkForget(); for (const p of __app.S.D.parcels) { if (!p.av || !p.sf || p.use !== 'Single family') continue; __app.pick(p.id, false); if (__app.chosen().length === 5) break; } __app.pkStart(); if (MKT) { const k = __app.pk(); k.mkt = String(Math.round(k.subj.av / MKT)); } const r = __app.advise(); return {unset: !!r.unset, do: r.do || ''}; }"
    A = A0.replace("MKT", "0"); r = g.evaluate(A); ok("no suggestion until the office sets its lines", r["unset"] and not r["do"], str(r))
    def setl(vals):
        g.evaluate("() => { document.querySelectorAll('dialog[open]').forEach(d => d.close()); __app.openSet('adv'); }")
        for k, v in vals.items(): e = g.locator(f"#s-adv_{k}"); e.evaluate("(x, v) => { x.value = v; x.dispatchEvent(new Event('input', {bubbles: true})); x.dispatchEvent(new Event('change', {bubbles: true})); }", v)
        g.evaluate("() => document.querySelector('#dlg [data-d=ok]').click()"); g.wait_for_timeout(200); return g.evaluate("() => __app.HOUSE().adv")
    # made up numbers, not the office's
    s = setl({"over": "110", "floor": "80"}); ok("typed lines are saved", s == {"over": 110, "floor": 80}, str(s))
    r = g.evaluate(A); ok("a suggestion shows from the similar sales once the lines are set", not r["unset"] and r["do"] in ("respond", "judge", "offer", "none"), str(r))
    r = g.evaluate(A0.replace("MKT", "1.2")); ok("the appraiser's own value takes over", r["do"] == "offer", str(r))
    g.reload(); g.wait_for_function(READY); ok("they are kept in this browser", g.evaluate("() => __app.HOUSE().adv.floor") == 80)
    s = setl({"over": "", "floor": ""}); ok("they can be cleared", s == {"over": None, "floor": None}, str(s))
    ok("office page ran with no errors", not g.errs and not o.errs, "; ".join(g.errs + o.errs)[:200]); b.close()
sys.exit(f"{len(bad)} failed" if bad else 0)
