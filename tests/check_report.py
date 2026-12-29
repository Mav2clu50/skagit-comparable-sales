"""Checks the printed reports: the public page's one page and full reports, and the office page's work sheet and handout.

    python3 src/build.py && python3 src/build.py public
    python3 tests/check_report.py
    python3 tests/check_report.py --save folder     also saves sample PDFs there

Needs Playwright with Chrome. Set CHROME to its path if it is not found. House photos are made up here, and the county's website is never called.
"""
import io, os, re, struct, sys, zlib
from playwright.sync_api import sync_playwright
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
out = sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv else ""
def ok(name, v, note=""):
    print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note else ""), flush=True); v or bad.append(name)
def png(w, h):
    row = b"\0" + bytes((90, 130, 160)) * w; f = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + f(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + f(b"IDAT", zlib.compress(row * h, 9)) + f(b"IEND", b"")
PHOTO, NONE = png(1600, 1200), {"P70833"}   # one home with no photo on the county's site
def web(r):
    m = re.search(r"/PublicImages/\d\d/(P\d+)\.jpg", r.request.url)
    r.fulfill(status=200, body=PHOTO, headers={"content-type": "image/png"}) if m and m.group(1) not in NONE else (r.fulfill(status=404, body="") if m else r.abort())
READY = "() => window.__app && __app.S.D.parcels.length > 5000"; pages = lambda pdf: len(re.findall(rb"/Type\s*/Page[^s]", pdf))
SAMPLE = """n => { const A = __app, G = {}, o = []; A.S.D.parcels.forEach((p, i) => { const k = p.use + (p.wf === 1 ? ' water' : '') + (p.sf ? '' : ' land'); (G[k] = G[k] || []).push(p.id); }); for (const k in G) { let got = 0; for (let j = 3; j < G[k].length && got < n; j += Math.max(1, Math.floor(G[k].length / 40))) { A.pick(G[k][j], false); if (A.chosen().length) { o.push(G[k][j]); got++; } } } return o; }"""
with sync_playwright() as p:
    path = os.environ.get("CHROME"); b = p.chromium.launch(**({"executable_path": path} if path else {}))
    def page(f, w=1300, h=900):
        c = b.new_context(viewport={"width": w, "height": h}); g = c.new_page(); g.errs = []; g.on("pageerror", lambda e: g.errs.append(str(e))); c.route(re.compile(r"^https?://"), web)
        g.set_default_timeout(120000); g.goto("file://" + os.path.join(root, f)); g.wait_for_function(READY); return g
    def pdf(g, name=""):
        """prints what the Print button would send: the same report, with the photos drawn small"""
        h = g.evaluate("() => __app.repOut()"); q = g.context.new_page(); q.set_content(h, wait_until="load"); q.wait_for_timeout(80); d = q.pdf(prefer_css_page_size=True); q.close()
        if out and name: os.makedirs(out, exist_ok=True); open(os.path.join(out, name + ".pdf"), "wb").write(d)
        return d
    U, O = page("public.html"), page("index.html")
    for g, who, kinds in ((U, "public", (("one page", "S.repAll = false", 1), ("full report", "S.repAll = true", 2))), (O, "office", (("work sheet", "S.repHand = false", 2), ("handout", "S.repHand = true", 1)))):
        ids = g.evaluate(SAMPLE, 1)
        for name, js, want in kinds:
            over = []; n = 0
            for lang, ph, some in [("en", "true", ids), ("en", "false", ids[:6])] + ([("es", "true", ids[::2])] if who == "public" else []):
                if who == "public": g.evaluate("l => __app.setLang(l)", lang)
                for i in some:
                    g.evaluate(f"i => {{ const S = __app.S; __app.pick(i, false); {js}; S.repPh = {ph}; }}", i); k = pages(pdf(g)); n += 1; k == want or (want == 2 and k == 3) or over.append(f"{i} {lang} photos {ph}: {k}")
            ok(f"the {who} {name} prints on {'one letter page' if want == 1 else 'two letter pages, or three when crowded'}", not over, f"{n} printed" + ("; " + ", ".join(over[:12]) if over else ""))
        if who == "public": g.evaluate("() => __app.setLang('en')")
        ok(f"{who} reports ran with no errors", not g.errs, "; ".join(g.errs)[:300])

    # Spanish leaves no English behind
    left = U.evaluate("""() => { const A = __app, o = new Set(); A.setLang('es'); for (let i = 7; i < A.S.D.parcels.length; i += 1511) { A.pick(A.S.D.parcels[i].id, false); if (!A.chosen().length) continue; for (const f of [A.repOne, A.repFull]) { const d = new DOMParser().parseFromString(A.repES(f()), 'text/html'); d.querySelectorAll('style, h1, .p2h, .a b:first-child, .g thead').forEach(x => x.remove()); const w = document.createTreeWalker(d.body, 4); while (w.nextNode()) { const t = w.currentNode.data.trim(); if (/\\b(the|sales|sold|homes?|with|parcels?|miles|before|after|larger|smaller|newer|older|more|less|page|and)\\b/i.test(t) && !/^vecindario|^[A-ZÁÉÍÓÚ].*(Inside|Only|Residential|Homes?)/.test(t)) o.add(t); } } } A.setLang('en'); return [...o]; }""")
    ok("the Spanish reports have no English left in them", not left, "; ".join(left[:8]))

    # the report has its own language, on both pages
    for g, who in ((U, "public page"), (O, "office handout")):
        g.evaluate("() => { document.querySelectorAll('dialog[open]').forEach(d => d.close()); __app.S.repHand = true; __app.S.repAll = false; __app.pick('P101327', false); __app.openRep(); }"); g.locator('#dlg [data-d="ls"]').click(); g.wait_for_timeout(200)
        t = g.evaluate("() => { const d = new DOMParser().parseFromString(__app.repOut(), 'text/html'); return [d.documentElement.lang, d.body.textContent, document.documentElement.lang || 'en', document.getElementById('dlg').querySelector('h2').textContent, document.querySelector('.hn').textContent]; }")
        ok(f"the {who} prints in Spanish while the page stays in English", t[0] == "es" and "Estas ventas no fijaron su valor" in t[1] and "Valor tasado al 1 de enero de 2026" in t[1] and t[2] == "en" and t[3] == "Report" and t[4] == "Comparable Sales", str(t[2:]))
        ok(f"every Spanish line starts with a capital, {who}", g.evaluate("() => [...new DOMParser().parseFromString(__app.repOut(), 'text/html').querySelectorAll('.bw span:first-of-type')].every(q => !/^[a-záéíóúñ]/.test(q.textContent))"))
        g.locator('#dlg [data-d="le"]').click(); ok(f"and back to English, {who}", "These sales did not set your value" in g.evaluate("() => __app.repOut()")); ok(f"the preview is not cut off, {who}", g.evaluate("() => { const r = document.getElementById('rp'), o = r.parentNode; return o.scrollWidth <= o.clientWidth + 1; }")); g.evaluate("() => { __app.S.repLang = null; document.getElementById('dlg').close(); }")
    O.evaluate("() => { __app.S.repHand = false; __app.S.repLang = 'es'; __app.openRep(); }"); ok("the work sheet stays in English and has no language switch", O.locator('#dlg [data-d="ls"]').count() == 0 and "work sheet" in O.evaluate("() => __app.repOut()")); O.evaluate("() => { __app.S.repLang = null; document.getElementById('dlg').close(); }")
    U.evaluate("() => { __app.setLang('es'); __app.S.repLang = 'en'; }"); ok("a page in Spanish can print in English", "These sales did not set your value" in U.evaluate("() => __app.repOut()") and U.evaluate("() => document.documentElement.lang") == "es"); U.evaluate("() => { __app.setLang('en'); }")

    # what the reports say
    ID = "P101327"
    for g in (U, O): g.evaluate("i => { __app.pick(i, false); __app.S.repPh = true; __app.S.repAll = false; }", ID)
    O.evaluate("() => { __app.S.repHand = true; }"); TXT = "() => { const d = new DOMParser().parseFromString(__app.repOut(), 'text/html'); return {n: [...d.querySelectorAll('.r:not(.me)')].map(r => [+r.querySelector('.ph i, .n').textContent, r.querySelector('.a b:last-child').textContent]), t: d.body.textContent, map: d.querySelector('.mp').src.length}; }"
    h = O.evaluate(TXT); ok("the handout numbers its sales from the highest price to the lowest", [x[0] for x in h["n"]] == list(range(1, len(h["n"]) + 1)) and [int(re.sub(r"\D", "", x[1])) for x in h["n"]] == sorted((int(re.sub(r"\D", "", x[1])) for x in h["n"]), reverse=True), str(h["n"]))
    ok("the office list and the handout give each sale the same number", O.evaluate("() => __app.chosen().map(r => r.c.sale.price)") == [int(re.sub(r"\D", "", x[1])) for x in h["n"]])
    O.evaluate("() => { __app.S.repHand = false; }"); w = O.evaluate(TXT)["t"]; u = U.evaluate(TXT)["t"]; ok("staff parts are on the work sheet only", "surround this home" in w and "next five" in w and not re.search("surround this home|next five|similarity \\d", h["t"] + u))
    ok("reports for owners say the sales did not set the value", all("These sales did not set your value." in t for t in (h["t"], u))); ok("the work sheet does not talk to the owner", not re.search(r"\byour value\b", w))
    nums = "() => { const d = new DOMParser().parseFromString(__app.repOut(), 'text/html'); return [...d.querySelectorAll('.r:not(.me)')].map(r => r.querySelector('.ph i, .n').textContent + r.querySelector('.id').textContent).join(); }"; a = O.evaluate("() => { __app.S.repHand = false; }") or O.evaluate(nums); O.evaluate("() => { __app.S.repHand = true; }"); ok("a sale has one number on the work sheet and the handout", a == O.evaluate(nums), a); O.evaluate("() => { __app.S.repHand = false; }")
    raw = O.evaluate("() => [...__app.chosen(), {c: __app.S.subj}].map(r => r.c.av)"); show = {int(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", w)}; pr = set(O.evaluate("() => __app.chosen().map(r => r.c.sale.price)")); ok("no comparable's assessed value is on the work sheet", not [v for v in raw[:-1] if v in show and v not in pr and v != raw[-1]]); ok("no price per square foot", not re.search(r"per sq|/ ?sq", w + u + h["t"], re.I))
    # better and worse, worked out a second way from the records
    wrong = O.evaluate("""() => { const A = __app, o = []; const P = A.S.D.parcels; for (let i = 5; i < P.length; i += 701) { A.pick(P[i].id, false); const s = A.S.subj, ch = A.chosen(); if (!ch.length || !(s.tsf || s.sf)) continue; const d = new DOMParser().parseFromString(A.repWork(), 'text/html'); [...d.querySelectorAll('.r:not(.me)')].forEach(r => { const id = r.querySelector('.id').textContent, x = ch.find(q => (q.c.pk ? q.c.pk.ids[0] : q.c.id) === id), bw = [...r.querySelectorAll('.bw')].map(q => q.textContent), of = k => bw.find(q => q.startsWith(k)) || ''; if (!x) { o.push(s.id + ' ' + id + ' unknown'); return; } if (x.own) return; const c = x.c, B = of('Better'), W = of('Worse'); if (s.q && c.q && s.q !== c.q && !(c.q > s.q ? /igher quality/ : /ower quality/).test(c.q > s.q ? B : W)) o.push(s.id + ' ' + c.id + ' quality'); if (s.cd && c.cd && s.cd !== c.cd && !(c.cd > s.cd ? /etter condition/ : /orse condition/).test(c.cd > s.cd ? B : W)) o.push(s.id + ' ' + c.id + ' condition'); if (/larger home/.test(W) || /smaller home/.test(B) || /more land/i.test(W) || /less land/i.test(B)) o.push(s.id + ' ' + c.id + ' side'); }); } return o; }""")
    ok("every quality and condition difference is named, on the right side", not wrong, ", ".join(wrong[:6]))
    nx = O.evaluate("""() => { const A = __app, o = []; const P = A.S.D.parcels; let n = 0; for (let i = 9; i < P.length; i += 431) { A.pick(P[i].id, false); const ch = A.chosen(); if (!ch.length) continue; const L = A.nextFive(ch), ids = new Set(ch.map(r => r.c.id)); n += L.length; if (L.length > 5 || L.some(x => ids.has(x.r.c.id) || Math.round(x.r.score) < A.S.cfg.minScore || !x.why.length && x.r.score < 99) || L.some((x, j) => j && L[j - 1].r.score < x.r.score)) o.push(P[i].id); } return [o, n]; }"""); ok("the next five are never on the list already, and all meet the lowest score", not nx[0], f"{nx[1]} sales")

    # each claim on the page, worked out a second way
    CLAIM = """step => { const A = __app, o = [], S = A.S, P = S.D.parcels, F = S.pub ? [A.repOne, A.repFull] : [A.repWork, A.repOne]; let n = 0, small = 0, warned = 0; for (let i = 13; i < P.length; i += step) { A.pick(P[i].id, false); const ch = A.chosen(), s = S.subj; if (!ch.length) continue; n++; const pr = ch.map(r => r.c.sale.price), above = pr.filter(x => x > s.av).length, say = m => o.push(s.id + ' ' + m);
      for (const f of F) { const d = new DOMParser().parseFromString(f(), 'text/html'); d.querySelectorAll('style').forEach(x => x.remove()); const t = d.body.textContent, owner = !/work sheet/.test(t), pg = d.querySelector('.pg').textContent;
        for (const r of ch) if (!pg.includes((r.c.pk ? r.c.pk.ids[0] : r.c.id))) say('parcel missing');
        if (s.av) { if (!/(Assessed|Full) value, January 1, 2026/.test(pg)) say('year'); const k = /(\\d) of these (\\d+) sold for more/.exec(pg); if (k && (+k[1] !== above || +k[2] !== ch.length)) say('count'); const hi = s.av > Math.max(...pr), lo = s.av < Math.min(...pr); if (hi !== /value is above (every sale here|this sale)/.test(pg)) say('above'); if (lo !== /value is below (every sale here|this sale)/.test(pg)) say('below'); if (hi) warned++; if (!hi && !lo && !k) say('no count'); } else if (!/No assessed value on file/.test(pg)) say('no value reason');
        if (/one price above and one below/.test(t) && !(s.av && Math.max(...pr) >= s.av && Math.min(...pr) <= s.av)) say('both sides'); if (/Nothing that stands out|0\\.0 miles|Comparable \\d/.test(t)) say('filler'); if (owner && !/Disagree with your value/.test(t)) say('next step');
        if (!(s.tsf || s.sf) && /[Tt]his home|each home|these homes/.test([...d.querySelectorAll('h2, .a, .c, th')].map(x => x.textContent).join('|')) && !S.pub === false) say('land called a home'); if (ch.length < 3 && /Lowest sale/.test(t)) say('range from ' + ch.length); if (f !== A.repOne) for (const r of ch) if (!t.includes(new Date(r.c.sale.t).toLocaleDateString('en-US', {timeZone: 'UTC', month: 'short', day: 'numeric', year: 'numeric'}))) say('full date'); }
      const z = [...A.repOut().matchAll(/style="zoom:([\\d.]+)/g)].map(x => +x[1]); if (z.some(x => x < .93)) say('type under 9 point'); if (z.length) small++; } return [n, o, small, warned]; }"""
    for g, who, step in ((U, "public", 811), (O, "office", 911)): c = g.evaluate(CLAIM, step); ok(f"every claim on the {who} reports is true", c[0] > 40 and not c[1], f"{c[0]} properties, {c[3]} with a value above every sale, {c[2]} in slightly smaller type; " + ", ".join(c[1][:6]))

    # photos: the switch, a home with none, and what gets printed
    O.evaluate("i => { __app.pick(i, false); __app.openRep(); }", ID); O.wait_for_timeout(2500); SH = "() => { const r = document.getElementById('rp').shadowRoot; return [r.querySelectorAll('.ph canvas').length, r.querySelectorAll('.ph img').length, r.querySelectorAll('.ph').length]; }"
    s = O.evaluate(SH); ok("photos are drawn small on the screen, and a home with none says so", s == [5, 0, 6], str(s)); s = O.evaluate("() => [...document.getElementById('rp').shadowRoot.querySelectorAll('.ph')].map(x => (x.querySelector('canvas') || {getAttribute: () => ''}).getAttribute('aria-label') + '|' + ((x.querySelector('em') || {}).textContent || ''))"); ok("a screen reader hears the address, and No photo only when there is none", sum(x.startswith("Photo of ") and x.endswith("|") for x in s) == 5 and sum(x == "|No photo" for x in s) == 1, str(s)); O.locator('#dlg [data-d="p0"]').click(); O.wait_for_timeout(300); s = O.evaluate(SH); ok("Photos off takes them out", s == [0, 0, 0], str(s)); ok("the keyboard stays on the switch", O.evaluate("() => document.activeElement.dataset.d") == "p0")
    O.reload(); O.wait_for_function(READY); ok("the choice is remembered", O.evaluate("() => __app.S.repPh") is False); O.evaluate("i => { __app.pick(i, false); __app.S.repPh = true; __app.openRep(); }", ID)
    O.evaluate("() => { const f = HTMLIFrameElement.prototype, g = Object.getOwnPropertyDescriptor(f, 'contentWindow').get; Object.defineProperty(f, 'contentWindow', {get() { const w = g.call(this); try { w.print = () => { window.__printed = [...w.document.querySelectorAll('.ph')].map(x => x.querySelector('canvas') ? 'small' : x.querySelector('img') ? 'big' : 'none').join(); }; } catch (e) {} return w; }}); }"); O.locator('#dlg [data-d="pr"]').click(); O.wait_for_function("() => window.__printed", timeout=30000); s = O.evaluate("() => window.__printed"); ok("the printer gets the small photos", s.count("small") == 5 and "big" not in s, s)

    # more than five sales: readable type on another sheet, not smaller type
    U.evaluate("i => { __app.pick(i, false); __app.moreL().slice(0, 10 - __app.chosen().length).forEach(r => __app.tog(r.c.id)); __app.S.repAll = false; }", ID); n = U.evaluate("() => __app.chosen().length"); k = pages(pdf(U, "public ten sales")); ok("ten sales go on to a second sheet", n == 10 and k == 2, f"{n} sales, {k} pages"); ok("and are not shrunk", 'style="zoom' not in U.evaluate("() => __app.repOut()"))
    for w, h in ((390, 844), (320, 640)):
        q = b.new_page(viewport={"width": w, "height": h}); q.set_content(U.evaluate("() => __app.repOut()")); ok(f"a saved report fits a {w} wide phone", q.evaluate("() => document.documentElement.scrollWidth <= innerWidth && getComputedStyle(document.querySelector('.bw')).fontSize === '14px'")); q.close()
        g = page("public.html", w, h); g.evaluate("i => { __app.pick(i, false); __app.openRep(); }", ID); ok(f"the report panel fits a {w} wide phone", g.evaluate("() => { const d = document.getElementById('dlg'); return d.scrollWidth <= d.clientWidth + 1; }") and not g.errs)
    if out:
        for g, who, js, name in ((U, "public", "S.repAll = false", "Public one page"), (U, "public", "S.repAll = true", "Public full report"), (O, "office", "S.repHand = false", "Office work sheet"), (O, "office", "S.repHand = true", "Office handout")):
            for i in (ID, "P117885", "P34117"): g.evaluate(f"i => {{ const S = __app.S; document.querySelectorAll('dialog[open]').forEach(d => d.close()); __app.pick(i, false); S.repPh = true; {js}; }}", i); pdf(g, f"{name} {i}")
    b.close()
print("\n" + (f"{len(bad)} failed" if bad else "PASS")); sys.exit(1 if bad else 0)
