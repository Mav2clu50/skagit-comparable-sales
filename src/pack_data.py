"""Packs a county's data files for the page, so everyone who opens it gets the new data.

    python3 src/pack_data.py --date 2026-12-11 "Assessor Data.zip" Improvements.zip Land.zip Sales.zip Parcels.zip ParcelNumbers.zip
    python3 src/build.py

Give it the same files you would pick under Load county data. It opens the page in a hidden Chrome,
has the page read the files the way it always does, and writes the result to src/homes.gz.
build.py then puts that inside index.html. Nothing is sent anywhere.

Needs Python 3 with Playwright, and Google Chrome or Playwright's own Chromium:
    pip install playwright
    playwright install chromium

--date is the day the county made the files. The page shows it to visitors.
Owner, seller, and buyer names and exemption columns are never read. Look at the report it prints before you build.
"""
import argparse, base64, datetime, gzip, os, re, sys

here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
a = argparse.ArgumentParser(description="Packs a county's data files for the page.")
a.add_argument("files", nargs="+"); a.add_argument("--date", required=True, help="day the county made the files, like 2026-12-11")
o = a.parse_args()
try:
    day = datetime.date.fromisoformat(o.date)
except ValueError:
    sys.exit("Write the date like 2026-12-11.")
gone = [f for f in o.files if not os.path.isfile(f)]
if gone:
    sys.exit("Not found: " + ", ".join(gone))
from playwright.sync_api import sync_playwright

PACK = """() => { const A = __app.assemble(), P = A.ps, odd = P.filter(p => !/^P[1-9]\\d{0,14}$/.test(p.id)).map(p => p.id);
  const c = f => P.filter(f).length, S = P.flatMap(p => p.sales), R = { homes: c(p => p.sf > 0), addr: c(p => p.addr !== "No street address"), map: c(p => p.x !== null && p.x !== undefined),
    nb: c(p => p.nb), q: c(p => p.q), cd: c(p => p.cd), style: c(p => p.style), yb: c(p => p.yb), av: c(p => p.av), sales: S.length, ok: S.filter(s => s.ok).length, st: A.st };
  if (odd.length) return { n: P.length, odd: odd.length, ex: odd.slice(0, 5), R };
  const u = __app.packHomes(P, "%s").o; let s = ""; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
  return { n: P.length, odd: 0, R, d: btoa(s) }; }""" % f"{day:%B} {day.day}, {day.year}"

with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:
        b = p.chromium.launch(channel="chrome")
    g = b.new_page(); g.set_default_timeout(600000)
    g.route(re.compile(r"^https?://"), lambda r: r.abort())
    g.goto("file://" + os.path.join(root, "index.html")); g.wait_for_function("() => window.__app && !document.getElementById('dat').textContent")
    g.evaluate("() => __app.openData()"); g.set_input_files("#file", o.files)
    g.wait_for_function("""() => { const t = document.getElementById("fst").innerText.trim(), l = t.split("\\n").pop(), k = window.__was;
      if (t !== k || !t || /^Reading/.test(l)) { window.__was = t; window.__at = Date.now(); return false; } return Date.now() - window.__at > 3000; }""", polling=250)
    print(g.inner_text("#fst"))
    if g.evaluate("""() => document.querySelector('#dlg [data-d="go"]').disabled"""):
        sys.exit("\nThe page could not use these files. The last line above says why.")
    r = g.evaluate(PACK); b.close()

names = dict(homes="have living area", addr="have an address", map="are on the map", nb="have a neighborhood", q="have a quality", cd="have a condition", style="have a building style", yb="have a year built", av="have a value")
print(f"\n{r['n']:,} properties"); [print(f"  {r['R'][k]:>8,}  {v}") for k, v in names.items()]
print(f"{r['R']['sales']:,} sales, {r['R']['ok']:,} on a deed or sales code that counts")
if r["R"].get("st"): print(f"  sales file: {r['R']['st']['typed']:,} matched to the office's type, {r['R']['st']['added']:,} added that a later transfer had replaced, {r['R']['st']['part']:,} left out because a parcel in them is not on file")
if r["odd"]:
    sys.exit(f"\nNot packed. {r['odd']:,} parcel numbers are not plain numbers of 15 digits or fewer, for example {', '.join(r['ex'])}. The packing keeps numbers only. See ADOPTING.md, Parcel numbers.")
out = os.path.join(here, "homes.gz")
open(out, "wb").write(gzip.compress(base64.b64decode(r["d"]), 9, mtime=0))
print(f"\nWrote {out}. Now run: python3 src/build.py")
