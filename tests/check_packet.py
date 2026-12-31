"""Builds appeal packets for real parcels with made up names, and checks every number and claim on the printed pages a second way.

    python3 tests/check_packet.py          a sample of each kind of property
    python3 tests/check_packet.py 40       up to 40 of each kind

The checks are worked out here from the facts saved in the packet, never by copying the page's code. No real owner, petition, or taxpayer is used.
"""
import datetime, json, math, os, re, sys
from playwright.sync_api import sync_playwright
PAGE='file://'+os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html'); N=int(sys.argv[1]) if len(sys.argv)>1 else 12
PICK="""n=>{const A=__app,S=A.S,o={},ok=p=>p.id.length>2;S.D.parcels.forEach((p,i)=>{if(!ok(p)||i%17!==5||!p.av)return;const k=p.wf===1&&p.sf?'waterfront':p.use;(o[k]=o[k]||[]).push(p.id)});const r=[];for(const k in o){const L=o[k],st=Math.max(1,Math.floor(L.length/n));for(let i=0,c=0;i<L.length&&c<n;i+=st,c++)r.push([k,L[i]])}return r}"""
ONE="""id=>{const A=__app,S=A.S;S.pub=false;A.pick(id);const t0=performance.now();A.pkStart();const p=A.pk();p.name='Test Person';p.mail='1 Test Way';p.boe='26-000';p.off.signer='Test Signer';p.off.website='example.com';p.roll.land=String(Math.round(p.roll.tot*.4));const f=document.createElement('iframe');f.style.cssText='position:fixed;left:-9999px;width:816px;height:1056px';document.body.append(f);const r=A.pkPages(f.contentDocument,false),d=f.contentDocument;
 const T=[...d.querySelectorAll('table')].map(t=>[...t.rows].map(r=>[...r.cells].map(c=>c.innerText.trim()))),text=d.body.innerText;f.remove();const J=JSON.parse(A.pkFile()),pic=A.top5({...A.R()},{...A.CF(),bracket:''},null).sort((x,y)=>(y.own||0)-(x.own||0)||y.score-x.score).map(r=>r.c.id);document.querySelector('#pkw').hidden=true;for(const e of document.body.children)e.inert=false;
 const rates=J.comps.map((e,i)=>A.rateOf(p.comps[i])),lt=J.comps.map((e,i)=>{const l=e.snap.ownSale?null:A.lean(A.pkSubj(),e.snap,A.CF().lean);return l&&l.t}),page=J.comps.map(e=>{const l=e.snap.ownSale?null:A.lean(S.subj,A.UN(e.snap.id),A.CF().lean);return l&&l.t}),up=A.UN&&S.cfg.pkt.bracket;const o={J,T,text,n:r.n,tall:r.tall,pic,rates,lt,page,ms:performance.now()-t0};window.__pkkill&&0;A.pkForget();return o}"""
usd=lambda v:'${:,}'.format(round(v)); bad=[]; W="no one two three four five six seven eight nine ten".split()
def ms(t): return datetime.datetime(1970,1,1)+datetime.timedelta(milliseconds=t)
def away(t):
    d=(ms(t)-datetime.datetime(2026,1,1)).days; m=int(abs(d)/30.4375+.5)
    if m<1: return None
    return (f"{m} month{'s' if m!=1 else ''}" if m<24 else f"{round(m/12+1e-9,1):g} years")+(' before' if d<0 else ' after')
