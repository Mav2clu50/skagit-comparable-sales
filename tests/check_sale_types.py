"""Works out a second time, in Python, which sales count, with and without the PACS list, and compares every sale with the page.

    python3 tests/check_sale_types.py

The PACS list here is made up. The rules are written from the changelog, never copied from the page's code.
"""
import datetime,json,os,re
from collections import defaultdict
from playwright.sync_api import sync_playwright
from made_up_pacs import rows
MADE=rows(); BY=defaultdict(list)
for f in MADE:
    a=f['attributes']; m,d,y=map(int,a['SaleDate'].split('/')); BY[a['maxPNumber']].append(((datetime.date(2000+y,m,d)-datetime.date(1970,1,1)).days,a['SalePrice'],a['SaleType']))
LAST=max(d for v in BY.values() for d,_,_ in v); FIRST=(datetime.date(2023,1,1)-datetime.date(1970,1,1)).days
GOOD=('WARRANTY','BARGAIN','GRANT DEED','REAL ESTATE CONTRACT','ASSIGNMENT OF LEASE','ASSIGNMENT OF SUBLEASE','MOBILE','BILL OF SALE')
year=lambda ms:(datetime.datetime(1970,1,1)+datetime.timedelta(milliseconds=ms)).year
def code(s): return next((k for i in s['ids'] for d,p,k in BY.get(i,[]) if p==s['price'] and abs(d-s['t']/864e5)<=7),None)
def counts(s,pacs,own):
    """own: PACS has a separate sale for every home that shows this same date and price"""
    built=bool(s['yb']) and s['yb']>year(s['t'])
    k=code(s) if pacs else None
    if k: return k=='VALID SALE' and not(s['dup'] and not own) and not built
    if s['deed'] and not any(g in s['deed'].upper() for g in GOOD): return False
    if s['price']<1000 or s['dup'] or built: return False
    day=s['t']/864e5
    if pacs and FIRST<=day<=LAST and not s['leased']: return False
    return not s['av'] or 50<=s['price']/s['av']*100<=200
GET="""()=>{const o=[],seen=new Set();for(const p of __app.S.D.parcels)for(const s of p.sales){if(seen.has(s))continue;seen.add(s);const u=s.pk?s.u:p;o.push({id:p.id,ids:s.pk?s.pk.ids:[p.id],t:s.t,price:s.price,deed:s.deed||'',dup:!!s.dup,yb:u.yb||0,av:u.av||0,leased:/^4[0-4]/.test(u.nbc||'')||/leased land/.test(u.use||''),ok:s.ok})}return o}"""
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {})); bad=0
    for pacs in (False,True):
        g=b.new_page(); g.set_default_timeout(200000); g.route('**/*skagitcountywa.gov/**',lambda r:r.abort()); g.route('**/services.arcgisonline.com/**',lambda r:r.abort())
        if pacs: g.route('**/PACS_Sales_Data/**',lambda r:r.fulfill(status=200,headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps({'features':MADE})))
        g.goto('file://'+os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html')); g.wait_for_function('()=>window.__app&&__app.S.D.parcels.length>5000'); g.wait_for_timeout(1500)
        if pacs: g.wait_for_function('()=>!!__app.PB()')
        L=g.evaluate(GET); G=defaultdict(list)
        for s in L:
            if s['dup']: G[(s['t'],s['price'],s['deed'])].append(s)
        W=[s for s in L if counts(s,pacs,s['dup'] and len(G[(s['t'],s['price'],s['deed'])])>1 and all(code(x) for x in G[(s['t'],s['price'],s['deed'])]))!=s['ok']]
        print('with PACS' if pacs else 'without PACS',len(L),'sales,',sum(s['ok'] for s in L),'count, mismatches',len(W),W[:2]); bad+=len(W); g.close()
assert not bad
