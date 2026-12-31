"""A batch of made up appeals from one neighborhood: packets ready ahead of time, hearing details set once, and an answer carried to the other appeals with the same sale.

    python3 tests/check_batch.py

Every name, petition, and answer is made up. Parcel numbers of real homes are used only so the page can find them. Needs reportlab and Google Chrome.
"""
import http.server, json, os, re, sys, tempfile, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_feedback import Q, petition
SHOTS = os.environ.get("SHOTS"); bad = []
def ok(n, v, note=""): print(("ok    " if v else "FAIL  ") + n + (f"  {note}" if note and not v else "")); v or bad.append(n)
TEXT = "() => { const f = document.createElement('iframe'); f.style.cssText = 'position:fixed;left:-9999px;width:816px;height:1056px'; document.body.append(f); __app.pkPages(f.contentDocument, false); const t = f.contentDocument.body.innerText; f.remove(); return t; }"
PICK = """() => { const P = __app.S.D.parcels, B = {}; for (const p of P) if (p.use === 'Single family' && p.av > 3e5 && p.bv > 0 && p.sf > 900 && p.nb && !p.sales.length && /^\\d+ [A-Z]/i.test(p.addr) && /^P\\d{5,6}$/.test(p.id)) (B[p.nb] = B[p.nb] || []).push(p);
 const N = Object.values(B).filter(l => l.length > 30).sort((a, b) => b.length - a.length), w = p => ({id: p.id, addr: p.addr, av: p.av, nb: p.nb}), none = P.find(p => p.use === 'Single family' && !p.sales.length && p.nb === N[0][0].nb && p.sf > 900 && p.id !== N[0][0].id && !N[0].slice(0, 9).includes(p) && /^\\d+ [A-Z]/i.test(p.addr)), sold = P.find(p => p.use === 'Single family' && p.nb === N[0][0].nb && p.sales[0] && p.sales[0].ok && !p.sales[0].pk && p.sales[0].t > Date.UTC(2025, 5, 1) && /^\\d+ [A-Z]/i.test(p.addr));
 return {a: [0, 3, 6, 8].map(i => w(N[0][i])), z: w(N[1][2]), none: w(none), sold: {...w(sold), price: sold.sales[0].price, d: new Date(sold.sales[0].t).toLocaleDateString('en-US', {timeZone: 'UTC'})}}; }"""
