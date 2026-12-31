"""Works out the top five a second time, in Python, from the written rules, and compares them with the page.

    pip install playwright shapely && playwright install chromium
    python3 tests/check_picks.py          every 61st property
    python3 tests/check_picks.py 20       every 20th property
    python3 tests/check_picks.py 20 pacs  the same, with a made up list of PACS sale types in place of the county's

The rules here are the standard settings of the office page. After a change to src/engine.js or src/settings-office.js, change them here by hand too, never by copying code.
"""
import math,datetime,random,zipfile,io,json,os
from collections import defaultdict
from shapely.geometry import Polygon,Point
from playwright.sync_api import sync_playwright
W=dict(size=26,distance=14,location=6,quality=12,age=10,condition=8,style=8,lot=6,date=6,view=12);MI=5280;DAY=864e5
cl=lambda v:max(0,min(1,v))
# what is different in each inspection cycle, typed from the changelog
CW={3:dict(size=13),4:dict(size=13),5:dict(size=13,quality=17)}
CL={3:dict(size=3.3,qual=15,cond=1,age=11,lot=4,site=4.6,far=2.8,gar=8,bath=0),4:dict(size=2.8,qual=11,cond=5,age=3,lot=5,site=1.8,far=2.5,gar=4,bath=.5),5:dict(size=2,qual=11,cond=0,age=8,lot=3,site=3.1,far=3.8,gar=2,bath=2.5)}
FARM='Open space, farm or timber'
VD=datetime.datetime(2026,1,1,tzinfo=datetime.timezone.utc).timestamp()*1000
def sk(s):
    if not s: return None
    if s in('SW','DW','TW'): return('mh',1,0,s)
    if s=='C': return('condo',1,0,s)
    if s in('TH','DX','TX'): return('att',2,0,s)
    if s in('SE','TL'): return('house',2,None,s)   # split entry and tri level count the same as two story. Their lower floor is part of the style
    import re
    u=s.upper().strip()
    if re.match(r'(SW|DW|TW|PM|PARK|MOD)',u): return('mh',1,0,u)
    if re.fullmatch(r'C|C\d|CA|CB|CC|CD',u): return('condo',1,0,u)
    if re.match(r'TH|DX|TX|FX|DUP|TRI$',u): return('att',2,0,u)
    if u in('SE','S','B','TL','SL'): return('house',2,None,u)
    if u.startswith('1.5'): return('house',2,1 if 'B' in u else 0,u)   # so does one and a half story
    m=re.match(r'\d(\.5)?',u); return('house',float(m[0]) if m else 1,1 if 'B' in u else 0,u)
def sty(a,b):
    p,q=sk(a),sk(b)
    if not p or not q: return None
    if p[3]==q[3]: return 1
    if p[0]!=q[0]: return 0
    base=0 if p[2] is None or q[2] is None else .35 if p[2]!=q[2] else .1 if p[2] and p[1]!=q[1] else 0
    return cl(1-.45*abs(p[1]-q[1])-base)
def levels(s):   # 0 for one story, 1 for more than one, None when it is not a house or the code does not say
    k=sk(s)
    if not k or k[0]!='house': return None
    if k[2] is None: return 1
    return None if not k[3][:1].isdigit() else 0 if k[3][:1]=='1' and k[3][:3]!='1.5' else 1
G=lambda p,k:p.get(k)
def vsim(a,b):
    A=bool(a) and a!='None';B=bool(b) and b!='None'
    if not A and not B: return 1 if a=='None' and b=='None' else None
    if A!=B: return .3
    return (1 if a.split(',')[0]==b.split(',')[0] else .6)-(.25 if ('limited' in a)!=('limited' in b) else 0)
def pair(s,c):   # the two home site figures to compare: the values on the roll, or land table prices when both homes share a neighborhood and a pricing method
    if G(s,'ls') and G(c,'ls'): return s['ls'],c['ls']
    if G(s,'nb') and G(s,'nb')==G(c,'nb') and G(s,'lb') and G(c,'lb') and G(s,'lm')==G(c,'lm'): return s['lb'],c['lb']
