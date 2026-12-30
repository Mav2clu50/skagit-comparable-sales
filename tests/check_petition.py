"""Makes up a petition laid out like the county's online form, saves it as pictures only, and checks what the page reads from it.

    python3 tests/check_petition.py

The rows of the sales table are shaded the way the county's form prints them, one parcel number has no P, the box touches the first line, and the packet holds a checklist page, a Notice of Value, a page that runs over, a county parcel printout, and an agent's list of sales. A made up appraisal is added after.
Every name, address, price, and reason is made up. Parcel numbers of real homes are used only so the page can find them. Needs reportlab, Pillow, and poppler (pdftoppm). Nothing real is used, and no real petition belongs in this folder.
"""
import functools, glob, http.server, os, re, subprocess, tempfile, textwrap, threading
from PIL import Image
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H=792
class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.mjs':'text/javascript'}
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(s,*a): pass
def make(D,tmp):
    c=canvas.Canvas(tmp+'/a.pdf',pagesize=(612,792))
    def T(x,y,s,b=0,z=10): c.setFont('Helvetica-Bold' if b else 'Helvetica',z); c.drawString(x,H-y,str(s))
    T(40,40,'Office Use Only',1,9); T(40,56,'Petition:'); T(40,72,'Date Received:'); T(180,44,'Taxpayer Petition to the Skagit County Board of Equalization',1,12); T(180,62,'for Review of Real Property Valuation Determination',1,12)
    c.setLineWidth(1.5); c.line(36,H-122,560,H-122); T(40,130,'1.',1); T(60,130,'Account / Parcel Number:'); T(190,130,D['parcel']); T(40,160,'2.',1); T(60,160,'Owner:'); T(100,160,D['name']); T(60,178,'Street Address:'); T(140,178,D['street']); T(60,196,'City, State, Zip Code:'); T(170,196,f"{D['city']} WA {D['zip']} United States")
    T(60,214,'May we contact you by email: Yes'); T(60,232,'E-mail address: made.up@example.com'); T(60,250,'Daytime Phone No: 360 555 0100'); T(330,250,'Fax No:'); T(60,268,'Name of petitioner or authorized agent:'); T(245,268,'Sam Agent')
    T(40,310,'3.',1); T(60,310,"(a). Assessor's determination of true & fair"); T(330,310,'(b). Your estimate of true & fair')
    for i,(l,k) in enumerate((('Land','land'),('Improvemwnt / Bldgs','imp'),('Total','tot'))):
        for x,o in ((60,'A'),(330,'B')): T(x,332+i*18,l); T(x+120,332+i*18,'$ '+str(D[o][k]))
    T(60,400,'Date the Assessor\u2019s "Change of Value Notice" or other determination notice was mailed: 6/12/2026')
    T(40,424,'NOTE: Under Washington law, you must prove that the assessor\u2019s value is not the true and fair market value.',0,9)
    T(40,446,'4.',1); T(60,446,'Specific reasons why you believe the Assessor\u2019s value does not reflect the true & fair market value.',1)
    y=480
    for par in ('We ask the Board to lower this value. A broker letter dated 5/14/2026 from Pat Example gives an opinion of $350,000.','There is a 50 foot creek setback along the west line that cannot be developed.'):
        for l in textwrap.wrap(par,88): T(60,y,l); y+=15
        y+=10
    c.showPage(); T(40,60,'Other issues relevant to your case:',1); T(60,80,'The road is noisy and this sentence is made up.'); c.showPage(); T(60,60,'This box ran over to a page with no heading of its own.'); T(60,76,'It is still part of what the owner said about the made up road.'); c.showPage()
    T(40,60,'5. Power of Attorney',1); T(60,100,'Signed this 22 day of June, 2026'); T(40,160,'7. Description of property',1); T(60,180,'a. Address / location: '+D['addr']); T(60,198,f"b. Lot size (acres): {D['acres']}"); T(60,216,'c. Zoning or permitted use: Residential'); T(60,234,'d. Description of building: House')
    T(40,280,'8. Purchase price of property: $ (If purchased within last 5 years)'); T(60,298,'Date of purchase: 5/15/2006'); T(40,340,'10. Has the property been appraised? No'); T(60,358,'By whom?'); T(60,376,'Appraised value: $'); c.showPage()
    T(40,60,'11. Documentary Evidence Worksheet',1); X=(40,150,330,420,500)
    for x,l in zip(X,('Parcel No.','Address','Land Size','Sale Price','Date of Sale')): T(x,90,l,1,9)
    R=[list(r) for r in D['comps'][:3]]; R[1][0]+=', D10001'; R[2][0]=R[2][0][1:]
    for i,r in enumerate(R):
        c.setFillGray(.85 if i%2==0 else .62); c.rect(36,H-(116+i*20),540,18,fill=1,stroke=0); c.setFillGray(0)
        for x,v in zip(X,r): T(x,111+i*20,str(v).replace('$','').replace(',','') if x==420 else v,0,9)
    c.showPage()
    # what comes with it
    T(200,60,'NOTICE OF VALUE',1,14); T(60,100,'Assessment Year: 2026'); T(320,100,'Tax Year: 2027'); T(60,120,'PROPERTY IDENTIFICATION #: '+D['parcel'][1:]+' - 0000-000-000-0000'); T(60,140,'Property Address: '+D['addr'].upper()+' MOUNT VERNON WA 98273')
    T(40,200,'1. MARKET VALUATION OF REAL PROPERTY. Real',0,8); O,N=D['A'],D['N']; m=lambda v:f'${v:,}'
    for i,(l,k) in enumerate((('Land:','land'),('Structures:','imp'),('Total:','tot'))): T(300,200+i*14,l,0,9); T(360,200+i*14,m(O[k]),0,9); T(440,200+i*14,l,0,9); T(500,200+i*14,m(N[k]),0,9)
    T(40,262,'2. VALUATION OF REAL PROPERTY IN THE CURRENT',0,8); T(300,262,'Land',0,9); T(440,262,'Land',0,9); c.showPage()
    T(60,60,'TAX RELIEF INFORMATION',1); T(60,90,'DESTROYED PROPERTY: All owners of real property'); c.showPage()
    u=D['county']; T(60,60,'Details for Parcel: '+u[0],1); T(60,90,'Owner Information'); T(60,110,'MADE UP TRUST'); T(60,200,'2025 Values for 2026 Taxes'); T(300,200,'Sale Information'); T(60,220,'Land Market Value'); T(180,220,'$111,000.00'); T(300,220,'Sale Date'); T(420,220,'2026-04-09'); T(300,240,'Taxable Selling Price'); T(420,240,'$512,000.00'); c.showPage()
    T(60,50,'Single Family Multiline',1); y=90
    for a,pid,pr,d in D['mls']: T(60,y,a+', Mount Vernon, WA 98274',1); T(60,y+16,'MLS#: 1234567 Status: S List Price: $999,000'); T(60,y+32,f'Stat Dt: {d} Sold Price: {m(pr)}'); T(60,y+48,'Lot Size: .300 ac Tax ID: '+pid); T(60,y+64,'View: Territorial and more words here for the reader to see'); y+=110
    c.showPage(); c.save(); subprocess.run(['pdftoppm','-r','200','-png',tmp+'/a.pdf',tmp+'/p'],check=True)
    L=[Image.open(f).convert('RGB') for f in sorted(glob.glob(tmp+'/p-*.png'))]; L[0].save(tmp+'/petition.pdf',save_all=True,append_images=L[1:],resolution=200); return tmp+'/petition.pdf'
