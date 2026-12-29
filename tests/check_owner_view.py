"""Checks three things added in 0.29. Run from the repository root after building both pages:

    CHROME=/usr/bin/google-chrome python3 tests/check_owner_view.py

1. The owner's view on the office page shows the same sales, in the same order, as the public page, and leaves the office page as it was.
2. A shared link pasted in the office search box gives what the public page gives for that link.
3. The market change figures match a separate calculation with NumPy and SciPy.
"""
import os, random, re, sys
import numpy as np
from scipy import stats
from playwright.sync_api import sync_playwright
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); N = int(os.environ.get("N", 400))
def page(b, f):
    g = b.new_page(viewport={"width": 1366, "height": 900}); g.set_default_timeout(600000); g.errors = []; g.on("pageerror", lambda e: g.errors.append(str(e)))
    g.route(re.compile(r"^https?://"), lambda r: r.abort()); g.goto("file://" + os.path.join(root, f))
    g.wait_for_function("() => window.__app && !document.getElementById('dat').textContent && __app.S.D.parcels.length > 5000"); g.wait_for_timeout(1500); return g
with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {"channel": "chrome"}))
    o, u = page(b, "index.html"), page(b, "public.html"); bad = 0
    by = o.evaluate("() => { const m = {}; for (const p of __app.S.D.parcels) (m[p.use] = m[p.use] || []).push(p.id); return m; }"); random.seed(29); ids = []
    for k, v in sorted(by.items()): ids += random.sample(v, min(len(v), max(12, round(N * len(v) / sum(map(len, by.values()))))))
    A = o.evaluate("""ids => ids.map(id => { const a = __app, S = a.S; a.pick(id, false); const was = JSON.stringify([S.cfg, S.per, S.where, S.F, S.top, S.pub, [...S.sel], a.chosen().map(r => [r.c.id, r.score])]), r = a.ownerPicks();
        a.refresh(); return {L: r.L.map(x => x.id + x.price), no: r.no, text: r.text, same: was === JSON.stringify([S.cfg, S.per, S.where, S.F, S.top, S.pub, [...S.sel], a.chosen().map(r => [r.c.id, r.score])])}; })""", ids)
    B = u.evaluate("ids => ids.map(id => { const a = __app; a.pick(id, false); return a.chosen().map(r => r.c.id + r.c.sale.price); })", ids)
    for i, x, y in zip(ids, A, B):
        if (x["L"] != y and not x["no"]) or not x["same"]: bad += 1; print("differs", i, x, y)
    print(f"owner's view: {len(ids)} properties, {sum(bool(x['no']) for x in A)} the public page does not compare, {bad} mismatches"); hm = random.sample(by["Single family"], 40); n = 0
    for k, i in enumerate(hm):
        h = u.evaluate("""([id, k]) => { const a = __app; a.pick(id, false); if (k % 3 === 0) { a.S.per = '24'; a.S.perSet = true; a.retop(); } if (k % 3 === 1) { const c = a.chosen(); if (c.length > 1) a.tog(c[0].c.id); } if (k % 3 === 2) { a.S.per = 'custom'; a.S.perSet = true; a.S.F.from = '2025-03-01'; a.S.F.to = '2026-02-15'; a.retop(); }
            return {h: a.linkOf(), L: a.chosen().map(r => r.c.id + r.c.sale.price)}; }""", [i, k])
        r = o.evaluate("h => { const a = __app; if (!a.pasteLink('https://example.org/public.html' + h)) return null; document.getElementById('dlg').close(); return a.ownerPicks(a.readLink(h)).L.map(x => x.id + x.price); }", h["h"]); n += r != h["L"]
        if r != h["L"]: print("link differs", h, r)
    print(f"shared links: {len(hm)} tried, {n} mismatches"); bad += n
    m = 0
    for k in ("Single family", "Condo", "Manufactured home", "Residential land", "2 to 4 units"):
        seen = set()
        for i in random.sample(by[k], min(60, len(by[k]))):
            c = o.evaluate("id => __app.cyOf(__app.PARC(id))", i)
            if c in seen: continue
            seen.add(c); f, q = o.evaluate("id => { const a = __app; a.pick(id, false); a.pkForget(); a.pkStart(); const f = a.mktFacts(); return [f, a.trendSales(a.S.subj, 2026, f.c).map(([p, s]) => [p.av, s.price, s.t])]; }", i)
            if "b" not in f: continue
            q = np.array(q, float); y = np.log(q[:, 0] / q[:, 1]); x = (q[:, 2] - 1767225600000) / 864e5 / 30.4375; lo, hi = np.percentile(y, [25, 75]); g = (y >= lo - 3 * (hi - lo)) & (y <= hi + 3 * (hi - lo)); y, x = y[g], x[g]
            X = np.c_[np.ones(len(x)), x]; I = np.linalg.inv(X.T @ X); w = I @ X.T @ y; e = y - X @ w; h = (X @ I * X).sum(1); se = (I @ (X.T * (e ** 2 / (1 - h) ** 2)) @ X @ I)[1, 1] ** .5; t = stats.t.ppf(.975, len(y) - 2); P = lambda z: 100 * (np.exp(-z) - 1)
            m += 1
            if max(abs(P(w[1]) - f["b"]), abs(P(w[1] + t * se) - f["lo"]), abs(P(w[1] - t * se) - f["hi"])) > 1e-3 or f["n"] != len(y): bad += 1; print("trend differs", k, c, f["b"], P(w[1]))
    print(f"market change: {m} groups checked"); er = o.errors + u.errors
    if er: print(er)
    b.close(); print("passed" if not bad and not er else "FAILED"); sys.exit(bool(bad or er))