def site(s,c):
    parts=[]; a,b=G(s,'vg'),G(c,'vg')
    if a is not None and b is not None:
        if (a==0)!=(b==0): parts.append(.3)
        elif a==b: parts.append(1)
        elif 9 in(a,b): parts.append(.6)
        else: parts.append(cl(1-.15*abs(a-b)))
    elif vsim(G(s,'view'),G(c,'view')) is not None: parts.append(vsim(G(s,'view'),G(c,'view')))
    if G(s,'wf')==1==G(c,'wf') and G(s,'bk') and G(c,'bk'): parts.append(cl(1-.25*abs(s['bk']-c['bk'])))
    v=sum(parts)/len(parts) if parts else None; p=pair(s,c)
    if not p: return v
    t=cl(1-abs(math.log(p[0]/p[1]))/math.log(3)); own=G(s,'nb') and G(s,'nb')==G(c,'nb')
    if v is None or own and (G(s,'vt') or G(c,'vt') or a is not None and b is not None): return t
    return .6*t+.4*v
CYM={'Burlington':1,'La Conner':2,'Conway':2,'Anacortes':3,'Sedro Woolley':4,'Hamilton':4,'Lyman':4,'Concrete':5,'Darrington':5,'Mount Vernon':6}
MV=dict(size=2.7,qual=11,cond=4.5,lot=7,site=1.6,far=1.4,gar=1,bath=1,view=5)
cy=lambda p:p.get('cy') or CYM.get(p.get('reg'),0)
def units(p):
    h=homes(p)
    if p['use']=='2 to 4 units' and 'ids' not in p:   # 0 means the count is not recorded
        return p['un'] if (G(p,'un') or 0)>1 else p['hm'] if (G(p,'hm') or 0)>1 else 0
    return h
def ud(s,c):
    if 'ids' in s or 'ids' in c: return False
    return (s['use']=='2 to 4 units' or (G(s,'hm') or 0)>1 or (G(c,'hm') or 0)>1) and units(s)>0 and units(s)!=units(c)
def far(s,c):
    if G(s,'nb') and G(s,'nb')==G(c,'nb'): return False
    if G(s,'x') and G(c,'x'): return math.hypot(s['x']-c['x'],s['y']-c['y'])>10*MI
    return G(s,'reg')!=G(c,'reg')
def sc(s,c): return max(0,sc0(s,c)-(10 if ud(s,c) else 0))
def total(p): return G(p,'tsf') or G(p,'sf') or 0   # above ground plus finished basement
def sc0(s,c):
    f={}
    pc=lambda a,b:cl(1-abs(b-a)/a/.35)
    if total(s) and total(c): f['size']=pc(total(s),total(c))
    d=math.hypot(s['x']-c['x'],s['y']-c['y']) if G(s,'x') and G(c,'x') else None
    if d is not None: f['distance']=cl(1-math.log(1+d/MI/.25)/math.log(1+10/.25))   # 100 next door, 0 at ten miles, dropping fastest close in
    f['location']=1 if G(s,'nb') and s['nb']==G(c,'nb') else .6 if G(s,'reg') and s['reg']==G(c,'reg') or onearea(s,c) else .2
    for k,n in(('quality','q'),('condition','cd')):
        if G(s,n) and G(c,n): f[k]=cl(1-.4*abs(s[n]-c[n]))
    ag=lambda p:(p['yb']+p['eyb'])/2 if G(p,'yb') and G(p,'eyb') else G(p,'yb') or G(p,'eyb')
    if ag(s) and ag(c): f['age']=cl(1-abs(ag(s)-ag(c))/40)
    z=sty(G(s,'style'),G(c,'style'))
    if z is not None: f['style']=z
    if G(s,'lot') and G(c,'lot'): f['lot']=cl(1-math.log(max(s['lot'],c['lot'])/min(s['lot'],c['lot']))/math.log(4))
    f['date']=cl(1-abs(c['sale']['t']-VD)/DAY/30.4375/36)
    vv=site(s,c)
    if vv is not None: f['view']=vv
    w={**W,**CW.get(cy(s),{})}; return 100*sum(w[k]*v for k,v in f.items())/sum(w[k] for k in f)