def appraisal(D,tmp):
    c=canvas.Canvas(tmp+'/appraisal.pdf',pagesize=(612,792)); T=lambda x,y,s:(c.setFont('Helvetica',9),c.drawString(x,H-y,str(s))); T(60,60,'APPRAISAL REPORT'); T(60,90,'Made up for a test of the reader, with nothing real in it'); c.showPage()
    T(60,40,'Uniform Residential Appraisal Report'); T(40,80,'Address'); T(40,100,'Sale Price'); T(40,140,'Date of Sale/Time')
    for i,a in enumerate([D['addr']]+[r[0] for r in D['appr']]): T(130+i*120,80,a)
    for i,r in enumerate(D['appr']): T(270+i*120,100,f'$ {r[1]:,}'); T(255+i*120,140,r[2])
    T(60,700,'my opinion of the market value of the real property that is the subject of this report is'); T(60,714,'$ 333,000 , as of 05/30/2026 , which is the effective date'); c.showPage(); T(60,60,'Photo page with a few words'); c.showPage(); c.save(); return tmp+'/appraisal.pdf'
def state(D,tmp):
    """the state's own form, with each amount in a ruled and shaded box, no parcel number anyone could use, the county's printout at the back, and a typed table of sales"""
    c=canvas.Canvas(tmp+'/s.pdf',pagesize=(612,792))
    def T(x,y,s,b=0,z=10): c.setFont('Helvetica-Bold' if b else 'Helvetica',z); c.drawString(x,H-y,str(s))
    T(200,50,'Taxpayer Petition to the SKAGIT County',1,13); T(200,68,'Board of Equalization for Review of Real Property Valuation Determination',1,10); T(40,90,'Form 64 0075'); T(40,150,'Owner information',1); T(40,180,'Account/Parcel: Lot 5 Made Up Beach'); T(40,205,'Owner: '+D['name']); T(40,230,'Street address: PO Box 55'); T(40,255,'City: Mount Vernon  State: WA  Zip: 98273'); T(57,526,'True & fair value',1,12)
    for x,l,k,d in ((38,"A - Assessor's",'A',115.5),(331,'B -    Your','B',398)):
        T(x+4,553,l,1,9); T(d,553,'determination' if k=='A' else 'estimate',1,9); T(d+(66 if k=='A' else 42),553,'of true & fair value:',1,9); c.setLineWidth(1); c.rect(x,H-660,256,122); xv=165 if k=='A' else 449; c.line(xv-7,H-660,xv-7,H-565)
        for i,(n,q) in enumerate((('Land:','land'),('Improvement/Bldgs:','imp'),('TOTAL:','tot'))):
            y=H-(549+31.5*(i+1)); c.line(x,y+15.5,x+256,y+15.5); T(xv-14-c.stringWidth(n,'Helvetica',9),549+31.5*(i+1)+3,n,0,9); c.setFillGray(.82); c.rect(xv+6,y-7,115,14,fill=1,stroke=0); c.setFillGray(0); T(xv-4,549+31.5*(i+1)+4,'$'); T(xv+7,549+31.5*(i+1)+4,D[k][q],0,9)
    T(40,690,'Date the assessor\u2019s "Change of Value Notice" or other determination notice was mailed: 6/12/2026'); T(40,760,'REV 64 0075 (7/26/23) Page 1',0,8); c.showPage()
    T(40,50,'3  Specific reasons why you believe the assessor\u2019s value does not reflect the true & fair market value.',1); y=80
    for l in ('Zillow shows a much lower number for my home. No improvements were made to the house this year.','My neighbor has a bigger house that is valued lower. Nobody has ever come to inspect it.','Property taxes are too high. The home has a new kitchen.'): T(40,y,l); y+=18
    T(40,160,'Note: Under Washington law, you must prove that the value is not the true and fair market value'); T(40,190,'4  Power of attorney',1); T(40,230,'Signature of taxpayer or agent:                       Date: 6/20/2026'); c.showPage()
    T(40,50,'My list of sales that are like my home, made up for this test',1); y=90
    for a,pid,pr,d in D['tab']: T(40,y,pid[1:]); T(110,y,a.upper()); T(300,y,f'${pr:,}'); T(390,y,d); T(470,y,'0.18'); c.line(36,H-y-6,560,H-y-6); y+=24
    c.showPage(); T(60,60,'Details for Parcel: '+D['parcel'],1); T(60,90,'Owner Information'); T(60,200,'2026 Values for 2027 Taxes'); T(60,220,'Building Market Value'); T(200,220,f"${D['N']['imp']:,}.00"); T(60,236,'Land Market Value'); T(200,236,f"+${D['N']['land']:,}.00"); T(60,252,'Total Market Value'); T(200,252,f"${D['N']['tot']:,}.00"); T(60,300,'Assessment data for improvements is based on exterior inspections and more words'); c.showPage(); c.save()
    subprocess.run(['pdftoppm','-r','200','-png',tmp+'/s.pdf',tmp+'/s'],check=True); L=[Image.open(f).convert('RGB') for f in sorted(glob.glob(tmp+'/s-*.png'))]; L[0].save(tmp+'/state.pdf',save_all=True,append_images=L[1:],resolution=200); return tmp+'/state.pdf'
