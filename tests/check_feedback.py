"""Checks what the appraisers asked for after the December 30, 2026 demo. Everything here is made up: names, petitions, sales, and buildings. Parcel numbers of real homes are used only so the page can find them.

    python3 tests/check_feedback.py

Needs reportlab and Google Chrome. It serves the repository on this computer, because a page opened from a folder cannot read a PDF.
"""
import functools, http.server, json, os, re, sys, tempfile, threading
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from made_up_pacs import rows
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = 792; bad = []

class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript"}
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass

def ok(name, v, note=""):
    print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note != "" else "")); v or bad.append(name)

def petition(path, d):
    """The state's form in plain typed text."""
    c = canvas.Canvas(path, pagesize=(612, 792))
    def T(x, y, s, z=10): c.setFont("Helvetica", z); c.drawString(x, H - y, str(s))
    T(40, 40, "Petition: " + d["boe"]); T(180, 44, "Taxpayer Petition to the Skagit County Board of Equalization", 12)
    T(40, 130, "1. Account / Parcel Number: " + d["parcel"]); T(40, 160, "2. Owner: " + d["name"]); T(60, 178, "Street Address: " + d["street"]); T(60, 196, "City, State, Zip Code: " + d["csz"])
    T(60, 268, "Name of petitioner or authorized agent: " + d["agent"]); T(60, 310, "3. (a). Assessor's determination of true & fair"); T(330, 310, "(b). Your estimate of true & fair")
    for i, (l, k) in enumerate((("Land", 0), ("Improvement / Bldgs", 1), ("Total", 2))): T(60, 332 + i * 18, l); T(180, 332 + i * 18, "$ " + format(d["a"][k], ",")); T(330, 332 + i * 18, l); T(450, 332 + i * 18, "$ " + format(d["b"][k], ","))
    T(60, 400, "Date the Assessor's notice was mailed: 6/12/2026"); T(40, 446, "4. Specific reasons why you believe the Assessor's value does not reflect the true & fair market value."); y = 480
    for l in d["why"]: T(60, y, l); y += 15
    c.showPage(); T(40, 60, "5. Power of Attorney"); T(60, 100, "Signed this 22 day of June, 2026"); T(40, 160, "7. Description of property"); T(60, 180, "a. Address / location: " + d["addr"]); c.showPage()
    T(40, 60, "11. Documentary Evidence Worksheet"); X = (40, 170, 330, 420, 500)
    for x, l in zip(X, ("Parcel No.", "Address", "Land Size", "Sale Price", "Date of Sale")): T(x, 90, l, 9)
    for i, r in enumerate(d["comps"]):
        for x, v in zip(X, r): T(x, 111 + i * 20, v, 9)
    T(40, 300, "Check the following statement that applies:")
    for y, l, on in ((330, "I intend to submit additional documentary evidence to the Board of Equalization and the assessor no later than 21 business days", d["later"]), (370, "My petition is complete. I have provided all the documentary evidence that I intend to submit.", not d["later"])):
        c.rect(44, H - y - 1, 10, 10)
        if on: c.setLineWidth(2); c.line(45, H - y, 53, H - y + 8); c.line(45, H - y + 8, 53, H - y); c.setLineWidth(1)
        T(62, y, l, 8)
    c.showPage(); c.save(); return path

SETUP = """() => { const A = __app, P = A.S.D.parcels, two = P.find(p => p.sales.some(s => s.pk && s.pk.n === 2 && s.pk.touch !== false && s.ok && /^P\\d{5,6}$/.test(p.id) && s.pk.ids.every(i => /^P\\d{5,6}$/.test(i)))), s = two.sales.find(s => s.pk && s.pk.n === 2);
  const home = P.find(p => p.use === 'Single family' && p.av > 3e5 && p.av < 9e5 && p.bv > 0 && p.sf > 900 && !p.sales.length && /^\\d/.test(p.addr)), bare = P.find(p => p.use === 'Single family' && !p.sales.length && p.sf > 900 && p.nb === home.nb && p.id !== home.id);
  return {two: s.pk.ids, twoP: s.price, twoT: new Date(s.t).toISOString().slice(0, 10), twoA: A.S.D.parcels.find(p => p.id === s.pk.ids[0]).addr, home: {id: home.id, addr: home.addr, av: home.av, bv: home.bv}, bare: {id: bare.id, sf: bare.sf}}; }"""