def homes(p): return p['homes'] if 'homes' in p else (G(p,'hm') or (1 if G(p,'sf') else 0))
ids=lambda p:p.get('ids',[p['id']])
HS=('Residential land','Single family','Cabin or recreation','Manufactured home')
def farmhome(s): return s['use']==FARM and total(s)>0
def cu(c): return not c['sale']['ok'] and c['sale'].get('pt')=='OPEN SPACE' and not c['sale'].get('dup') and c['sale']['price']>=1000
def kind(s,c):   # a farm home also takes homes on their own land: manufactured with manufactured, houses with houses
    if s['use']==c['use']: return True
    if not total(s) and not total(c) and s['use'] in HS and c['use'] in HS: return True   # with no home on it, any of these is a home site
    mh=(sk(G(s,'style')) or ('',))[0]=='mh'
    return farmhome(s) and total(c)>0 and c['use']==('Manufactured home' if mh else 'Single family')
# neighborhoods the office treats as one area, typed from Danny Hagen's answers of December 30, 2026
AREAS=[{'20BALGER','20SWHWY9'},{'20LCAGRES','20CONAGRES','20LCPLEAS'},{'20MVSUBRBN','20SWBIGLK'},{'20CCWEST','20SWNSKAGT'},{'22FIDALGO','22SWINWFT','22BWFT'}]
def onearea(s,c): return any(G(s,'nbc') in a and G(c,'nbc') in a for a in AREAS)
# the water a home is on: first the land table, then the spot on the map for the lakes on Fidalgo, then the neighborhood's name
TABLES={'river':(471,349,591,344,563,592,269,191,594,403,361),'tyee':(368,),'cavanaugh':(421,150),'big':(156,),'clear':(345,),'mcmurray':(476,577),'bow':(474,),'campbell':(492,),'fidalgo lakes':(277,426),'skyline':(50,146,514,165),'guemes':(367,28,393,283,472),'islands':(219,10,406),'samish':(9,565,152,87,247),'swinomish':(366,575),'fidalgo':(98,238,549,168,511,64),'channel':(479,),'anacortes':(139,226,248)}
NAMES=(('River','river'),('Cape Horn','river'),('Tyee','tyee'),('Cavanaugh','cavanaugh'),('Big Lake','big'),('Clear Lake','clear'),('Mcmurray','mcmurray'),('Campbell','campbell'),('Skyline','skyline'),('Guemes','guemes'),('Unserviced Island','islands'),('Burlington','samish'),('Samish','samish'),('Swinomish','swinomish'),('Shelter Bay','swinomish'),('Eagles Nest','swinomish'),('Fidalgo','fidalgo'),('La Conner','channel'),('Laconner','channel'),('Anacortes','anacortes'))
def water(p):
    for k,v in TABLES.items():
        if str(G(p,'sub') or '') in map(str,v): return k
    n=(G(p,'nb') or '').lower()
    if 'fidalgo' in n and G(p,'x'):
        for x,y,w,k in((1208000,530300,3600,'campbell'),(1201600,535400,2700,'fidalgo lakes'),(1200700,529700,1500,'fidalgo lakes')):
            if math.hypot(p['x']-x,p['y']-y)<=w: return k
    for a,k in NAMES:
        if a.lower() in n: return k
FULL={'big','clear','mcmurray','bow','fidalgo lakes'}; SALT={'fidalgo','swinomish','samish','channel','anacortes'}
def fills(a,b):   # may a sale on b fill in for a home on a, once the same water comes up short
    return a in FULL and b in FULL or a in SALT and b in SALT or a=='skyline' and b in('fidalgo','swinomish','samish') or a=='campbell' and b in('fidalgo','big') or a=='islands' and b=='guemes' or {a,b}=={'cavanaugh','tyee'}
def samewater(s,c,wide):
    a,b=water(s),water(c); return not a or not b or a==b or wide and fills(a,b)
def allowed(x):   # estate, current use, new building, and timber sales are used too, each labeled
    if x['ok'] or x.get('dup') or x.get('part') or x['price']<1000: return False
    return (x.get('pt') or x.get('ct') or '') in ('ESTATE','OPEN SPACE','NEW BUILDING','TIMBER')