def check(kind,pid,o):
    def ck(c,why):
        if not c: bad.append((kind,pid,why))
    J=o['J']; C=J['comps']; s=J['subj']; t=re.sub(r'\s+',' ',o['text']); word='full value' if s['use']=='Open space, farm or timber' else 'assessed value'
    ck(sorted(c['snap']['id'] for c in C)==sorted(o['pic']),'picks differ from the page'); ck([c['snap']['sale']['price'] for c in C]==sorted((c['snap']['sale']['price'] for c in C),reverse=True),'sales are not in price order'); ck(not o['tall'],'runs off a page'); ck('undefined' not in t and 'NaN' not in t and 'null' not in t,'stray word'); ck('Skagit' in t and '26-000' in t,'header')
    ck(not re.search(r'per sq ft|similarity|score',t,re.I),'shows something it should not')
    if not C: ck('comparable sales reflect' not in t,'claims sales with none'); return
    pr=[c['snap']['sale']['price'] for c in C]; av=s['av']; n=len(C)
    if n>1: ck(f'range of {usd(min(pr))} to {usd(max(pr))}' in t,'price range')
    where='above' if av>max(pr) else 'below' if av<min(pr) else 'within'; ck((f'falls within that range' in t) if where=='within' and n>1 else (f'is {where} ' in t or n==1),'which side of the sales: '+where)
    ck(f'current {word} of {usd(av)}' in t,'recommended value')
    R=[0]+[r for T in o['T'] if T and T[0][:2]==['Sale','Price'] for r in T[1:]]; P=[int(re.sub(r'\D','',r[1])) for r in R[1:]]; ck(P==sorted(P,reverse=True) and sorted(P)==sorted(pr+[av]),'ranked prices')
    for r in R[1:]:
        m=re.match(r'Sale (\d+)',r[0])
        if m:
            c=C[int(m[1])-1]['snap']; ck(int(re.sub(r'\D','',r[1]))==c['sale']['price'],'ranked price'); a=away(c['sale']['t']); ck(a is None or r[2]==a,f"time {r[2]} should be {a}")
    ck(all((a is None)==(b is None) and (a is None or abs(a-b)<1e-9) for a,b in zip(o['lt'],o['page'])),'a rating does not match the search page')
    for r,l in zip(o['rates'],o['lt']):
        if l is None: continue
        b=math.log(1.05); w='Comparable' if abs(l)<=b else ('Slightly ' if abs(l)<=math.log(1.15) else '')+('superior' if l>0 else 'inferior'); ck(r.lower()==w.lower(),f'rating {r} should be {w}')
    G=[T for T in o['T'] if T and len(T[0])>1 and T[0][1]=='Subject']; g={r[0]:r[1:] for T in G[:1] for r in T}; ck(g['Address'][1:]==[c['snap']['addr'] for c in C[:5]],'grid addresses')
    ck([int(re.sub(r'\D','',x)) for x in g['Sale price'][1:]]==pr[:5],'grid prices'); liv=lambda p:p.get('tsf') or p.get('sf') or 0
    if 'Total living area' in g: ck([int(x.replace(',','') or 0) for x in g['Total living area']]==[liv(s)]+[liv(c['snap']) for c in C[:5]],'grid living area')
    O=[c['snap'] for c in C if not c['snap'].get('ownSale')]; k=len(O); v=datetime.datetime(2026,1,1)
    if k>1:
        be=sum(ms(c['sale']['t'])<v for c in O); w='All sold before the January 1, 2026' if be==k else 'All sold after the January 1, 2026' if be==0 else f'{W[be].capitalize()} sold before the January 1, 2026 valuation date and {W[k-be]} after it.'; ck(w in t,'before and after count: '+w)
        m=re.search(r'Together they bracket the subject’s ([^.]*)\.',t); said=m[1] if m else ''
        for name,f in (('total living area',liv),('year built',lambda p:p.get('yb') or 0),('lot size',lambda p:p.get('lot') or 0),('bedroom count',lambda p:p.get('bd') or 0),('garage area',lambda p:p.get('gar') or 0)):
            x=[f(c) for c in O if f(c)>0]; yes=f(s)>0 and len(x)>1 and min(x)<=f(s)<=max(x); ck(yes==(name in said),f'bracket {name}: {yes}, says {said!r}')
        if all('x' in c for c in O+[s]):
            d=max(math.hypot(c['x']-s['x'],c['y']-s['y']) for c in O)/5280; m=re.search(r'All are within ([\d.]+) miles?\.',t); ck((d>15 and not m) or (m and d<=float(m[1])+1e-6 and float(m[1])-d<.1001),f'distance {d:.2f}')
with sync_playwright() as p:
    g=p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {})).new_page(viewport=dict(width=1300,height=850)); g.set_default_timeout(200000); g.route('**/*skagitcountywa.gov/**',lambda r:r.abort()); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); g.goto(PAGE); g.wait_for_function('()=>__app.S.D.parcels.length>5000'); L=g.evaluate(PICK,N); cnt={}; tm=[]
    for k,i in L:
        o=g.evaluate(ONE,i); check(k,i,o); c=cnt.setdefault(k,[0,0,0]); c[0]+=1; c[1]+=bool(o['J']['comps']); c[2]=max(c[2],o['n']); tm.append(o['ms'])
    print('kind: packets, with sales, most pages'); [print(f'  {k}: {v[0]}, {v[1]}, {v[2]}') for k,v in cnt.items()]; print(f'{len(L)} packets, slowest {max(tm):.0f} ms'); print('page errors',er); print('problems',len(bad)); [print('  ',b) for b in bad[:25]]
    assert not bad and not er
