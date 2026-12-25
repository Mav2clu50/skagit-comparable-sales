"""Checks the land side of the page against the office's reval library and the county's own files, worked out a second time in Python.

    python3 tests/check_land.py "path to/skagit-reval-library.json" "folder with Land.txt and AssessorData.txt"

It checks that the assessed value and the home site value are the county's, untouched, that the steps shown reach the recorded value,
that each land table, view level, bank, and cycle is the library's, and that no draft year is in the page. Neither file goes in the repository.
"""
import json, os, re, sys
from playwright.sync_api import sync_playwright
LIB = json.load(open(sys.argv[1], encoding="utf-8")); raw = sys.argv[2]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rows(f):
    h = None
    for l in open(os.path.join(raw, f), encoding="cp1252"):
        r = l.rstrip("\r\n").split("|")
        if h is None: h = r
        elif len(r) >= 13: yield dict(zip(h, r))
num = lambda v: float(v or 0)
A = {r["Parcel Number"]: r for r in rows("AssessorData.txt") if r["Tax Year"] == "2026"}; L = {}
for r in rows("Land.txt"): L.setdefault(r["ParcelNumber"], []).append(r)
AL = LIB["neighborhood_aliases"]; N = {}; P = {}
for m in LIB["modifiers"]:
    if m["year"] == 2026:
        n = AL.get(m["neighborhood"], m["neighborhood"])
        if m["level"] == "neighborhood": N[n] = m
        for q in m["plats"] or []: P[n, q] = m["land"]
T = {}
for t in LIB["land_tables"]:
    if t["status"] == "latest" and not t["retired"]: T.setdefault(str(t["code"]), t)
VL = {"none": 0, "view": 9, "marine": 9, "fair": 1, "average": 2, "good": 3, "very good": 4, "excellent": 5, "prime": 6}; BK = {"no": 1, "low": 2, "medium": 3, "high": 4}
with sync_playwright() as p:
    g = p.chromium.launch(**({"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {})).new_page(); g.set_default_timeout(200000); g.route(re.compile("^https?:"), lambda r: r.abort())
    g.goto("file://" + os.path.join(ROOT, "index.html")); g.wait_for_function("()=>window.__app&&__app.S.D.parcels.length>5000")
    H = g.evaluate("()=>__app.S.D.parcels.map(p=>({id:p.id,av:p.av,bv:p.bv,lb:p.lb,lf:p.lf,lh:p.lh,ls:p.ls,lu:p.lu,sub:p.sub,sm:p.sm,vg:p.vg,bk:p.bk,cy:p.cy,nbc:p.nbc,pl:p.pl,sf:p.sf}))"); src = g.content()
bad = {k: [] for k in ("assessed value", "building value", "home site value", "compared on something else", "steps do not reach it", "table", "view", "bank", "cycle")}; steps = 0
for h in H:
    a = A[h["id"]]; i = h["id"]
    if num(a["Total Market Value"]) != (h["av"] or 0): bad["assessed value"].append(i)
    if num(a["Building Value"]) != (h["bv"] or 0): bad["building value"].append(i)
    if h["lh"] and not any(int(num(r["market_value"]) + .5) == h["lh"] and int(num(r["mkt_unit_price"]) + .5) == h["lb"] for r in L[i]): bad["home site value"].append(i)
    if h["ls"] and h["ls"] != h["lh"]: bad["compared on something else"].append(i)
    if h["lu"] is not None:
        steps += 1; v = (h["lb"] * (h["lf"] or 1) + h["lu"]) * N[h["nbc"]]["land"] / 100 * P.get((h["nbc"], h["pl"]), 100) / 100
        if abs(v - h["lh"]) > max(100, h["lh"] * .0006): bad["steps do not reach it"].append(i)
    if h["nbc"] in N and h["cy"] != int(N[h["nbc"]]["cycle"] or 0): bad["cycle"].append(i)
    if h["sub"] and h["sm"]:
        t = T.get(h["sub"])
        if not t: bad["table"].append(i); continue
        w = VL.get(t["view_level"])
        if h["vg"] != (9 if w and h["sm"] == 3 else w): bad["view"].append(i)
        if h["bk"] != (BK.get(t["bank"]) if h["sm"] != 3 else None): bad["bank"].append(i)
print(f"{len(H):,} parcels. Steps shown and rechecked on {steps:,}."); [print("ok  " if not v else "FAIL", k, v[:5] or "", len(v) or "") for k, v in bad.items()]
code = src[:src.index('id="dat"')] + src[src.index("</script>", src.index('id="dat"')):]; print("ok  " if not re.search(r"LYR=2027|\"[LAF]\",\d,2027", code) else "FAIL", "no draft year")
assert not any(bad.values())
