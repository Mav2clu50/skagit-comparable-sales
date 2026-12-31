"""Starts appeal packets from a property alone, the way staff do when the appeal has not come in, then adds a made up petition later.

    python3 tests/check_start.py

It presses the real buttons. The made up petition is the one from check_petition.py. Needs reportlab, Pillow, and poppler. Nothing real is used.
"""
import functools, http.server, os, re, tempfile, threading
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHOTS=os.environ.get('SHOTS'); bad=[]
src=open(os.path.join(ROOT,'tests','check_petition.py'),encoding='utf-8').read(); W={'__file__':os.path.join(ROOT,'tests','check_petition.py')}; exec(src[:src.index('def ck(')],W)  # its made up petition and its small web server
def ck(n,v,note=''):
    print(('ok    ' if v else 'FAIL  ')+n+(f'  {note}' if note else '')); v or bad.append(n)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),W['Q']); threading.Thread(target=srv.serve_forever,daemon=True).start(); URL=f'http://127.0.0.1:{srv.server_port}/index.html'
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
    b=p.chromium.launch(**({'executable_path':os.environ['CHROME']} if os.environ.get('CHROME') else {})); c=b.new_context(viewport=dict(width=1400,height=900)); g=c.new_page(); g.set_default_timeout(120000); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]))
    g.route(re.compile(r'^https?://(?!127\.0\.0\.1)'),lambda r:r.abort())
    def load(): g.goto(URL); g.wait_for_function('()=>window.__app&&__app.S.D.parcels.length>5000'); g.wait_for_timeout(400)
    def shot(n): SHOTS and g.screenshot(path=os.path.join(SHOTS,n+'.png'))
    sales=lambda: g.inner_text('#pksh')
    def sec(k):
        if not g.evaluate("k=>document.querySelector(`.pkrow[data-o=${k}]`).open",k): g.click('#pks_'+k); g.wait_for_timeout(150)
    ids=lambda: g.evaluate('()=>__app.pk().comps.map(e=>e.snap.id)')
    load(); H=g.evaluate("()=>{const A=__app,r=[];for(let i=40;i<A.S.D.parcels.length&&r.length<3;i+=1777){const p=A.S.D.parcels[i];if(p.use!=='Single family'||!p.av||!(p.tsf>900)||!p.lot||!/^\\d/.test(p.addr))continue;A.pick(p.id,false);const k=A.chosen();if(k.length===5)r.push({parcel:p.id,addr:p.addr,av:p.av,acres:(p.lot/43560).toFixed(2)})}return r}"); load()
    a,z,_=H
    # 1. from the box at the top, with no home picked and no appeal
    g.click('#bPkt'); shot('s1_box'); ck('the box offers a property first','Start from a property' in g.inner_text('#dlg')); g.fill('#pkfq',a['parcel']); shot('s2_typed'); g.press('#pkfq','Enter'); g.wait_for_selector('#pkw'); shot('s3_sales')
    ck('a parcel number alone starts a packet',g.evaluate('()=>__app.pk().base')==a['parcel']); ck('it opens with the sales listed','SALES' in sales().upper(),sales()); ck('with five sales',len(ids())==5); ck('it says the appeal is not in yet','not in yet' in g.inner_text('#pks_who'))
    # 2. nothing stops it from printing as a draft
    g.wait_for_timeout(700); shot('s4_check'); t=g.inner_text('#pkneed'); ck('one line for what the appeal will bring','When the appeal comes in: add the taxpayer’s name, mailing address, and BOE number.' in t and t.count('BOE number')==1); ck('a draft can be printed',g.inner_text('#pkw [data-p=print]')=='Print a draft')
    n=g.evaluate("()=>{const f=document.createElement('iframe');f.style.cssText='position:fixed;left:-9999px;width:816px;height:1056px';document.body.append(f);const r=__app.pkPages(f.contentDocument,false),t=f.contentDocument.body.innerText;f.remove();return [r.n,(t.match(/DRAFT, not final/g)||[]).length,/undefined|NaN/.test(t)]}"); ck('every page of it says Draft',n[0]>=4 and n[1]==n[0] and not n[2],str(n))
    sec('who'); shot('s5_petition'); ck('the petition can be added right there',g.is_visible('#pkl [data-p=padd]'))
    # 3. staff work, the page is refreshed, and the petition comes in later
    g.click('#pkl .pksb[data-i="4"]'); g.click('#pkl [data-p=rem]'); g.click('#pkl .pksb[data-i="0"]'); g.click('.pkse.on .pkmin>summary'); g.click('#pkl [data-p=lock]'); sec('who'); g.fill('[data-f=boe]','26-777'); sec('com'); g.fill('[data-f=conTx]','Typed by staff before the appeal.'); g.wait_for_timeout(900); keep=ids(); ck('a sale was removed',len(keep)==4)
    D=dict(parcel=a['parcel'],name='MADE UP OWNER',street='100 Example St',city='MOUNT VERNON',zip='98273',addr=a['addr'],acres=a['acres'])
    cm=g.evaluate("k=>{const A=__app,o=[];for(const p of A.S.D.parcels){const s=p.sales&&p.sales[0];if(!s||!s.ok||k.includes(p.id)||p.use!=='Single family'||s.pk||!/^P/.test(p.id)||p.id.length<6||!/^\\d+ [A-Z]/i.test(p.addr)||p.addr.length>24||s.t<Date.UTC(2025,3,1))continue;o.push([p.id,p.addr,(p.lot/43560||.2).toFixed(2),'$'+s.price.toLocaleString('en-US'),new Date(s.t).toLocaleDateString('en-US',{timeZone:'UTC'})]);if(o.length===5)break}return o}",keep)
    o_=g.evaluate("k=>__app.S.D.parcels.filter((q,i)=>i>3000&&q.use==='Single family'&&q.sf&&!k.includes(q.id)&&/^[1-9]\\d+ [A-Z][a-z]+ [A-Z][a-z]+$/.test(q.addr)).slice(0,6).map(q=>[q.id,q.addr])",keep); m=lambda l,t:dict(land=l,imp=t-l,tot=t); L=round(a['av']*.4)
    D.update(A=m(130000,300000),B=m(120000,280000),N=m(L,a['av']),county=o_[0],mls=[(o_[i][1],o_[i][0],p_,d) for i,p_,d in ((1,455000,'03/25/2026'),(2,466000,'06/11/2026'))],comps=cm)
    pdf=W['make'](D,tmp)
    def add():
        g.evaluate("()=>{document.getElementById('zz')?.remove();const i=document.createElement('input');i.type='file';i.id='zz';document.body.append(i)}"); g.set_input_files('#zz',pdf); g.evaluate("()=>{__app.petStart([document.getElementById('zz').files[0]])}"); g.wait_for_function("()=>__app.pk()&&__app.pk().pet||document.querySelector('#dlg[open] [data-d]')",timeout=180000); g.wait_for_timeout(400)
    load(); add(); k=g.evaluate('()=>{const p=__app.pk();return {base:p.base,boe:p.boe,con:p.conTx,name:p.name,ps:p.psales.length,mine:p.comps.filter(e=>!e.tx).map(e=>e.snap.id),lock:p.comps[0].lock}}'); shot('s6_joined')
    ck('the petition joins the packet staff started, after a refresh',k['base']==a['parcel'] and k['boe']=='26-777' and k['con']=='Typed by staff before the appeal.',str((k['base'],k['boe']))); ck('their sales are the same, and the lock holds',k['mine']==keep and k['lock']); ck('the petition filled in what was blank',k['name'].upper().startswith('MADE UP OWNER') and k['ps']>0,f"{k['name']}, {k['ps']} sales"); ck('it no longer says the appeal is not in','not in yet' not in g.inner_text('#pks_who'))
    g.click('#pkw [data-p=undo]'); ck('undo takes the petition back out',g.evaluate('()=>!__app.pk().pet&&__app.pk().boe')=='26-777')
    # 4. a petition for another home never lands in this packet
    g.evaluate("()=>__app.pkForget()"); load(); g.evaluate("i=>__app.pick(i)",z['parcel']); g.wait_for_timeout(300); shot('s7_home'); g.click('#list [data-a=pkt] >> nth=0'); g.wait_for_selector('#pkw'); ck('the link by the home starts it too',g.evaluate('()=>__app.pk().base')==z['parcel'] and 'SALES' in sales().upper()); sec('who'); g.fill('[data-f=boe]','26-778'); g.wait_for_timeout(700)
    add(); ck('a petition for another home asks first',g.evaluate('()=>__app.pk().base')==z['parcel'] and 'not saved to a file' in g.inner_text('#dlg').lower()); g.click('#dlg [data-d=b]')
    load(); g.click('#bPkt'); g.fill('#pkfq',a['parcel']); g.press('#pkfq','Enter'); ck('after a refresh, a new start warns before it replaces another packet','another packet' in g.inner_text('#dlg').lower() and z['addr'].split(',')[0] in g.inner_text('#dlg')); g.click('#dlg [data-d=o]'); g.wait_for_selector('#pkw'); ck('and opens the one that was there',g.evaluate('()=>[__app.pk().base,__app.pk().boe]')==[z['parcel'],'26-778'])
    # 5. with a home picked, the box starts with it, and offers to open one already started
    g.click('#pkw [data-p=close]'); g.click('#bPkt'); ck('the box opens the one already started',z['addr'].split(',')[0] in g.inner_text('#dlg .ask') and not g.query_selector('#dlg [data-d=h]')); g.click('#dlg [data-d=c]'); g.click('#bPkt'); shot('s8_box_home'); g.click('#dlg [data-d=h]'); ck('one press starts it from the home picked',g.evaluate('()=>__app.pk().base')==z['parcel'] and len(ids())==5)
    # 6. a phone, and a property with no comparables
    g.evaluate("()=>__app.pkForget()"); g.set_viewport_size(dict(width=390,height=844)); load(); g.evaluate("i=>__app.pick(i)",z['parcel']); g.wait_for_timeout(400); shot('p1_home'); ck('no sideways scroll on a phone',g.evaluate('()=>document.documentElement.scrollWidth<=innerWidth&&document.getElementById("list").scrollWidth<=document.getElementById("list").clientWidth+1')); g.click('#list [data-a=pkt] >> nth=0'); g.wait_for_timeout(500); shot('p2_sales'); g.evaluate("()=>document.querySelector('#pkw [data-p=close]').click()"); g.evaluate("()=>{[...document.querySelectorAll('button')].find(b=>b.id==='bMenu'||b.id==='stkM').click()}"); g.click('#dlg [data-d=pkt]'); shot('p3_box'); ck('the box fits a phone',g.evaluate('()=>{const d=document.getElementById("dlg");return d.scrollWidth<=d.clientWidth+1}'))
    g.evaluate("()=>__app.pkForget()"); g.set_viewport_size(dict(width=1400,height=900)); load(); q=g.evaluate("()=>__app.S.D.parcels.find(p=>/ommerc/.test(p.use||'')&&p.av).id"); g.click('#bPkt'); g.fill('#pkfq',q); g.press('#pkfq','Enter'); g.wait_for_selector('#pkw'); ck('a property with no comparables still starts',g.evaluate('()=>__app.pk().base')==q and len(ids())==0)
    ck('no page errors',not er,str(er)); b.close()
print('problems',len(bad)); assert not bad
