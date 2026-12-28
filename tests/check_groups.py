"""Works out the office page's sales summary a second time, in Python, and compares every count, average, and median with what the page prints.

    python3 tests/check_groups.py          every 61st home, and more of the unusual kinds
    python3 tests/check_groups.py 20       every 20th

The scoring, limits, and directions come from check_picks.py, which was written from the rules and not from the page's code. The page's side is read off the screen, not out of its memory.
"""
import json, os, re, statistics, sys
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(HERE,'check_picks.py'),encoding='utf-8').read(); cutat=src.index('import sys,json\nPACS=')
exec(compile(src[:cutat],'check_picks.py','exec'))
STEP=int(sys.argv[1]) if len(sys.argv)>1 else 61
KEYS=['id','sf','tsf','x','y','nb','reg','q','cd','yb','eyb','style','lot','view','wf','use','hm','av','lb','lm','vt','ls','vg','bk','cy','gar','ba','un','oa']
JS="""([K,ST])=>{const A=__app,S=A.S,f=(u,s)=>{const o={};for(const k of K)if(u[k]!==undefined&&u[k]!==null)o[k]=u[k];if(u.pk){o.ids=u.pk.ids;o.homes=u.pk.homes;o.touch=u.pk.touch}if(s)o.sale={t:s.t,price:s.price,ok:s.ok,pt:s.pt,dup:!!s.dup};return o};
 const hi=Date.UTC(2026,8,30),get=lo=>{const pool=[],seen=new Set();for(const p of S.D.parcels){const v=p.sales.filter(s=>s.t>=lo&&s.t<=hi);if(!v.length)continue;const s=v.find(x=>x.ok)||v[0];if(s.pk){if(s.pk.ids[0]===p.id)pool.push(f(s.u,s))}else pool.push(f(p,s))}return pool},pool=get(Date.UTC(2025,3,1)),back=get(Date.UTC(2023,0,1));
 const P=S.D.parcels.filter(p=>p.av&&p.id.length>2),pk=(g,n)=>{const L=P.filter(g),k=Math.max(1,Math.floor(L.length/n));return L.filter((_,i)=>i%k===0).slice(0,n)};
 const H=[...new Set([...P.filter(p=>p.sf>0).filter((_,i)=>i%ST===7),...pk(p=>p.wf===1,40),...pk(p=>p.use==='Residential land',40),...pk(p=>/^Open space/.test(p.use)&&p.sf>0,40),...pk(p=>p.use==='2 to 4 units',30),...pk(p=>p.hm>1,30)])],O=[];
 for(const h of H){A.pick(h.id,false);const box=document.querySelector('.grp'),rx=S.rx,g={};if(box)for(const tr of box.querySelectorAll('tr:not(.gh)')){const t=tr.querySelector('tbody th');if(t)g[t.textContent]=[...tr.querySelectorAll('td')].map(x=>x.textContent)}O.push([f(h),g,rx?{old:!!rx.old,cu:!!rx.cu}:null,box?[...box.querySelectorAll('dl div')].map(d=>[d.children[0].textContent,d.children[1].textContent]):[]])}
 return {pool,back,O}}"""
