"""Writes src/landtables.js from the office's reval library: land tables, 2026 land modifiers, and which table each home site price goes with.

    python3 src/make_tables.py "path to/skagit-reval-library.json"

Only current rows are used. Draft tables, retired tables, study numbers, and source file names never go in.
The public download does not say which table a home is on, so the pairs below were worked out from the neighborhood, how the site
is priced, the plat, the order of the prices, and the number of parcels the office lists for each table. Each pair gets a level:

    1  the library's own amount for this year lands on that price
    2  worked out. The order and the counts support it, but the library has no amount that settles it
    3  not settled. The page says: Needs appraiser judgment

When the library changes, run this again and read what it prints. The year is YEAR below.
"""
import collections, json, os, re, sys
YEAR = 2026
here = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 2: sys.exit(__doc__)
LIB = json.load(open(sys.argv[1], encoding="utf-8")); AL = LIB["neighborhood_aliases"]; fix = lambda n: AL.get(n, n)

# ---- pairs. neighborhood|L or A: {home site price: table code}. "@plats" after the letter means only in those plats
old = open(os.path.join(here, "table_matches.json"), encoding="utf-8").read(); MAP = json.loads(old)
NOT_SETTLED = {tuple(x) for x in MAP.pop("not settled")}; VIEW_ONLY = MAP.pop("view, grade not settled")

rows = [t for t in LIB["land_tables"] if t["status"] in ("latest", "superseded by 2026") and not t["retired"]]
assert not any(t["status"] == "draft" or (t["year"] or 0) > YEAR for t in rows)
T = {}
for t in sorted(rows, key=lambda t: (t["status"] != "latest", -(t["year"] or 0))): T.setdefault(str(t["code"]), t)
prev = json.loads(re.sub(r",\s*\}", "}", re.search(r"const LTAB=(\{.*?\n\});", open(os.path.join(here, "landtables.js"), encoding="utf-8").read(), re.S)[1]))
num = lambda v: int(v) if v is not None and v == int(v) else v
ME = {"lot": "L", "acre": "A"}; BANK = {"no": 1, "low": 2, "medium": 3, "high": 4}; VIEW = {"none": 0, "view": 9, "marine": 9, "fair": 1, "average": 2, "good": 3, "very good": 4, "excellent": 5, "prime": 6}
TAB = {}
for c, t in T.items():
    p = prev.get(c); d = (p[1] if p and p[1] else t["description"] or "").strip()
    TAB[c] = [t["table"], d if d != t["table"] else "", ME.get(t["method"], "F"), t["cycle"], t["year"], VIEW.get(t["view_level"], None), BANK.get(t["bank"], 0), 1 if t["waterfront"] else 0]
gone = {str(t["code"]) for t in LIB["land_tables"] if t["retired"] and t["status"] == "latest"}
for c, p in prev.items():  # excess acreage and front foot tables, which the library keeps in lists of their own
    if c not in TAB and c not in gone: TAB[c] = p[:5] + (p[5:] or [None, 0, 0])

MOD = {}
for m in LIB["modifiers"]:
    if m["year"] != YEAR: continue
    o = MOD.setdefault(fix(m["neighborhood"]), [None, None, 0, {}, 0])
    if m["level"] == "neighborhood": o[0], o[1], o[2] = num(m["land"]), num(m["imps"]), int(m["cycle"] or 0)
    elif m["plats"]:
        for p in m["plats"]: o[3][p] = [num(m["land"]), num(m["imps"])]
    elif m["land"] != 100: o[4] = 1  # a plat has its own modifier, but the library does not say which plat number
MOD = {n: o for n, o in MOD.items() if o[0]}

H = {str(r["code"]): r for r in LIB["current_homesite_values"]["rows"]}
def fits(code, price):
    r = H.get(code)
    if not r: return None
    if r["base_only"]: return r["base_only"] == price
    return any(abs(round(price * f) + u - r["typical"]) < 1 for f in (1, .72, .75, .8, .85, .9, .95, 1.1, 1.15, 1.2) for u in (20000, 10000, 30000))
LEV = {}; n = collections.Counter()
for k, m in MAP.items():
    for p, c in m.items():
        assert c in TAB, (k, p, c); lv = 3 if (k, p) in NOT_SETTLED else 1 if fits(c, int(p)) else 2; LEV.setdefault(k, {})[p] = lv; n[lv] += 1
js = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)
out = f"""/* Made by src/make_tables.py from the office's reval library. Change the library or table_matches.json, not this file */
/* land year. The modifiers below belong to this year only and are never mixed with another year's tables */
const LYR={YEAR};
/* code: name, description, priced by (L lot, A acre, F front foot), cycle, year of the sheet, view level (0 none, 1 fair to 6 prime, 9 a view with no grade, null not said), bank (1 none, 2 low, 3 medium, 4 high), waterfront */
const LTAB={{
""" + ",\n".join(f'"{c}":{js(TAB[c])}' for c in sorted(TAB, key=lambda c: (TAB[c][3], TAB[c][0]))) + f"""
}};
/* neighborhood: land modifier, building modifier, cycle, plats with their own [land, building], 1 when a plat modifier has no plat number */
const LMOD={js(MOD)};
/* neighborhood|method: {{home site price now: table code}}. @ and plat numbers mean only in those plats */
const LTM={js(MAP)};
/* how sure each pair is: 1 the library's amount agrees, 2 worked out, 3 not settled */
const LTS={js(LEV)};
/* view tables where the grade could not be told apart */
const LTV={js(VIEW_ONLY)};
"""
open(os.path.join(here, "landtables.js"), "w", encoding="utf-8").write(out)
print(len(TAB), "tables,", len(MOD), "neighborhoods with modifiers,", sum(len(m[3]) for m in MOD.values()), "plats"); print("pairs: library agrees", n[1], " worked out", n[2], " not settled", n[3])