# the page may ask for map pictures, house photos, and the county's whole sales list. Nothing from the petition may be in any address it asks for
MAP=re.compile(r'^https://(services\.arcgisonline\.com/ArcGIS/rest/services/World_Topo_Map|geo\.skagitcountywa\.gov/server/rest/services/Basemaps/SkagitBasemap)/MapServer/tile/\d+/\d+/\d+$'); PIC=re.compile(r'^https://classic\.skagitcountywa\.gov/Assessor/Images/PublicImages/\d\d/P\d+\.jpg$')
PACS=re.compile(r'PACS_Sales_Data/MapServer/0/query\?where=1%3D1&outFields=SaleDate,SaleType,SalePrice,maxPNumber,SumAssessedValueBySaleID&orderByFields=OBJECTID&returnGeometry=false&f=json&resultOffset=\d+&resultRecordCount=2000$')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start(); URL=f'http://127.0.0.1:{srv.server_port}/index.html'; bad=[]
def ck(n,a,b):
    print('ok  ' if a==b else 'FAIL',n,'' if a==b else f'read {a!r}, should be {b!r}'); a==b or bad.append(n)
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
    b=p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {})); g=b.new_page(viewport=dict(width=1440,height=900)); out=[]; er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); g.on('request',lambda r:out.append(r.url) if '127.0.0.1' not in r.url and not r.url.startswith(('data:','blob:')) else None); g.route('**/*skagitcountywa.gov/**',lambda r:r.abort())
    g.goto(URL); g.wait_for_function('()=>window.__app&&__app.S.D.parcels.length>5000'); s=g.evaluate("()=>{const L=__app.S.D.parcels.filter((q,i)=>i>3000&&q.use==='Single family'&&q.sf&&q.av>3e5&&/^[1-9]\\d+ [A-Z][a-z]+ [A-Z][a-z]+$/.test(q.addr)),n=new Set(),o=[];for(const q of L){const k=q.addr.split(' ')[0];if(!n.has(k)){n.add(k);o.push([q.id,q.addr])}if(o.length>9)break}return {parcel:L[0].id,av:L[0].av,near:o.slice(1)}}")
    D=dict(parcel=s['parcel'],name='Jane Q. Sample',street='PO Box 55',city='Mount Vernon',zip='98273',addr='1 Made Up Lane',acres='0.25',A=dict(land=130000,imp=170000,tot=300000),B=dict(land=120000,imp=160000,tot=280000),N=dict(land=140000,imp=s['av']-140000,tot=s['av']),county=s['near'][0],mls=[(s['near'][i][1],s['near'][i][0],p,d) for i,p,d in ((1,455000,'03/25/2026'),(2,466000,'06/11/2026'))],appr=[(s['near'][i][1],p,d) for i,p,d in ((3,401000,'s05/25;c04/25'),(4,402000,'s07/25;c06/25'),(5,403000,'s10/25;c09/25'))],comps=[['P99999991','12 Nowhere Lane','0.18','$387,400','10/10/2024'],['P99999992','14 Nowhere Lane','0.20','$354,000','7/3/2024'],['P99999993','16 Nowhere Lane','0.30','$300,000','2/2/2025']])
    for r in D['comps']: r[0]='P'+r[0][-6:]
    g.click('#bPkt')
    with g.expect_file_chooser() as f: g.click('[data-d=p]')
    f.value.set_files(make(D,tmp)); g.wait_for_function('()=>__app.pk()&&__app.pk().pet',timeout=120000); r=g.evaluate('()=>{const p=__app.pk();return {base:p.base,name:p.name,mail:p.mail,date:p.petDate,est:p.pet.est,roll:p.roll,agent:p.pet.agent,reason:p.pet.reason,theirs:p.pet.theirs,ny:p.pet.nyear,other:p.pet.other,ps:p.psales.map(q=>[q.parcel,q.also,q.price,q.date]),ev:p.ev.map(e=>e.k)}}')
    ck('parcel',r['base'],s['parcel']); ck('name',r['name'],D['name']); ck('mailing address',r['mail'],'PO Box 55\nMount Vernon, WA 98273'); ck('petition date',r['date'],'2026-06-22'); ck('agent',r['agent'],'Sam Agent'); ck('their estimate',r['est'],D['B']); ck('our value comes from the notice',[int(r['roll'][k]) for k in ('land','imp','tot')],[D['N'][k] for k in ('land','imp','tot')]); ck('last year on the petition',r['theirs'],D['A']); ck('notice year',r['ny'],2026); ck('reasons',r['reason'].startswith('We ask the Board') and r['reason'].endswith('cannot be developed.'),True)
    ck('sales on the worksheet, shaded rows and a missing P',r['ps'][:3],[['P999991','',387400,'2024-10-10'],['P999992','D10001',354000,'2024-07-03'],['P999993','',300000,'2025-02-02']])
    n=s['near']; ck('sales from the county page and the agent list',r['ps'][3:],[[n[0][0],'',512000,'2026-04-09'],[n[1][0],'',455000,'2026-03-25'],[n[2][0],'',466000,'2026-06-11']]); ck('the page that ran over',r['other'].endswith('about the made up road.'),True); ck('points to answer',r['ev'],['cma','broker','limit','loc'])
    k=r['ps']; g.evaluate("()=>{const i=document.createElement('input');i.type='file';i.id='zz';document.body.append(i)}"); g.set_input_files('#zz',appraisal(D,tmp)); g.evaluate("()=>{__app.pk().psales[0].resp='Typed by staff.';return __app.petAdd([document.getElementById('zz').files[0]],true)}")
    a=g.evaluate("()=>{const p=__app.pk(),e=p.ev.find(x=>x.k==='appraisal');return {n:p.psales.length,kept:p.psales[0].resp,name:p.name,ps:p.psales.slice(-3).map(q=>[q.addr,q.price,q.date]),e:[e.v,e.d,e.n,e.b-e.a]}}")
    ck('an appraisal added later',a['e'],[333000,'2026-05-30',3,2]); ck('its sales',a['ps'],[[n[3][1],401000,'2025-05-01'],[n[4][1],402000,'2025-07-01'],[n[5][1],403000,'2025-10-01']]); ck('nothing staff wrote was lost',[a['kept'],a['name'],a['n']],['Typed by staff.',D['name'],len(k)+3])
    # one digit read wrong can be another real home, so the page has to ask
    c=canvas.Canvas(tmp+'/odd.pdf',pagesize=(612,792)); L=['Taxpayer Petition to the Skagit County Board of Equalization','1. Account / Parcel Number: '+n[7][0],'2. Owner: Jane Q. Sample','Street Address: PO Box 55','City, State, Zip Code: Mount Vernon WA 98273 United States','a. Address / location: '+n[6][1],'b. Lot size (acres): 0.25']
    for i,t in enumerate(L): c.drawString(60,700-i*24,t)
    c.save(); g.evaluate("()=>__app.pkForget()"); g.set_input_files('#zz',tmp+'/odd.pdf'); g.evaluate("()=>{__app.petStart([document.getElementById('zz').files[0]])}"); g.wait_for_selector('#dlg [data-d=b]',timeout=60000); t=g.inner_text('#dlg'); ck('asks when the parcel and the address disagree',[n[7][0] in t,n[6][0] in t,g.evaluate('()=>!__app.pk()')],[True]*3)
    # the state's form, with nothing on it that gives the parcel number
    SF=g.evaluate("()=>__app.S.D.parcels.filter((q,i)=>i>3000&&q.use==='Single family'&&q.sf&&q.av>3e5&&/^[1-9]\\d+ [A-Z][a-z]+ [A-Z][a-z]+$/.test(q.addr)&&q.sales.length).slice(20,26).map(q=>[q.id,q.addr,q.sales[0].price,new Date(q.sales[0].t).toISOString().slice(0,10)])"); us=lambda v:f'{int(v[5:7])}/{int(v[8:10])}/{v[:4]}'
    D2={**D,'B':dict(land=125500,imp=161200,tot=286700),'A':D['N'],'tab':[(q[1],q[0],401000+i*1000,us('2025-0%d-11'%(i+3))) for i,q in enumerate(SF)]}
    g.evaluate("()=>{const d=document.getElementById('dlg');d.close()}"); g.set_input_files('#zz',state(D2,tmp)); g.evaluate("()=>{__app.petStart([document.getElementById('zz').files[0]])}"); g.wait_for_selector('#ptid',timeout=90000); ck('suggests the home on the county printout',g.input_value('#ptid'),D['parcel']); g.click('#dlg [data-d=y]'); g.wait_for_function('()=>__app.pk()&&__app.pk().pet')
    q=g.evaluate("()=>{const p=__app.pk();return {est:p.pet.est,th:p.pet.theirs,now:p.pet.now,ps:p.psales.map(x=>[x.parcel,x.price,x.date]),tx:p.comps.filter(e=>e.tx).length,ev:p.ev.map(e=>e.k),r:p.ev.map(e=>[e.k,__app.evResp(e)])}}")
    ck('amounts in the ruled boxes',[q['est'],q['th']],[D2['B'],D['N']]); ck('value on the county printout',q['now'],D['N']); ck('every row of the typed table',q['ps'],[[r[1],r[2],'2025-0%d-11'%(i+3)] for i,r in enumerate(D2['tab'])]); ck('no more than three of theirs go in the grid on their own',q['tx']<=3,True)
    ck('the points they made',sorted(q['ev']),sorted(['list','model','change','assess','visit','tax'])); ck('each point has an answer, and only the inspection date is left to fill in',[k for k,v in q['r'] if '[' in v],['visit'])
    ck('nothing sent out',[u for u in out if not(MAP.match(u) or PACS.search(u) or PIC.match(u))],[]); ck('page errors',er,[]); b.close()
assert not bad