def ok(s,c,cuo=False,wide_=False):
    if set(ids(s))&set(ids(c)): return False
    if not c['sale']['ok'] and not(cuo and cu(c)) and not allowed(c['sale']): return False
    if G(s,'wf')==1==G(c,'wf') and not samewater(s,c,wide_): return False
    if c.get('touch') is False: return False
    wide=cy(s) in (2,5)
    if ('ids' in s or 'ids' in c or (G(s,'hm') or 0)>1 or (G(c,'hm') or 0)>1) and homes(s)!=homes(c):
        if 'ids' in s or 'ids' in c: return False
        two=s['use']==c['use']=='2 to 4 units'; fill=(G(s,'hm') or 0)>1 and (G(c,'sf') or 0)>0 and homes(c)<s['hm']
        one=G(c,'code')==112 and s['use']==c['use'] and homes(s)==1 and homes(c)==2   # a home with one detached unit
        if not(two or fill or one): return False
    wide=cy(s) in (2,5)
    if not kind(s,c) or (G(s,'wf')==1)!=(G(c,'wf')==1): return False
    if total(s):
        if not total(c) or abs(total(c)-total(s))/total(s)>(.35 if wide else .25)+1e-9: return False
    elif total(c): return False
    if G(s,'yb') and (not G(c,'yb') or abs(c['yb']-s['yb'])>(50 if wide else 30)): return False
    for n in('q','cd'):
        if G(s,n) and G(c,n) and abs(s[n]-c[n])>(2 if wide and n=='cd' else 1): return False
    if farmhome(s) and G(s,'lot') and not G(c,'lot'): return False   # a farm needs to know how much land the sale had
    return not(G(s,'lot') and G(c,'lot')) or max(s['lot'],c['lot'])/min(s['lot'],c['lot'])<=4+1e-9
LX=dict(size=2.6,one=7,qual=15,cond=3,age=5,lot=6,site=3.6,far=2,gar=5,bath=2,water=30,view=4,band=5,second=16,units=17)
def lean(s,c):
    t=0;n=0;lg=math.log;GG={k:lg(1+v/100) for k,v in {**LX,**(MV if cy(s)==6 else CL.get(cy(s),{}))}.items()}
    if ud(s,c) and units(s)>0 and units(c)>0: t+=GG['units']*lg(units(c)/units(s))/lg(2) if s['use']=='2 to 4 units' else GG['second']*((units(c)-(G(c,'xu') or 0))-(units(s)-(G(s,'xu') or 0)))
    a=s.get('tsf') or s.get('sf') or 0; b=c.get('tsf') or c.get('sf') or 0
    if a>0 and b>0:
        t+=GG['size']*lg(b/a)/lg(1.1); x,z=levels(G(s,'style')),levels(G(c,'style'))
        if x is not None and z is not None: t+=GG['one']*(x-z)   # one story is worth more
    if s.get('q') and c.get('q'): t+=GG['qual']*(c['q']-s['q'])
    if s.get('cd') and c.get('cd'): t+=GG['cond']*(c['cd']-s['cd'])
    ys=s.get('eyb') or s.get('yb'); yc=c.get('eyb') or c.get('yb')
    if ys and yc: t+=GG['age']*(yc-ys)/10
    if s.get('lot') and c.get('lot'): t+=GG['lot']*lg(c['lot']/s['lot'])/lg(2)
    p=pair(s,c)
    if p: t+=GG['site' if s.get('nb') and s.get('nb')==c.get('nb') else 'far']*lg(p[1]/p[0])/lg(1.1)
    else:
        t+=GG['water']*((c.get('wf')==1)-(s.get('wf')==1))
        if s.get('view') and c.get('view'): t+=GG['view']*((c['view']!='None')-(s['view']!='None'))
    if a>0 and b>0:
        t+=GG['gar']*((c.get('gar') or 0)>0)-GG['gar']*((s.get('gar') or 0)>0)
        if s.get('ba') and c.get('ba'): t+=GG['bath']*(c['ba']-s['ba'])
    return t,(1 if t>GG['band'] else -1 if t<-GG['band'] else 0)

