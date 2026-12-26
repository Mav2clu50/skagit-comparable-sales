"""Checks the Color by box: the ranges it works out, what gets a color, and the office page's editor.

    python3 src/build.py && python3 src/build.py public
    python3 tests/check_colors.py

Needs Playwright with Chrome. Set CHROME to its path if it is not found.
"""
import os, re, sys
from playwright.sync_api import sync_playwright
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, v, note=""):
    print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note else "")); v or bad.append(name)
READY = "() => window.__app && __app.S.D.parcels.length > 5000"; FACTS = ["price", "liv", "lot", "yb", "q", "cd", "date"]
AT = "([i, s]) => { const A = __app; A.pick(i); A.V.x = A.S.subj.x; A.V.y = A.S.subj.y; A.V.s = s; A.draw(); }"
def acres(g, home, scale): g.evaluate(AT, [home, scale]); g.wait_for_timeout(1500); return g.evaluate("() => __app.cuts('lot')")
with sync_playwright() as p:
    path = os.environ.get("CHROME"); b = p.chromium.launch(**({"executable_path": path} if path else {}))
    def page(f, w=1300, h=900):
        c = b.new_context(viewport={"width": w, "height": h}); g = c.new_page(); g.errs = []; g.on("pageerror", lambda e: g.errs.append(str(e)))
        g.route(re.compile(r"^https?://"), lambda r: r.abort()); g.set_default_timeout(60000); g.goto("file://" + os.path.join(root, f)); g.wait_for_function(READY); return g
    u, o = page("public.html"), page("index.html")
    # the ranges, against made up numbers with a known answer
    F = lambda a, L, n: u.evaluate("([a, L, n]) => __app.fitCuts(a, L, n)", [a, L, n]); hund = list(range(1, 101))
    ok("100 even numbers split into five even ranges", F(hund, list(range(1, 101)), 5) == [21, 41, 61, 81], str(F(hund, list(range(1, 101)), 5)))
    ok("the best round numbers are used when even ones are not allowed", F(hund, [10, 25, 50, 75, 90], 4) == [25, 50, 75]); ok("numbers that are all the same get one range", F([5] * 40, [1, 5, 10], 5) == [])
    import itertools, random
    R = random.Random(3); miss = 0
    for _ in range(60):   # every possible set of ranges, tried by hand here
        a = [R.choice([R.randint(1, 60), R.randint(1, 12)]) for _ in range(80)]; L = sorted(R.sample(range(2, 60), 9)); n = R.choice([3, 4, 5]); q = F(a, L, n)
        def share(c): e = [-1e9, *c, 1e9]; return [sum(x <= v < y for v in a) / len(a) for x, y in zip(e, e[1:])]
        def cost(c): return sum((v - 1 / (len(c) + 1)) ** 2 for v in share(c))
        best = None
        for k in range(n, 1, -1):
            S = [c for c in itertools.combinations(L, k - 1) if min(share(c)) >= .04 - 1e-9]
            if S: best = min(map(cost, S)); break
        miss += not (best is None and q == [] or best is not None and len(q) == k - 1 and abs(cost(q) - best) < 1e-9)
    ok("ranges are the most even ones there are, 60 made up lists", not miss, f"{miss} wrong")
    # town and country
    u.select_option("#shade", "lot"); town, rural = acres(u, "P26520", .05), acres(u, "P34117", .006); ok("acreage breaks smaller in town than in the country", max(town) < .5 and max(rural) >= 5, f"town {town}, country {rural}")
    same = u.evaluate("() => { const A = __app, q = A.cuts('lot').join(); A.V.x += 300; A.refit('lot'); return q === A.cuts('lot').join(); }"); ok("a small move of the map does not change the ranges", same)
    # what gets a color
    for k in FACTS:
        u.select_option("#shade", k); r = u.evaluate("k => { const A = __app, P = A.S.D.parcels, homes = new Set(['Commercial', 'Other', 'Multifamily 5 or more']); let n = 0, off = 0; for (const p of P) if (A.shadeOf(p)) { n++; if (homes.has(p.use) && !A.SHD[k].s) off++; } return [n, off]; }", k); ok(f"{k} colors homes and not businesses", r[0] > 500 and not r[1], f"{r[0]:,} colored")
    n = u.evaluate("() => { const A = __app, m = A.S.D.parcels.filter(p => A.valOf('price', p) !== null); return [m.length, m.filter(p => A.valOf('price', p) < 1000).length]; }"); ok("sale price colors every open market sale in the dates", n[0] > 1500 and not n[1], f"{n[0]:,} parcels")
    # each color is darker than the last, so it reads in black and white and for color blind readers
    lum = "() => Object.entries(__app.RAMP).filter(([k]) => k !== 'split').every(([k, [, c]]) => c.map(x => [1, 3, 5].reduce((s, i, j) => s + parseInt(x.slice(i, i + 2), 16) * [.299, .587, .114][j], 0)).every((v, i, a) => !i || a[i - 1] - v > 25))"
    ok("every family of colors runs clearly from light to dark", u.evaluate(lum))
    # speed
    u.evaluate(AT, ["P26520", .02]); u.select_option("#shade", "liv"); u.wait_for_timeout(600); t = u.evaluate("async () => { const A = __app, t = performance.now(); for (let i = 0; i < 5; i++) { A.V.x += 5; A.draw(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); } return (performance.now() - t) / 5; }"); ok("the map stays quick with colors on", t < 250, f"{t:.0f} ms a frame")
    # the public page has no editor
    ok("the public page has no color editor", not u.evaluate("() => 'openColors' in __app || !!document.getElementById('kEd') || [...document.querySelectorAll('#shade option')].some(o => /edit/i.test(o.text))") and "mapcolors" not in open(os.path.join(root, "public.html"), encoding="utf-8").read())
    u.evaluate("() => __app.setLang('es')"); left = []
    for k in FACTS: u.select_option("#shade", k); left += re.findall(r"Under|Before|or (?:more|less|larger|newer|higher|lower)|\bto\b|Ranges|months", u.inner_text("#key"))
    ok("the color key is all in Spanish", not left, str(left[:5]))
    # the editor on the office page
    o.evaluate("() => __app.pick('P26520')"); o.select_option("#shade", "lot"); o.click("#kEd"); o.click("[data-m=own]"); o.fill("[data-q='0']", "9"); o.press("[data-q='0']", "Tab"); ok("ranges out of order are not accepted", o.locator("#mcE").is_visible())
    o.fill("[data-q='0']", "0.07"); o.press("[data-q='0']", "Tab"); o.click("[data-p=teal]"); o.check("[data-o=bd]"); o.uncheck("[data-o=date]"); o.click("[data-d=ok]"); K = "() => [__app.cuts('lot')[0], __app.colorsOf('lot', 5)[4], [...document.querySelectorAll('#shade option')].map(x => x.value)]"
    a = o.evaluate(K); ok("staff can set ranges, colors, and facts", a[0] == .07 and a[1] == "#0a4656" and "bd" in a[2] and "date" not in a[2], str(a[:2])); o.reload(); o.wait_for_function(READY); ok("they are kept on the device", o.evaluate(K) == a)
    o.select_option("#shade", "+"); o.click("[data-d=all]"); o.click("[data-d=ok]"); a = o.evaluate(K); ok("Start everything over puts the standard back", a[0] != .07 and "date" in a[2] and "bd" not in a[2])
    for f in ("public.html", "index.html"):
        m = page(f, 390, 844); m.evaluate("() => { __app.pick('P26520'); document.getElementById('nMap').click(); }"); m.wait_for_timeout(300); m.select_option("#shade", "lot"); m.wait_for_timeout(300); ok(f"Color by works on a phone, {f}", m.locator("#key").is_visible() and m.evaluate("() => document.documentElement.scrollWidth <= innerWidth") and not m.errs)
    m = page("public.html", 390, 844); m.evaluate("() => { __app.pick('P26520'); document.getElementById('nMap').click(); }"); m.wait_for_timeout(300); m.select_option("#shade", "lot"); m.wait_for_timeout(300); m.click("#zh"); m.wait_for_timeout(500)
    r = m.evaluate("() => { const A = __app, k = document.getElementById('key').getBoundingClientRect(), b = document.getElementById('mapbox').getBoundingClientRect(); return A.chosen().map(r => b.top + b.height / 2 - (r.c.y - A.V.y) * A.V.s).filter(y => y > k.top - 10 || y < b.top + 40).length; }"); ok("on a phone, Show everything keeps the sales clear of the color key", r == 0, f"{r} covered")
    ok("no errors", not u.errs and not o.errs, "; ".join(u.errs + o.errs)[:200]); b.close()
print("PASS" if not bad else f"{len(bad)} failed"); sys.exit(bool(bad))