if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{srv.server_port}/index.html"
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch(**({"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {})); g = b.new_context(viewport={"width": 1600, "height": 900}).new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e)[:300])); g.set_default_timeout(120000); E = g.evaluate
        g.route(re.compile(r"^https?://(?!127\.0\.0\.1)"), lambda r: r.abort())
        def load(): g.goto(url); g.wait_for_function("() => window.__app && __app.S.D.parcels.length > 5000"); g.wait_for_timeout(400)
        def shot(n): SHOTS and g.screenshot(path=os.path.join(SHOTS, n + ".png"))
        load(); H = E(PICK); no, so = H["none"], H["sold"]
        gone = [no["id"], no["addr"], "0.20 ac", "512,000", "04/09/2026"]; sale = [so["id"], so["addr"], "0.20 ac", format(so["price"], ","), so["d"]]
        def one(n, h, comps): return petition(f"{tmp}/26-{n} made up.pdf", dict(boe=f"26-{n}", parcel=h["id"], name=f"Made Up Owner {n}", street="100 Example St", csz="Mount Vernon, WA 98273", agent=f"Made Up Owner {n}", a=(1, h["av"] - 1, h["av"]), b=(1, round(h["av"] * .8) - 1, round(h["av"] * .8)), why=["The sales below support a lower value."], addr=h["addr"], comps=comps, later=False))
        F = [one(901, H["a"][0], [gone, sale]), one(902, H["a"][1], [sale, gone]), one(903, H["a"][2], [gone]), one(904, H["z"], [gone]), one(905, H["a"][3], [])]
        E("() => __app.pick('" + so["id"] + "')"); home = E("() => [__app.S.base, document.querySelector('#q').value, [...__app.S.sel].join()]")
        def add(files):
            n = E("() => __app.BATCH().length")
            with g.expect_file_chooser() as fc: g.click("#bw [data-b=add]")
            fc.value.set_files(files); g.wait_for_function("n => __app.BATCH().length === n && !document.querySelector('#bw [data-b=add]').disabled", arg=n + len(files))

        print("Ready ahead of time"); E("() => __app.openBatch()"); add(F[:4]); shot("b1_list"); L = E("() => __app.BATCH()")
        ok("every appeal has its packet before anyone opens it", all(e["pk"] and e["auto"] for e in L)); ok("reading them leaves the page as it was", E("() => [__app.S.base, document.querySelector('#q').value, [...__app.S.sel].join()]") == home and E("() => __app.pk()") is None)
        t = g.inner_text("#bwl"); ok("the list says what is left on each", len(re.findall(r"\d+ left", t)) == 4 and "Read the petition" in t); hd = [x.inner_text() for x in g.query_selector_all(".nbh b")]; ok("it is grouped by neighborhood", sorted(hd) == sorted([H["a"][0]["nb"], H["z"]["nb"]]), str(hd))
        i = E("() => __app.BATCH().findIndex(e => e.pk.boe === '26-901')"); K0 = L[i]["pk"]; need = L[i]["need"]["n"]; g.click(f"#bwl [data-b=open][data-i='{i}']"); g.wait_for_timeout(1200); ok("the count on the list is the count in the packet", g.inner_text("#pkneed .sk-bar span").upper() == f"NEEDS YOU: {need}" or need > 0 and E("() => __app.needOf().n") == need, f"{need} {g.inner_text('#pkneed .sk-bar span')}")
        ready = E(TEXT); ok("the packet that opens is the one that was made", E("() => __app.pk().comps.map(e => e.k)") == [e["k"] for e in K0["comps"]])
        E("() => { const A = __app, e = A.BATCH().find(x => x.pk.boe === '26-901'); A.pkForget(); window.KEEP = [e.pk, e.auto]; e.pk = null; e.auto = 0; A.batchOpen(A.BATCH().indexOf(e)); }"); g.wait_for_timeout(900); ok("and prints the same words as one made on opening it", E(TEXT) == ready)

        print("\nHearing details once"); g.click("#pkw [data-p=batch]"); g.wait_for_timeout(500); nb = H["a"][0]["nb"]; g.click(f'.nbh [data-nb="{nb}"]'); g.fill("#bh_hearDate", "2027-03-04"); g.fill("#bh_date", "2027-01-15"); g.fill("#bh_signer", "Made Up Signer"); shot("b2_hearing"); ok("it shows the last day to send them", "Send it by" in g.inner_text("#bh_by")); g.click("#dlg [data-d=y]")
        K = {e["pk"]["boe"]: e["pk"] for e in E("() => __app.BATCH()")}; got = lambda n: (K[n]["hearDate"], K[n]["date"], K[n]["off"]["signer"])
        ok("every packet in the neighborhood has them", all(got(n) == ("2027-03-04", "2027-01-15", "Made Up Signer") for n in ("26-901", "26-902", "26-903"))); ok("the other neighborhood does not", K["26-904"]["hearDate"] == "")
        add(F[4:]); K = {e["pk"]["boe"]: e["pk"] for e in E("() => __app.BATCH()")}; ok("an appeal added later gets them too", got("26-905") == ("2027-03-04", "2027-01-15", "Made Up Signer")); ok("the heading shows the hearing", "Hearing March 4, 2027" in g.inner_text("#bwl"))
        E("() => { __app.BATCH().find(e => e.pk.boe === '26-903').pk.hearDate = '2027-04-01'; }"); g.click(f'.nbh [data-nb="{nb}"]'); g.fill("#bh_hearDate", "2027-03-05"); ok("a packet with another hearing date is pointed out", "already has another hearing date" in g.inner_text("#bh_dif")); g.click("#dlg [data-d=y]"); r = E("() => Object.fromEntries(__app.BATCH().map(e => [e.pk.boe, e.pk.hearDate]))"); ok("and kept unless they say so", r["26-903"] == "2027-04-01" and r["26-901"] == r["26-902"] == "2027-03-05", str(r))
        g.click("#toast button"); g.wait_for_timeout(200); ok("undo puts the dates back", E("() => __app.BATCH().find(e => e.pk.boe === '26-901').pk.hearDate") == "2027-03-04")

        print("\nAn answer about the same sale"); at = lambda n: E("n => __app.BATCH().findIndex(e => e.pk.boe === n)", n); opn = lambda n: (g.click(f"#bwl [data-b=open][data-i='{at(n)}']"), g.wait_for_timeout(1000))
        opn("26-901"); qi = E("id => __app.pk().psales.findIndex(q => q.parcel === id)", no["id"]); si = 1 - qi; auto = E("i => __app.psResp(__app.pk().psales[i])", qi); ok("the draft leaves a blank for this one", "[" in auto, auto); g.evaluate("() => __app.pkGo('petTx')"); g.fill(f'[data-f="psales.{qi}.resp"]', re.sub(r"\[[^\]]*\]", "The listing was withdrawn, so there is no price to weigh.", auto)); g.fill(f'[data-f="psales.{si}.resp"]', "Made up answer that compares this sale with the home."); g.wait_for_timeout(700)
        g.click("#pkw [data-p=batch]"); g.wait_for_timeout(500); shot("b3_carried"); Z = {e["pk"]["boe"]: e for e in E("() => __app.BATCH()")}; q = lambda n, i_: next(x for x in Z[n]["pk"]["psales"] if x["parcel"] == i_)
        ok("the answer went to every other appeal with that sale", all("The listing was withdrawn" in (q(n, no["id"])["resp"] or "") and q(n, no["id"])["from"]["b"] == "26-901" for n in ("26-902", "26-903", "26-904"))); ok("the one that compares homes did not", q("26-902", so["id"])["resp"] is None); ok("each one waits to be checked", all("check 1 carried answer" in Z[n]["need"]["t"] for n in ("26-902", "26-903", "26-904")))
        opn("26-902"); v = g.query_selector('#pkneed [data-v^="psfit"]') or g.query_selector('[data-v^="psfit"]'); [d.click() for d in g.query_selector_all('#pkneed [data-o=needs]:not([open])>summary')]; g.click('[data-v^="psfit"]'); g.wait_for_timeout(400); shot("b4_check"); ok("its line in the packet lands on It fits", E("() => document.activeElement.dataset.p") == "psfit"); ok("the packet is a draft until then", "DRAFT" in E(TEXT))
        ok("the other answer is offered, not used", "answered this same sale" in g.inner_text("#pkl")); g.keyboard.press("Enter"); g.wait_for_timeout(400); ok("one press clears it", not g.query_selector("[data-p=psfit]") and not E("() => __app.pk().psales.some(q => q.from)"))
        g.click("[data-p=pscopy]"); g.wait_for_timeout(400); ok("using the offered answer still asks for a check", bool(g.query_selector("[data-p=psfit]"))); si2 = E("id => __app.pk().psales.findIndex(q => q.parcel === id)", so["id"]); g.fill(f'[data-f="psales.{si2}.resp"]', "Made up answer for this home."); g.wait_for_timeout(400); ok("changing the words counts as checking them", not g.query_selector("[data-p=psfit]"))
        g.click("[data-p=bnext]"); g.wait_for_timeout(1200); ok("next goes down the list as it is shown", E("() => __app.pk().boe") not in ("26-902",)); g.click("#pkw [data-p=batch]"); g.wait_for_timeout(500)
        opn("26-901"); g.evaluate("() => __app.pkGo('petTx')"); g.fill(f'[data-f="psales.{qi}.resp"]', re.sub(r"\[[^\]]*\]", "Changed words.", auto)); g.wait_for_timeout(700); g.click("#pkw [data-p=batch]"); g.wait_for_timeout(500); Z = {e["pk"]["boe"]: e for e in E("() => __app.BATCH()")}; ok("a change reaches the ones not checked yet, and leaves the checked one alone", "Changed words." in q("26-903", no["id"])["resp"] and "withdrawn" in q("26-902", no["id"])["resp"])
        r = E("() => { const c = __app.carryText; return [c('We found it. [Say how]', 'We found it. Far away.', 'Sold for $5. [Say how]'), c('A [x y z] B', 'something else', 'C [x y z] D'), c('No blank.', 'Mine.', 'No blank.')]; }"); ok("only the blank is carried when the drafts differ, and nothing when it cannot tell", r == ["Sold for $5. Far away.", None, None], str(r))

        print("\nComing back"); g.wait_for_timeout(700); load(); E("() => __app.openBatch()"); g.wait_for_timeout(600); shot("b5_back"); Y = {e["pk"]["boe"]: e for e in E("() => __app.BATCH()")}; ok("it is all there after a refresh", len(Y) == 5 and q("26-903", no["id"])["resp"] == Y["26-903"]["pk"]["psales"][0]["resp"] and Y["26-901"]["pk"]["hearDate"] == "2027-03-04"); ok("nothing runs off the side", E("() => { const e = document.getElementById('bwl'); return e.scrollWidth <= e.clientWidth + 1; }")); ok("no page errors", not er, str(er)); b.close()
    print("problems", len(bad)); assert not bad