def sides2(s,T,own,order):
    """at least one more and one less desirable, swapping out the lowest place that breaks nothing, within 15 points"""
    fx=lambda x:{**x[1],'nb':x[1].get('nb')}
    s2={**s,'nb':s.get('nb')}
    dd=lambda x:0 if (own and x is own[0]) else lean(s2,fx(x))[1]
    pr=lambda x:x[1]['sale']['price']; must=[]
    if G(s,'av'):
        for f in (lambda x:pr(x)>=s['av'],lambda x:pr(x)<=s['av']):
            if any(map(f,T)): must.append(f)
    for w in (1,-1):
        f=lambda x,w=w:dd(x)==w
        if any(map(f,T)): must.append(f); continue
        inn={x[1]['id'] for x in T}; hit=None
        for x in order:
            if x[1]['id'] in inn or not f(x): continue
            if len(T)<5: hit=T+[x]; break
            for k in range(len(T)-1,-1,-1):
                if own and T[k] is own[0]: continue
                n=T[:k]+T[k+1:]+[x]
                if T[k][0]-x[0]<=15 and all(any(map(q,n)) for q in must): hit=n; break
            if hit: break
        if hit: T=hit; must.append(f)
    return T
def even(L,rank):
    """among sales within 2 points of the best one left, in the same group, the one closest to January 1 goes first"""
    L=list(L)
    for i in range(min(12,len(L))):
        near=[x for x in L[i:] if rank(x)==rank(L[i]) and abs(L[i][0]-x[0])<=2+1e-9]; b=min(near,key=lambda x:abs(x[1]['sale']['t']-VD)); L.remove(b); L.insert(i,b)
    return L
def few(s): return G(s,'wf')==1 or s['use']=='Residential land' or farmhome(s) or (s['use']=='2 to 4 units' and 'ids' not in s and units(s)!=2)
def top(s,now,back):
    """a short list takes one step at a time, and keeps a step only if it finds more"""
    T=top1(s,now)
    if s['use'] in('Multifamily 5 or more','Commercial','Other'): return T
    f=farmhome(s)
    for go,pool,w in((f,now,False),(few(s),back,False),(G(s,'wf')==1,back if few(s) else now,True)):
        if go and len(T)<5:
            N=top1(s,pool,f,w)
            if len(N)>len(T): T=N
    return T
def top1(s,pool,cuo=False,wide_=False):
    own=[(sc(s,c),c) for c in pool if set(ids(c))==set(ids(s)) and c['sale']['ok']][:1]
    if s['use'] in('Multifamily 5 or more','Commercial','Other'): return [(round(a,6),c['id']) for a,c in own]
    ps=[(sc(s,c),c) for c in pool if ok(s,c,cuo,wide_)]; r60=lambda x:math.floor(x[0]+.5)>=60; same=lambda c:bool(G(s,'nb')) and G(c,'nb')==s['nb']
    miles=lambda n:lambda c:same(c) or (G(s,'x') and G(c,'x') and math.hypot(s['x']-c['x'],s['y']-c['y'])<=n*MI)   # widens until five score 60
    for f in(same,miles(3),miles(5),miles(10),lambda c:True):
        L=[x for x in ps if f(x[1])]
        if sum(map(r60,L))>=5: break
    rank=lambda x:(4 if ud(s,x[1]) else 0)+(2 if far(s,x[1]) else 0)+(0 if same(x[1]) else 1)
    inL={id(x[1]) for x in L}
    L=sorted(filter(r60,L),key=lambda x:(-x[0],-x[1]['sale']['t'],x[1]['id'])); W2=sorted([x for x in ps if id(x[1]) not in inL and r60(x)],key=lambda x:(-x[0],x[1]['id']))
    W2.sort(key=rank); W2=even(W2,rank); A=L+W2 if (s['use']=='2 to 4 units' or (G(s,'hm') or 0)>1) and 'ids' not in s else list(L); A.sort(key=rank); A=even(A,rank)
    m=5-len(own); T=own+A[:m]; v=G(s,'av'); pr=lambda x:x[1]['sale']['price']
    if T and v:
        want=(lambda x:pr(x)>=v) if max(map(pr,T))<v else (lambda x:pr(x)<=v) if min(map(pr,T))>v else None
        if want:
            c=[x for x in A[m:]+W2 if want(x)]
            if c: T=T[:max(len(own),min(len(T),4))]+[c[0]]
    if T and SIDES: T=sides2(s,T,own,A+W2)
    T=own+sorted([x for x in T if not own or x is not own[0]],key=lambda x:(-x[0],-pr(x),x[1]['id'])); return [(round(a,6),c['id']) for a,c in T]

