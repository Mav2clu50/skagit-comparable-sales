"""Checks the wider search, home links, and one page report on the public page.

    python3 src/build.py && python3 src/build.py public
    python3 tests/check_wider.py

Needs Playwright with Chrome. Set CHROME to its path if it is not found. PACS is not reached here, so sales go by the deed rules.
"""
import os, re, sys
from playwright.sync_api import sync_playwright
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, v, note=""):
    print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note else "")); v or bad.append(name)
READY = "() => window.__app && __app.S.D.parcels.length > 5000"
COVER = """n => { const A = __app, S = A.S, P = S.D.parcels.filter(p => p.av > 0), G = {}, o = {}; for (const p of P) { const k = p.use + (p.sf > 0 ? ', home' : ', no home'); (G[k] = G[k] || []).push(p); }
  let z = 7; const rnd = () => (z = (z * 16807) % 2147483647) / 2147483647, W0 = Date.UTC(2025, 3, 1), W1 = Date.UTC(2026, 8, 30), five = Date.now() - 5 * 365.25 * 864e5;
  for (const [k, L] of Object.entries(G)) { const r = o[k] = {all: L.length, n: 0, five: 0, some: 0, call: 0, bad: []}; for (let i = 0; i < Math.min(n, L.length); i++) { const p = L[Math.floor(rnd() * L.length)]; A.pick(p.id, false); const c = A.chosen(), x = S.sx; r.n++; if (A.noCmp(p)) { r.call++; if (c.some(q => !q.own)) r.bad.push(p.id + ' has sales'); continue; } if (c.length === 5) r.five++; if (c.length) r.some++;
    for (const q of c) { if (q.own) continue; if (((q.c.tsf || q.c.sf) > 0) !== ((p.tsf || p.sf) > 0) && !q.c.pk) r.bad.push(p.id + ' land and home'); if (!q.c.sale.ok || q.c.sale.t < five) r.bad.push(p.id + ' sale'); const old = q.c.sale.t < W0 || q.c.sale.t > W1; if (old && !/older sale/.test(A.sxNote(q.c))) r.bad.push(p.id + ' old sale not marked'); const farm = /^Open space/.test(p.use) && /^(Single family|Manufactured home)$/.test(q.c.use); /* a farm home and a home on its own land are the same kind since 0.24 */ if (q.c.use !== p.use && !farm && p.sf > 0 && !/another kind/.test(A.sxNote(q.c))) r.bad.push(p.id + ' kind not marked'); if (p.wf !== 1 && q.c.wf === 1) r.bad.push(p.id + ' water'); }
    const v = c.map(q => q.c.sale.price); if (v.some((y, j) => j && y > v[j - 1])) r.bad.push(p.id + ' order'); } }
  return o; }"""