half=lambda v:math.floor(v+.5); money=lambda v:'${:,}'.format(int(v))
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {})); g=b.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.set_default_timeout(300000); g.route(re.compile('^https?://'),lambda r:r.abort())
    g.goto('file://'+os.path.join(os.path.dirname(HERE),'index.html')); g.wait_for_function('()=>window.__app&&__app.S.D.parcels.length>5000'); g.wait_for_timeout(1500)
    r=g.evaluate(JS,[KEYS,STEP]); bad=[]; sizes=[]
    for s,page,rx,facts in r['O']:
        pool=r['back'] if rx and rx['old'] else r['pool']; T=[(sc(s,c),c) for c in pool if ok(s,c,bool(rx and rx['cu']))]; T=[x for x in T if half(round(x[0],9))>=60]; sizes.append(len(T))
        if not T:
            if page: bad.append((s['id'],'a summary with no sales'))
            continue
        if not page:
            if s['use'] not in ('Multifamily 5 or more','Commercial','Other'): bad.append((s['id'],s['use'],'no summary',len(T)))
            continue
        lv=lambda x:'Very similar' if half(round(x[0],9))>=85 else 'Similar' if half(round(x[0],9))>=72 else 'Somewhat similar'; can=lambda c:(total(s)>0 and total(c)>0) or bool(G(s,'lot') and G(c,'lot'))   # with neither to go by, the page does not call a direction
        ld=lambda x:'Not enough recorded' if not can(x[1]) else {1:'More desirable',0:'About as desirable',-1:'Less desirable'}[lean(s,x[1])[1]]
        for name in ('Very similar','Similar','Somewhat similar','More desirable','About as desirable','Less desirable','Not enough recorded','All of them'):
            L=[x[1] for x in T if name=='All of them' or name in (lv(x),ld(x))]; v=[c['sale']['price'] for c in L]; w=[str(len(L))]+([money(half(sum(v)/len(v)/100)*100),money(half(statistics.median(v)/100)*100)] if v else ['',''])
            if total(s): q=[c['sale']['price']/total(c) for c in L if total(c)]; w.append(money(half(sum(q)/len(q))) if q else '')
            if not (name=='Not enough recorded' and not L and name not in page) and page.get(name)!=w: bad.append((s['id'],s['use'],name,page.get(name),w))
        F=dict(facts); v=[x[1]['sale']['price'] for x in T]
        if len(v)>1 and F['Prices']!=f'{money(min(v))} to {money(max(v))}': bad.append((s['id'],'Prices',F['Prices']))
        if s['use']!=FARM and F['Assessed value']!=f"Higher than {sum(x<s['av'] for x in v):,} of the {len(v):,} {'sale' if len(v)==1 else 'sales'}": bad.append((s['id'],F['Assessed value']))
        q=[x[1]['av']/x[1]['sale']['price'] for x in T if x[1].get('av') and x[1]['use']!=FARM]
        if len(q)>1:
            m=statistics.median(q); w=f'Median {half(m*100)}%'+(f', COD {100*sum(abs(a-m) for a in q)/len(q)/m:.1f}' if len(q)>=10 else '')
            if F.get('Assessed value to sale price')!=w: bad.append((s['id'],'ratio',F.get('Assessed value to sale price'),w))
    # pressing a number shows exactly that many sales
    n=0
    for i in range(0,len(r['O']),max(1,len(r['O'])//25)):
        s=r['O'][i][0]
        for k in ('s1','s2','s3','d1','d0','d-1','dx','nb','all'):
            g.evaluate('id=>__app.pick(id,false)',s['id']); e=g.query_selector(f'.grp [data-k="{k}"]')
            if not e: continue
            w=int(re.sub(r'\D','',e.inner_text() if k!='nb' else e.text_content())); e.evaluate('e=>e.click()'); got=g.evaluate("()=>[__app.rows().length,document.getElementById('lbar').firstChild.textContent]"); n+=1
            if got[0]!=w or not got[1].endswith(f'{w:,}'): bad.append((s['id'],k,w,got))
    # areas drawn at random: the ratio figures against numpy and scipy, and the sales inside against shapely
    import numpy as np; from scipy import stats
    R=random.Random(5); at=[c for c in r['pool'] if G(c,'x')]; na=0; biggest=0
    for _ in range(40):
        c=R.choice(at); w=R.choice([800,2000,5000,12000]); P=[[c['x']+w*math.cos(a)*R.uniform(.5,1.2),c['y']+w*math.sin(a)*R.uniform(.5,1.2)] for a in [i*math.pi/5 for i in range(10)]]
        o=g.evaluate("""P=>{const A=__app;A.S.subj=null;A.S.ak='all';A.S.poly=P;A.refresh();const e=document.querySelector('.area'),q=A.ratioStats(A.areaSales()),n=A.areaSales().length;A.S.poly=null;return [n,q,e?[...e.querySelectorAll('dl div')].map(d=>[d.children[0].textContent,d.children[1].textContent]):[]]}""",P)
        poly=Polygon(P); L=[c for c in at if c['sale']['ok'] and poly.contains(Point(c['x'],c['y']))]; F=dict(o[2]); na+=1; biggest=max(biggest,len(L))
        if o[0]!=len(L): bad.append(('area',o[0],len(L))); continue
        if L and F['Average price']!=money(half(np.mean([c['sale']['price'] for c in L])/100)*100): bad.append(('area average',F['Average price']))
        Q=np.array([[c['av'],c['sale']['price']] for c in L if G(c,'av') and c['use']!=FARM],float); q=o[1]; near=lambda a,b:abs(a-b)<1e-3*max(1e-2,abs(b))
        if len(Q)!=q['n']: bad.append(('area ratios',q['n'],len(Q))); continue
        if not len(Q): continue
        z=Q[:,0]/Q[:,1]; m=np.median(z); ck=[(q['m'],m)]
        if len(Q)>=10: ck+=[(q['cod'],100*np.mean(abs(z-m))/m),(q['prd'],z.mean()/(Q[:,0].sum()/Q[:,1].sum()))]
        if len(Q)>=20:
            X=np.c_[np.ones(len(Q)),np.log2((Q[:,0]/m+Q[:,1])/2)]; y=(z-m)/m; I=np.linalg.inv(X.T@X); be=I@X.T@y; h=np.einsum('ij,jk,ik->i',X,I,X); e=(y-X@be)/(1-h); V=I@(X.T*e**2)@X@I; se=math.sqrt(V[1,1]); t=stats.t.ppf(.975,len(Q)-2); ck+=[(q['prb'],be[1]),(q['lo'],be[1]-t*se),(q['hi'],be[1]+t*se)]
        for a,b_ in ck:
            if not near(a,b_): bad.append(('area figure',len(Q),a,float(b_)))
    print(na,'areas drawn, most sales in one',biggest)
    print(f"{len(r['O'])} homes, {sum(1 for x in sizes if x)} with a summary, largest group {max(sizes)}, {n} numbers pressed, mismatches {len(bad)}",bad[:6],er)
    assert not bad and not er