import sys,json
PACS='pacs' in sys.argv; SIDES='sides' in sys.argv; NUM=[a for a in sys.argv[1:] if a.isdigit()]; STEP=int(NUM[0]) if NUM else 61  # sides turns on the setting that looks for a more and a less desirable sale
if PACS: from made_up_pacs import rows; MADE=rows()
# homes across the county, then more of the kinds that have rules of their own
IDJ="(()=>{const P=__app.S.D.parcels.filter(p=>p.av&&p.id.length>2),pk=(f,n)=>{const L=P.filter(f),k=Math.max(1,Math.floor(L.length/n));return L.filter((_,i)=>i%%k===0).slice(0,n)};return [...new Set([...P.filter(p=>p.sf>0).filter((_,i)=>i%%%d===7),...pk(p=>p.wf===1,60),...pk(p=>p.use==='Residential land',60),...pk(p=>p.use==='%s'&&p.sf>0,80),...pk(p=>p.use==='Commercial',30),...pk(p=>p.use==='Single family'&&!p.sf,40),...pk(p=>p.use==='2 to 4 units',40)].map(p=>p.id))]})()"%(STEP,FARM)
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {})); g=b.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.set_default_timeout(200000); g.route('**/*skagitcountywa.gov/**',lambda r:r.abort()); g.route('**/services.arcgisonline.com/**',lambda r:r.abort()); PACS and g.route('**/PACS_Sales_Data/**',lambda r:r.fulfill(status=200,headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps({'features':MADE}))); g.goto('file://'+os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html')); g.wait_for_function("()=>__app.S.D.parcels.length>5000"); g.wait_for_timeout(1500); assert g.evaluate("()=>__app.S.cfg.both")==False; SIDES and g.evaluate("()=>{__app.S.cfg.both=true}"); PACS and g.wait_for_function('()=>!!__app.PB()')
    r=g.evaluate("""()=>{const IDS0=IDSX;const LET=s=>!s.ok&&!s.dup&&!s.part&&s.price>=1000&&['ESTATE','OPEN SPACE','NEW BUILDING','TIMBER'].includes(s.pt||s.ct||'');const A=__app,S=A.S,K=['id','sf','tsf','x','y','nb','reg','q','cd','yb','eyb','style','lot','view','wf','use','hm','av','lb','lm','vt','ls','vg','bk','cy','gar','ba','un','oa','nbc','sub','code','xu'],f=(u,s)=>{const o={};for(const k of K)if(u[k]!==undefined&&u[k]!==null)o[k]=u[k];if(u.pk){o.ids=u.pk.ids;o.homes=u.pk.homes;o.touch=u.pk.touch;}if(s)o.sale={t:s.t,price:s.price,ok:s.ok,pt:s.pt,ct:s.ct,part:!!s.part,dup:!!s.dup};return o};
      const hi=Date.UTC(2026,8,30),get=lo=>{const pool=[],seen=new Set();for(const p of S.D.parcels){const v=p.sales.filter(s=>s.t>=lo&&s.t<=hi);if(!v.length)continue;const s=v.find(x=>x.ok)||v.find(LET)||v[0];if(s.pk){if(s.pk.ids[0]===p.id)pool.push(f(s.u,s));}else pool.push(f(p,s));}return pool},pool=get(Date.UTC(2025,3,1)),back=get(Date.UTC(2023,0,1));
      const H=S.D.parcels.filter(p=>p.sf>0&&p.av);let z=99;const R=()=>(z=(z*16807)%2147483647)/2147483647,O=[];const W=H.filter(p=>p.wf||p.view||p.hm>1||p.sf0!==undefined);for(const id of IDS0){const h=S.D.parcels.find(p=>p.id===id);A.setSub(h.id);S.top=true;S.gone.clear();A.retop();O.push([f(h),A.chosen().map(r=>[+r.score.toFixed(6),r.c.id])]);}return {pool,back,O}}""".replace("IDSX",IDJ))
    bad=[(s['id'],t,top(s,r['pool'],r['back'])) for s,t in r['O'] if [y for _,y in top(s,r['pool'],r['back'])]!=[y[1] for y in t] or any(abs(a[0]-c[0])>1e-4 for a,c in zip(top(s,r['pool'],r['back']),t))]
    print('sales in the window',len(r['pool']),'properties checked',len(r['O']),'mismatches',len(bad),bad[:2],er)
    b.close()
    if bad or er: sys.exit(1)
