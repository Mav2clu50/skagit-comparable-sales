"""Checks that a change to one page did not change the other.

    python3 src/build.py && python3 src/build.py public
    python3 tests/check_split.py                 compares both pages with the picks saved at their last release
    python3 tests/check_split.py --save public   saves the new picks of a page that was meant to change
    python3 tests/check_split.py --save office

About 1,200 properties of every kind, half with a made up PACS list and half with the deed rules.
It compares what people see: which sales, in what order, each score, and whether each is more or less desirable.
The clock is set to one day, because the wider search counts back from today. It takes about three minutes. Needs Playwright with Chrome.
"""
import json, os, re, sys
from multiprocessing import Pool
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); sys.path.insert(0, here)
from made_up_pacs import rows
PAGES = {"public": "public.html", "office": "index.html"}; bad = []
VER = json.load(open(os.path.join(root, "src", "versions.json")))
STEP = 125; DAY = "2026-12-25T20:00:00Z"
save = sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv[:-1] else ""
if "--save" in sys.argv and save not in PAGES: sys.exit("Say --save public or --save office.")

def ok(name, v, note=""):
    print(("ok    " if v else "FAIL  ") + name + (f"  {note}" if note else "")); v or bad.append(name)

PICKS = """([step, from]) => { history.pushState = history.replaceState = () => {}; const A = __app, o = {};
  A.S.D.parcels.forEach((p, i) => { if (i % step !== from || !(p.av > 0)) return; A.pick(p.id, false);
    o[p.id] = A.chosen().map(r => { const l = r.own ? null : A.lean(A.S.subj, r.c, A.CF().lean); return [r.c.id, r.own ? 'own' : Math.round(r.score), l ? l.d : ''].join(':'); }).join(' '); });
  return o; }"""

def picks(job):
    f, pacs = job; made = json.dumps({"features": rows()}) if pacs else ""; path = os.environ.get("CHROME")
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": path} if path else {})); o = look(b, f, made); b.close(); return o

def look(b, f, made):
    c = b.new_context(viewport={"width": 1300, "height": 900}); g = c.new_page(); g.clock.set_fixed_time(DAY); g.set_default_timeout(400000)
    def answer(r):
        if made and "SalePrice" in r.request.url: r.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=made)
        else: r.abort()
    g.route(re.compile(r"^https?://"), answer); g.goto("file://" + os.path.join(root, f)); g.wait_for_function("() => window.__app && __app.S.D.parcels.length > 5000")
    if made: g.wait_for_function("() => __app.LK().pacs > 0")
    o = g.evaluate(PICKS, [STEP, 11 if made else 60]); c.close(); return o

def main():
    todo = {k: f for k, f in PAGES.items() if save in ("", k)}; jobs = [(f, m) for m in (True, False) for f in todo.values()]
    with Pool(2) as w: got = dict(zip(jobs, w.map(picks, jobs, 1)))
    for k, f in todo.items():
        v = VER[k]; html = open(os.path.join(root, f), encoding="utf-8").read(); ok(f"{k} page was built as {v}", f'const VER="{v}"' in html)
        log = re.search(r"^## (\S+)", open(os.path.join(root, "changes", k + ".md"), encoding="utf-8").read(), re.M); ok(f"changes/{k}.md starts with {v}", bool(log) and log[1] == v)
        file = os.path.join(here, "saved", k + ".json"); old = json.load(open(file)) if os.path.exists(file) else None
        now = {"pacs": got[f, True], "deeds": got[f, False]}; n = sum(len(x) for x in now.values())
        d = [i for m in now for i in now[m] if old and now[m][i] != old["picks"].get(m, {}).get(i)]
        if save == k:
            if d and old["version"] == v: sys.exit(f"The {k} page shows something different for {len(d)} properties but is still {v}. Give it a new number first.")
            os.makedirs(os.path.dirname(file), exist_ok=True)
            with open(file, "w") as h: json.dump({"version": v, "picks": now}, h, indent=0, sort_keys=True)
            print(f"saved {k} {v}, {n:,} properties, {len(d)} different from before")
        elif not old: ok(f"{k} page has saved picks", False)
        elif not d: ok(f"{k} page matches its last release, {old['version']}", True, f"{n:,} properties")
        else:
            why = "If you did not mean to change this page, fix that. If you did, give it a new number." if old["version"] == v else f"It is now {v}. If you meant this, save it with --save {k}."
            ok(f"{k} page matches its last release, {old['version']}", False, f"{len(d)} of {n:,} properties differ, such as {', '.join(d[:5])}. {why}")
    print("PASS" if not bad else f"{len(bad)} failed"); sys.exit(bool(bad))

if __name__ == "__main__": main()