with sync_playwright() as p:
    path = os.environ.get("CHROME"); b = p.chromium.launch(**({"executable_path": path} if path else {}))
    def page(f="public.html", w=1300, h=900, tail=""):
        c = b.new_context(viewport={"width": w, "height": h}); g = c.new_page(); g.errs = []; g.on("pageerror", lambda e: g.errs.append(str(e)))
        g.route(re.compile(r"^https?://"), lambda r: r.abort()); g.set_default_timeout(300000); g.goto("file://" + os.path.join(root, f) + tail); g.wait_for_function(READY); return g
    g = page(); g.evaluate("() => { history.pushState = history.replaceState = () => {}; }"); r = g.evaluate(COVER, 60); n = five = some = 0
    for k, x in sorted(r.items(), key=lambda q: -q[1]["all"]):
        print(f"      {k:44}{x['all']:7,}  five {x['five']}/{x['n']}  call us {x['call']}"); ok(f"sound picks, {k}", not x["bad"], ", ".join(x["bad"][:4]))
        if x["call"] < x["n"]: w = x["all"] / x["n"]; n += x["n"] * w; five += x["five"] * w; some += x["some"] * w
    ok("nearly every home and home site gets five", five / n > .97, f"{five / n:.1%} get five, {some / n:.1%} get at least one")
    ok("property that is not a home or home site gets none", all(r[k]["call"] == r[k]["n"] for k in ("Commercial, no home", "Commercial, home", "Open space, farm or timber, no home")))
    # a full list of close matches is left as it was
    ID = "() => { const A = __app; for (const p of A.S.D.parcels) { if (!p.av || !p.sf || p.use !== 'Single family') continue; A.pick(p.id, false); if (A.chosen().length === 5 && !A.S.sx) return p.id; } }"
    g = page(); pid = g.evaluate(ID); ok("a home with five close matches is not widened", bool(pid))
    # links: a refresh, a sent link, choices kept, back button, and nonsense
    A = "() => __app.chosen().map(r => r.c.id)"; ids = g.evaluate(A); ok("the address holds the home", g.url.endswith("#" + pid), g.url[-12:])
    g.reload(); g.wait_for_function(READY); ok("a refresh keeps the home and its sales", g.evaluate(A) == ids)
    g.evaluate("id => __app.tog(id)", ids[1]); want = g.evaluate(A); u = g.url; g.reload(); g.wait_for_function(READY); ok("a refresh keeps sales someone chose", g.evaluate(A) == want and len(want) == 4 and g.evaluate("() => __app.S.mine"))
    k = page(tail="#" + u.split("#")[1]); ok("the link opens the same thing somewhere else", k.evaluate(A) == want)
    g.evaluate("() => __app.pick('P34117')"); g.go_back(); g.wait_for_timeout(300); ok("the back button returns to the last home", g.evaluate("() => __app.S.subj && __app.S.subj.id") == pid and g.evaluate(A) == want)
    for t in ("#office", "#P999999999", "#P1&sales=<b>x", "#" + pid + "&sales=P0,zz&dates=99&with=P0"):
        k = page(tail=t); ok(f"a bad link does no harm, {t[:24]}", not k.errs and k.evaluate("() => __app.S.pub"), "; ".join(k.errs)[:120])
    # custom dates can be typed, on a phone too
    k = page(w=390, h=844); k.evaluate("id => { __app.pick(id); __app.openFil(); }", pid); k.select_option("#fper", "custom"); k.fill("#f-from", "2022-09-01"); k.fill("#f-to", "2023-09-01"); k.locator('#dlg [data-d="ok"]').click(); k.wait_for_timeout(300)
    d = k.evaluate("() => __app.chosen().map(r => new Date(r.c.sale.t).toISOString().slice(0, 10))"); ok("custom dates work on a phone and are not widened", bool(d) and all("2022-09-01" <= x <= "2023-09-01" for x in d), ", ".join(d)); ok("the link keeps the dates", "dates=2022-09-01_2023-09-01" in k.url)
    # the keyboard stays put after Remove
    k = page(); k.evaluate("id => __app.pick(id)", pid); k.locator("#list [data-a=tog]").nth(1).focus(); k.keyboard.press("Enter"); k.wait_for_timeout(200); ok("the keyboard stays in the list after Remove", k.evaluate("() => document.activeElement.dataset.a") == "tog")
    k.evaluate("() => __app.tour()"); k.wait_for_timeout(300); z = []
    for _ in range(5): z.append(k.evaluate("() => { const r = document.querySelector('#tour .sp0').getBoundingClientRect(); return r.width > 20 && r.height > 20; }")); k.locator('#tour [data-t="n"]').click(); k.wait_for_timeout(200)
    ok("every step of the tour points at something", all(z), str(z))
    # one page means one page
    over = []; T = page()
    for i in (pid, "P34117", "P25165", "P59606"):
        for ten in (0, 1):
            T.evaluate("([i, ten]) => { __app.pick(i, false); if (ten) __app.moreL().slice(0, 10 - __app.chosen().length).forEach(r => __app.tog(r.c.id)); }", [i, ten])
            for l in ("en", "es"):
                T.evaluate("l => __app.setLang(l)", l); h = T.evaluate("() => __app.repES(__app.repOne())"); q = b.new_page(); q.set_content(h); q.wait_for_timeout(100); pdf = q.pdf(prefer_css_page_size=True); q.close(); c = len(re.findall(rb"/Type\s*/Page[^s]", pdf)); c == 1 or over.append(f"{i} {l} {ten} {c}")
    ok("the one page report fits one page", not over, ", ".join(over)); ok("no errors", not (g.errs + k.errs + T.errs), "; ".join(g.errs + k.errs + T.errs)[:200])
    b.close()
sys.exit(f"{len(bad)} failed" if bad else 0)
