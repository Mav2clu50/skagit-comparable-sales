"""Checks the sales that come from the PACS list because the county file no longer holds them.

    python3 src/build.py && python3 src/build.py public
    python3 tests/check_added.py

A later transfer takes a sale's place in the county file. Here some real sales are taken out of the made up PACS list's own homes and put back the way PACS would list them,
next to resales, sales of several parcels, the same sale entered twice, and values that do not line up. Needs Playwright with Chrome. Set CHROME to its path if it is not found.
"""
import datetime,json,os,sys
from playwright.sync_api import sync_playwright
from made_up_pacs import data,rows
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad=[]
def ok(n,v,note=''):
    print(('ok    ' if v else 'FAIL  ')+n+(f'  {note}' if note!='' else '')); v or bad.append(n)
J=data(); AV={f'P{i}':v for i,v in zip(J['id'],J['c']['av'])}; HAS={J['id'][s[0]] for s in J['s']}
row=lambda i,d,p,t='VALID SALE',av=None:{'attributes':{'SaleDate':d,'SaleType':t,'SalePrice':p,'maxPNumber':i,'SumAssessedValueBySaleID':AV[i] if av is None else av}}
BASE=rows()
for f in BASE: f['attributes']['SumAssessedValueBySaleID']=AV.get(f['attributes']['maxPNumber'],0) or 0
HOUSE=[f'P{J["id"][k]}' for k in range(J['n']) if J['id'][k] not in HAS and (J['c']['sf'][k] or 0)>0 and (J['c']['av'][k] or 0)>300000 and (J['c']['yb'][k] or 0)<2020]
h=HOUSE[5:3000:400]; far=(datetime.date.today()+datetime.timedelta(40)).strftime('%m/%d/%y')
SKY='P59626'   # its April 2026 sale comes with the county's sales file since December 30, 2026. Before, only PACS had it
P=lambda i:int(AV[i]*1.05)
held=next(f['attributes'] for f in BASE[1:] if f['attributes']['SaleType']=='VALID SALE' and f['attributes']['SaleDate'].endswith('/25') and (AV.get(f['attributes']['maxPNumber']) or 0)>300000)
hd=datetime.datetime.strptime(held['SaleDate'],'%m/%d/%y'); hid=held['maxPNumber']
EXTRA=[row(SKY,'04/23/26',2250000),row(h[0],'06/01/25',P(h[0]),'ESTATE'),row(h[1],'06/02/25',P(h[1]),av=AV[h[1]]*2),row(h[2],'06/03/25',P(h[2])),row(h[2],'06/20/25',P(h[2])),
  row(h[3],'06/04/25',P(h[3])),row(h[3],'02/04/26',P(h[3])+50000),row(h[4],far,P(h[4])),row(h[5],'06/05/25',P(h[5]),av=AV[h[5]]*1.01),
  row(h[6],'06/07/25',P(h[6])),row(hid,(hd-datetime.timedelta(400)).strftime('%m/%d/%y'),held['SalePrice']-20000),row(hid,(hd+datetime.timedelta(20)).strftime('%m/%d/%y'),held['SalePrice'])]
GET="""I=>{const A=__app,ix=new Map(A.S.D.parcels.map(p=>[p.id,p]));return Object.fromEntries(I.map(i=>[i,ix.get(i).sales.map(s=>({d:new Date(s.t).toISOString().slice(0,10),p:s.price,ok:s.ok,wk:s.wk||'',add:!!s.add}))]))}"""
ALL="()=>{let n=0,k=0,pk=0;for(const p of __app.S.D.parcels){if(p.sale!==p.sales[0]&&!p.sales.includes(p.sale)&&p.sales.length)pk++;for(const s of p.sales){n++;if(s.add)k++}}return [n,k,pk]}"
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {}))
    def page(f,feats):
        x=b.new_context(); g=x.new_page(); g.er=[]; g.on('pageerror',lambda e:g.er.append(str(e)[:200])); g.set_default_timeout(200000)
        g.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:','blob:')) else r.abort())
        if feats is not None: g.route('**/PACS_Sales_Data/**',lambda r:r.fulfill(status=200,headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps({'features':feats})))
        g.goto('file://'+os.path.join(root,f)); g.wait_for_function("()=>window.__app&&__app.S.D&&__app.S.D.parcels.length>5000&&(__app.PBS()==='on'||__app.PBS()==='off')"); g.wait_for_timeout(1500); return g
    top="()=>{__app.pick('P59589');return __app.chosen().map(r=>r.c.id)}"
    for f in ('index.html','public.html'):
        off=page(f,None); n0=off.evaluate(ALL); ok(f+': with no PACS list nothing is added',n0[1]==0); ok(f+': and P59626 is offered for P59589 from the sales file alone',SKY in off.evaluate(top)); off.context.close()
        g=page(f,BASE+EXTRA); a=g.evaluate(ALL); S=g.evaluate(GET,[SKY,*h,hid]); own=lambda i:[s for s in S[i] if s['add']]
        ok(f+': every other sale is still there',a[0]-a[1]==n0[0],a); ok(f+': every property points at one of its own sales',a[2]==0)
        ok(f+': a sale already in the file is not added again',[(s['d'],s['p'],s['ok'],s['add']) for s in S[SKY] if s['d']>'2023']==[('2026-04-23',2250000,True,False)],S[SKY])
        ok(f+': a sale only PACS has is added and counts',[(s['d'],s['p'],s['ok']) for s in own(h[6])]==[('2025-06-07',P(h[6]),True)],S[h[6]])
        ok(f+': and it is offered for P59589',SKY in g.evaluate(top),g.evaluate(top))
        ok(f+': an estate comes in as an estate and does not count',[(s['ok'],s['wk']) for s in own(h[0])]==[(False,'pacs')])
        ok(f+': a sale worth more than the parcel is set aside',[(s['ok'],s['wk']) for s in own(h[1])]==[(False,'part')])
        ok(f+': the same sale entered twice comes in once',len(own(h[2]))==1)
        ok(f+': a home that sold twice has both, newest first',[s['d'] for s in own(h[3])]==['2026-02-04','2025-06-04'])
        ok(f+': a sale dated in the future is left out',not own(h[4]))
        ok(f+': a value within 2 percent is the same parcel',[s['ok'] for s in own(h[5])]==[True])
        ok(f+': an older sale joins the one on file, a second entry of that one does not',len(own(hid))==1 and own(hid)[0]['p']==held['SalePrice']-20000,S[hid])
        n1=a; g.evaluate("()=>{__app.pacsUse(__app.PB());__app.pacsUse(__app.PB())}"); ok(f+': reading the list again changes nothing',g.evaluate(ALL)==n1)
        ok(f+': no errors',not g.er,g.er); g.context.close()
        w=[{'attributes':{**x['attributes'],'SumAssessedValueBySaleID':x['attributes']['SumAssessedValueBySaleID']*(1.03+.001*(k%90))}} for k,x in enumerate(BASE+EXTRA)]
        g=page(f,w); a=g.evaluate(ALL); ok(f+': when the values are from another year nothing is added',a==[n0[0],0,0],a); g.context.close()
    b.close()
print('\nAll good.' if not bad else f'\n{len(bad)} failed.'); sys.exit(bool(bad))