def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{srv.server_port}/index.html"
    made = json.dumps({"features": rows()}); path = os.environ.get("CHROME")
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch(**({"executable_path": path} if path else {})); g = b.new_context(viewport={"width": 1400, "height": 950}).new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e)[:300])); g.set_default_timeout(120000)
        def net(r):
            u = r.request.url
            if u.startswith("http://127.0.0.1"): r.continue_()
            elif "SalePrice" in u: r.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=made)
            else: r.abort()
        g.route(re.compile(r"^https?://"), net); g.goto(url); g.wait_for_function("() => window.__app && __app.S.D.parcels.length > 5000 && __app.LK().pacs > 0"); E = g.evaluate; F = E(SETUP); home = F["home"]

        print("\nThe list, the scores, and the colors")
        r = E("() => { __app.pick('P59589'); return __app.chosen().filter(r => !r.own).map(r => r.score); }"); ok("sales run from the most similar down", len(r) > 1 and r == sorted(r, reverse=True))
        t = g.inner_text("#list"); ok("every row shows its score", len(re.findall(r"\b\d\d (?:Very similar|Similar|Somewhat similar)", t)) >= len(r), t[:0]); ok("the legend says what each score means", "85 to 100" in t and "72 to 84" in t and "Under 60" in t)
        ok("desirability has a color and words", E("() => [...document.querySelectorAll('#list .card .sk-way')].every(x => /dz[123]/.test(x.className) && /desirable/.test(x.textContent))"))
        E("() => __app.pkStart()"); r = E("() => __app.pk().comps.map(e => e.snap.sale.price)"); ok("the packet runs by sale price", len(r) > 1 and r == sorted(r, reverse=True), str(r)); E("() => { document.querySelector('[data-p=close]').click(); __app.pkForget(); }")

        print("\nPresets")
        far = "() => __app.chosen().filter(r => !r.own).map(r => ({d: Math.hypot(r.c.x - __app.S.subj.x, r.c.y - __app.S.subj.y) / 5280, k: __app.waterKind(r.c), nb: r.c.nb === __app.S.subj.nb, n: r.c.nb}))"
        E("() => __app.applyPreset('tight')"); r = E(far); ok("tight match stays within 3 miles, on the same kind of water", all((x["d"] <= 3 or x["nb"]) and x["k"] == "salt" for x in r), str(len(r)))
        E("() => __app.applyPreset('nbhd')"); ok("same neighborhood stays in it", all(x["nb"] for x in E(far)))
        E("() => __app.applyPreset('water')"); r = E(far); ok("waterfront finds only the same kind of water", len(r) >= 3 and all(x["k"] == "salt" for x in r), str(len(r)))
        E("id => { __app.applyPreset('std'); __app.pick(id); }", home["id"]); ok("the waterfront preset is offered only on the water", "water" not in E("() => Object.keys(__app.presets())"))

        print("\nFilters")
        E("() => __app.openFil()"); g.click(".ms[data-k=nb] summary"); g.click("[data-ng='0']"); g.click(".ms[data-k=use] summary"); g.check(".ms[data-k=use] input[value='Single family']"); g.check(".ms[data-k=use] input[value='Condo']"); g.click("#dlg [data-d=ok]")
        r = E("() => ({F: __app.S.F, c: [...new Set(__app.S.D.parcels.filter(p => p.sale && __app.passF(p)).map(p => p.nbc))].sort(), u: [...new Set(__app.S.D.parcels.filter(p => p.sale && __app.passF(p)).map(p => p.use))].sort()})")
        ok("two neighborhoods in two school districts at once", r["c"] == ["20BALGER", "20SWHWY9"], str(r["c"])); ok("two property types at once", set(r["u"]) <= {"Single family", "Condo"} and r["u"], str(r["u"]))
        E("() => __app.openFil()"); ok("the choices are still checked when it opens again", E("() => document.querySelectorAll('.ms[data-k=nb] .msl input:checked').length") == 2); g.click("#dlg [data-d=clr]")
        r = E("() => { const P = __app.S.D.parcels, a = P.find(p => p.nbc === '20BALGER' && p.sf), b = P.find(p => p.nbc === '20SWHWY9' && p.sf), c = P.find(p => p.nbc === '20SWCLRLK' && p.sf), G = __app.S.cfg.nbg; return [__app.sameArea(a, b, G), __app.sameArea(a, c, G)]; }"); ok("a saved group counts as one area in the score", r == [True, False], str(r))

        print("\nKinds of sale")
        r = E("""() => { const A = __app, S = A.S, o = {}; for (const [k, f] of [['estate', 'kEst'], ['open', 'kOpen'], ['timber', 'kTim'], ['imp', 'kImp'], ['reason', 'kRsn'], ['ratio', 'kRat'], ['plot', 'kPlo']]) { const P = S.D.parcels.filter(p => p.sale && !p.sale.pk && A.KINDOF(p) === k); o[k] = {n: P.length}; const c = P.find(p => !p.sale.part && !p.sale.dup && p.sale.price > 1000); if (!c) continue; const L = {...S.cfg.limits}; o[k].start = !!L[f]; L[f] = false; o[k].off = A.alsoOK(c, L); L[f] = true; o[k].on = A.alsoOK(c, L); o[k].say = A.notMkt(c.sale, c); } return o; }""")
        for k, w, s in (("estate", "Estate sale", True), ("open", "Current use sale", True), ("timber", "Timber land sale", True), ("imp", "Home was improved after the sale", False), ("reason", "Sale coded other, with reason", False), ("ratio", "Ratio under 25 or over 175 percent", False), ("plot", "Plottage or partial interest sale", False)): ok(f"{k} sales can be let in, are labeled, and start {'on' if s else 'off'}", r[k]["n"] and r[k]["start"] is s and r[k]["off"] is False and r[k]["on"] is True and r[k]["say"] == w, str(r[k]))

        print("\nThe water")
        W = """([a, b]) => { const A = __app, P = A.S.D.parcels, f = k => P.find(p => p.wf === 1 && (A.waterBody(p) || [])[0] === k); const s = f(a), c = f(b); return s && c ? [A.waterFits(s, c, false), A.waterFits(s, c, true)] : null; }"""
        for a, b, w in (("fid", "swin", [False, True]), ("fid", "samish", [False, True]), ("sky", "fid", [False, True]), ("fid", "sky", [False, False]), ("gue", "fid", [False, False]), ("isl", "gue", [False, True]), ("isl", "fid", [False, False]), ("camp", "big", [False, True]), ("camp", "fid", [False, True]), ("camp", "fidl", [False, False]), ("big", "clear", [False, True]), ("cav", "big", [False, False]), ("river", "big", [False, False]), ("big", "fid", [False, False])):
            r = E(W, [a, b]); ok(f"{a} with {b}: {'only when short' if w[1] else 'never'}", r == w, str(r))
        r = E("""() => { const A = __app, P = A.S.D.parcels.filter(p => p.wf === 1 && p.sf > 0 && p.use === 'Single family' && A.waterBody(p)), bad = []; let n = 0, full = 0, wide = 0; for (let i = 0; i < P.length; i += 12) { A.pick(P[i].id, false); const s = A.S.subj, C = A.chosen().filter(r => !r.own); n++; full += C.length >= 4; if (A.S.rx && A.S.rx.wat) wide++; for (const r of C) if (!A.waterFits(s, r.c, true)) bad.push(P[i].id + ' ' + r.c.id); } return {n, full, wide, bad}; }"""); ok("no waterfront list mixes water the office keeps apart", not r["bad"], str(r)); A_only = r

        print("\nA sale entered by hand")
        r = E("""([id, b]) => { const A = __app; A.pick(id); A.handSet(b, {d: '2026-02-03', price: 512345, kd: 'estate', note: 'Made up'}); const p = A.S.D.parcels.find(x => x.id === b); A.S.sel.add(b); A.render(); const c = A.chosen().find(r => r.c.id === b); return {n: p.sales.length, price: c && c.c.sale.price, sf: c && c.c.sf, t: document.querySelector('#list').innerText}; }""", [home["id"], F["bare"]["id"]])
        ok("the price is ours and the facts are the record's", r["n"] == 1 and r["price"] == 512345 and r["sf"] == F["bare"]["sf"]); ok("the list says it was entered by the office", "entered by the office" in r["t"])
        E("() => __app.openCmp()"); ok("side by side says so too", "Estate sale, entered by the office" in g.inner_text("#dlg")); E("() => document.querySelector('#dlg').close()"); E("() => { __app.S.repHand = false; }"); ok("and the report", "entered by the office" in E("() => __app.repOut()"))
        E("() => __app.pkStart()"); f = g.frame_locator("#pkp iframe"); g.wait_for_timeout(900); ok("and the packet's grid", "entered by the office" in f.locator("table.gr").first.inner_text()); E("() => { document.querySelector('[data-p=close]').click(); __app.pkForget(); }"); E("b => __app.handSet(b, null)", F["bare"]["id"]); ok("it can be taken back out", E("b => __app.S.D.parcels.find(x => x.id === b).sales.length", F["bare"]["id"]) == 0)

        print("\nOther structures")
        head = "ParcelNumber|ImprvID|Description|BuildingStyle|Comment|TotLivingArea|SegmentID|imprv_det_type_cd|imprv_det_class_cd|condition_cd|calc_area|Plumbing|HeatingCooling|Fireplace|Bedrooms|Effective_Yr_Blt|Actual_Year_Built"
        seg = lambda i, k, q, a, y=1990: f"P12345|{1 if i < 6 else 2}|MADE UP|1||1500|{i}|{k}|{q}|G|{a}||||3|{y}|{y}"
        txt = "\n".join([head, seg(1, "MA", "MSA", 1500), seg(2, "AGAR", "MSA", 480), seg(3, "DECK", "MSA", 200), seg(4, "CP", "MSA", 60), seg(5, "BMF", "MSA", 700), seg(6, "CARP", "MSG", 420), seg(7, "GPB", "MSA", 1800), seg(8, "MSHD", "MSF", 960), seg(9, "ZZTOP", "MSA", 75), seg(10, "IMPSF", "*", 9000), seg(11, "HT", "MSG", 1), seg(12, "LOFT", "MSA", 400), seg(13, "MPS", "MSA", 120)])
        r = E("t => { const x = __app.readParts(t).M.get('P12345'), p = {ob: x.ob.join(';')}; return {L: __app.obOf(p).map(o => [o.n, o.sf, o.q]), t: __app.obText(p)}; }", txt)
        ok("a carport, a shed, and a pole building come through with size and quality", r["L"] == [["General purpose building", 1800, 3], ["Machine shed", 960, 2], ["Carport", 420, 4], ["Multi purpose shed", 120, 3], ["County code ZZTOP", 75, 3]], str(r["L"])); ok("living space, garage, deck, porch, basement, and paving do not, or what the office left out", len(r["L"]) == 5); ok("in words", r["t"].startswith("General purpose building, 1,800 sq ft, average quality; Machine shed"), r["t"])
        fin = "\n".join([head + "|InteriorFinish", *[seg(i, k, "MSA", a) + "|" + f for i, k, a, f in ((1, "MA", 1000, ""), (2, "GARFIN", 300, "REC ROOM"), (3, "LOFT", 200, "APARTMENT"), (4, "LOFT", 150, "REC ROOM"), (5, "C-S", 400, "APARTMENT"), (6, "C-S", 90, "MINIMAL"), (7, "DECK", 120, ""), (8, "CP", 60, ""))]])
        r = E("t => { const x = __app.readParts(t).M.get('P12345'); return [x.xf, x.ob.map(s => s.split(',').slice(0, 2).join(' ')), [...x.im.values()].reduce((n, m) => n + m.por, 0)]; }", fin)
        ok("finished garage area always counts as living area, a loft or a studio only when finished like an apartment", r[0] == 900 and r[1] == ["LOFT 150", "C-S 90"], str(r)); ok("a deck counts as a porch", r[2] == 180, str(r[2]))
        r = E("""() => { const A = __app, b = {sf: 1500, tsf: 1500, lot: 8000, use: "Single family", style: "2", hm: 1}, c = {...b, tsf: 1900, hm: 2}; return [A.lean(b, c).up, A.lean(b, {...c, xu: 1}).up, A.S.D.parcels.filter(p => p.xu > 0).length]; }"""); ok("a second unit that is already in the living area is not credited twice", "Has another home on it" in r[0] and "Has another home on it" not in r[1] and r[2] > 0, str(r))
        r = E("""() => { const s = __app.simStyle; return [s('1.5', '2'), s('2', 'SE'), s('SE', 'TL'), s('1.5', 'TL'), s('1', '2'), s('1', '1.5'), s('1', 'SE')].map(x => +x.toFixed(2)); }"""); ok("one and a half story, two story, split entry, and tri level are the same. One story is not", r == [1, 1, 1, 1, .55, .55, .55], str(r))
        r = E("""() => { const A = __app, b = {sf: 1500, tsf: 1500, lot: 8000}, w = (x, y) => A.lean({...b, style: x}, {...b, style: y}); return [w('2', '1').d, w('1', 'SE').d, w('2', '1').up, w('1.5', 'TL').d, w('SW', '1').t]; }"""); ok("one story is more desirable at the same size", r == [1, -1, ["One story"], 0, 0], str(r))
        r = E("""id => { const A = __app; A.pick(id); A.S.subj.ob = 'CARP,420,4,4,1990'; A.openCmp(); const t = document.querySelector('#cmp').innerText; document.querySelector('#dlg').close(); return t; }""", home["id"]); ok("the grid gets an Other structures row", "Other structures" in r and "Carport, 420 sq ft" in r)

        print("\nThe petition")
        d1 = dict(boe="26-901", parcel=home["id"], name="MADE UP HOLDINGS LLC", street="123 n example st", csz="seattle, WA 98101", agent="PAT SAMPLE, TAX APPEAL SERVICES", a=(1, home["av"] - 1, home["av"]), b=(1, round(home["av"] * .8) - 1, round(home["av"] * .8)), why=["the home is over assessed based on market evidence and comparable sales", "a detailed analysis supports a lower value , we disagree with the county"], addr=home["addr"], comps=[], later=True)
        d2 = {**d1, "boe": "26-902", "name": "Alex Made-Up", "agent": "Alex Made-Up", "why": ["The sales below support a lower value."], "later": False, "comps": [("/".join(i[1:] for i in F["two"]), F["twoA"], "1.2 ac", format(F["twoP"], ","), "/".join(str(int(x)) for x in (F["twoT"][5:7], F["twoT"][8:10], F["twoT"][:4])))]}
        A_, B_ = petition(tmp + "/26-901 made up.pdf", d1), petition(tmp + "/26-902 made up.pdf", d2)
        g.evaluate("() => { __app.useCfg({...__app.HOUSE(), adv: {floor: 85, over: 105}}, 'std'); __app.HOUSE().adv = {floor: 85, over: 105}; __app.openBatch(); }")   # made up lines, not the office's
        with g.expect_file_chooser() as fc: g.click("#bw [data-b=add]")
        fc.value.set_files([A_, B_]); g.wait_for_function("() => __app.BATCH().length === 2 && !document.querySelector('#bws').textContent.startsWith('Appeal')")
        L = E("() => __app.BATCH()"); x, y = L; ok("two appeals are on the list, each with its home", x["parcel"] == home["id"] and y["parcel"] == home["id"], str([x["parcel"], y["parcel"]])); ok("each has a suggested outcome", all(e["out"]["do"] in ("respond", "judge", "offer") for e in L), str([(e["out"]["do"], round(e["out"]["r"] or 0)) for e in L]))
        ok("a promise of evidence with none attached is seen", x["g"]["later"] == "box" and x["g"]["claim"] and x["out"]["later"], str([x["g"]["later"], x["g"]["claim"]])); ok("a complete petition is not called that", not y["g"]["later"], y["g"]["later"])
        ok("a sale written 12345/23456 is read as both parcels", [y["g"]["comps"][0]["parcel"]] + y["g"]["comps"][0]["also"].split(", ") == F["two"] if y["g"]["comps"] else False, str([(c["parcel"], c["also"]) for c in y["g"]["comps"]]))
        r = E("L => L.map(s => __app.pids_(s))", [f"{F['two'][0][1:]}/{F['two'][1][1:]}", f"{F['two'][0]} & {F['two'][1]}", F["two"][0][1:] + "1" + F["two"][1][1:], "P12345"]); ok("the other ways to write it too", r[:3] == [F["two"]] * 3 and r[3] == ["P12345"], str(r))
        g.click("#bwl [data-b=open][data-i='0']"); g.wait_for_timeout(1500); K = E("() => __app.pk()")
        ok("capitals are put right", K["name"] == "Made Up Holdings LLC" and K["mail"].startswith("123 N Example St\nSeattle, WA 98101"), repr([K["name"], K["mail"]])); ok("so are the reasons, with the same words", K["pet"]["reason"].startswith("The home is over assessed based on market evidence") and K["pet"]["reason"].endswith("county.") and "value, we" in K["pet"]["reason"], K["pet"]["reason"])
        ok("the agent is on the C/O line", K["care"] == "Pat Sample, Tax Appeal Services", K["care"]); ok("the values came from our records", K["roll"]["tot"] == home["av"] and K["roll"]["imp"] == home["bv"] and K["roll"]["land"] == home["av"] - home["bv"], str(K["roll"]))
        g.click("#pks_who") if not E("() => document.querySelector('.pkrow[data-o=who]').open") else None; g.wait_for_timeout(300); t = g.inner_text("#pkl"); ok("staff are told a packet can go ahead", "evidence is coming" in t and "can go ahead" in t); ok("the short notice is not offered", "Oral testimony only notice" not in t)
        g.click("[data-p=show][data-v=paper]"); g.wait_for_timeout(900); f = g.frame_locator("#pkp iframe"); t = f.locator("body").inner_text(); ok("every address prints C/O the agent", "C/O Pat Sample, Tax Appeal Services" in t); ok("the response says what was promised and what came", "checked the box saying more evidence would be submitted" in t and "WAC 458-14-066" in t)
        f.locator("[data-go=boe]").first.click(); g.wait_for_timeout(200); ok("pressing the preview goes to its box", E("() => document.activeElement.dataset.f") == "boe"); f.locator("[data-go=conTx]").first.click(); g.wait_for_timeout(200); ok("even when that section was closed", E("() => document.activeElement.dataset.f") == "conTx")
        g.click("[data-p=bnext]"); g.wait_for_timeout(1500); K = E("() => __app.pk()"); ok("next goes to the other appeal", K["boe"] == "26-902" and K["care"] == "", K["boe"] + K["care"]); ok("the two parcel sale found its record", E("() => !!__app.psFind(__app.pk().psales[0]).s"))
        g.click("[data-p=batch]"); g.wait_for_timeout(300); r = E("() => __app.BATCH().map(e => !!e.pk)"); ok("both packets are kept with the list", r == [True, True], str(r)); g.click("#bwl [data-b=open][data-i='0']"); g.wait_for_timeout(900); ok("going back finds the first one as it was left", E("() => __app.pk().boe") == "26-901")
        r = E("""() => { const o = __app.outcome, T = {floor: 85, over: 105}, g = (V, x = {}) => o({V, A: 1, est: {v: 100, lo: 100, hi: 100, n: 9}, T, ...x}).do; return [g(85), g(86), g(105), g(106), g(90, {later: true}), g(120, {later: true}), g(120, {M: 200}), g(110, {chk: ['an appraisal']}), g(110, {soft: ['the condition']}), g(80, {soft: ['the condition']}), g(100, {est: {v: 100, lo: 80, hi: 130, n: 9}}), o({V: 5, A: 1, est: null, T}).do, o({V: 100, A: 100, est: {v: 90}, T}).do]; }"""); ok("the three outcomes fall where the lines say", r == ["respond", "judge", "judge", "offer", "respond", "judge", "respond", "judge", "judge", "respond", "judge", "judge", "none"], str(r))
        ok("the page ran with no errors", not er, "; ".join(er)[:300]); g.context.browser.close()
    srv.shutdown(); print(f"\n{len(bad)} failed" if bad else "\nAll passed"); sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
