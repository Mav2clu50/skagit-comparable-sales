"""Makes up a petition laid out like the county's online form, saves it as pictures only, and checks what the page reads from it.

    python3 tests/check_petition.py

Every name, address, price, and reason is made up. Needs reportlab, Pillow, and poppler (pdftoppm). Nothing real is used, and no real petition belongs in this folder.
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
    T(40,130,'1.',1); T(60,130,'Account / Parcel Number:'); T(190,130,D['parcel']); T(40,160,'2.',1); T(60,160,'Owner:'); T(100,160,D['name']); T(60,178,'Street Address:'); T(140,178,D['street']); T(60,196,'City, State, Zip Code:'); T(170,196,f"{D['city']} WA {D['zip']} United States")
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
    c.showPage(); T(40,60,'Other issues relevant to your case:',1); c.showPage()
    T(40,60,'5. Power of Attorney',1); T(60,100,'Signed this 22 day of June, 2026'); T(40,160,'7. Description of property',1); T(60,180,'a. Address / location: '+D['addr']); T(60,198,f"b. Lot size (acres): {D['acres']}"); T(60,216,'c. Zoning or permitted use: Residential'); T(60,234,'d. Description of building: House')
    T(40,280,'8. Purchase price of property: $ (If purchased within last 5 years)'); T(60,298,'Date of purchase: 5/15/2006'); T(40,340,'10. Has the property been appraised? No'); T(60,358,'By whom?'); T(60,376,'Appraised value: $'); c.showPage()
    T(40,60,'11. Documentary Evidence Worksheet',1); X=(40,150,330,420,500)
    for x,l in zip(X,('Parcel No.','Address','Land Size','Sale Price','Date of Sale')): T(x,90,l,1,9)
    R=[list(r) for r in D['comps'][:3]]; R[1][0]+=', D10001'
    for i,r in enumerate(R):
        if i%2==0: c.setFillGray(.92); c.rect(36,H-(116+i*20),540,18,fill=1,stroke=0); c.setFillGray(0)
        for x,v in zip(X,r): T(x,111+i*20,str(v).replace('$','').replace(',','') if x==420 else v,0,9)
    c.showPage(); c.save(); subprocess.run(['pdftoppm','-r','150','-png',tmp+'/a.pdf',tmp+'/p'],check=True)
    L=[Image.open(f).convert('RGB') for f in sorted(glob.glob(tmp+'/p-*.png'))]; L[0].save(tmp+'/petition.pdf',save_all=True,append_images=L[1:],resolution=150); return tmp+'/petition.pdf'
# the page may ask for map pictures, house photos, and the county's whole sales list. Nothing from the petition may be in any address it asks for
MAP=re.compile(r'^https://(services\.arcgisonline\.com/ArcGIS/rest/services/World_Topo_Map|geo\.skagitcountywa\.gov/server/rest/services/Basemaps/SkagitBasemap)/MapServer/tile/\d+/\d+/\d+$'); PIC=re.compile(r'^https://classic\.skagitcountywa\.gov/Assessor/Images/PublicImages/\d\d/P\d+\.jpg$')
PACS=re.compile(r'PACS_Sales_Data/MapServer/0/query\?where=1%3D1&outFields=SaleDate,SaleType,SalePrice,maxPNumber&orderByFields=OBJECTID&returnGeometry=false&f=json&resultOffset=\d+&resultRecordCount=2000$')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start(); URL=f'http://127.0.0.1:{srv.server_port}/index.html'; bad=[]
def ck(n,a,b):
    print('ok  ' if a==b else 'FAIL',n,'' if a==b else f'read {a!r}, should be {b!r}'); a==b or bad.append(n)
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
    b=p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {})); g=b.new_page(viewport=dict(width=1440,height=900)); out=[]; er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); g.on('request',lambda r:out.append(r.url) if '127.0.0.1' not in r.url and not r.url.startswith(('data:','blob:')) else None); g.route('**/*skagitcountywa.gov/**',lambda r:r.abort())
    g.goto(URL); g.wait_for_function('()=>window.__app&&__app.S.D.parcels.length>5000'); s=g.evaluate("()=>{const p=__app.S.D.parcels.find((q,i)=>i>3000&&q.use==='Single family'&&q.sf&&q.av>3e5);return {parcel:p.id,av:p.av}}")
    D=dict(parcel=s['parcel'],name='Jane Q. Sample',street='PO Box 55',city='Mount Vernon',zip='98273',addr='1 Made Up Lane',acres='0.25',A=dict(land=150000,imp=s['av']-150000,tot=s['av']),B=dict(land=120000,imp=160000,tot=280000),comps=[['P99999991','12 Nowhere Lane','0.18','$387,400','10/10/2024'],['P99999992','14 Nowhere Lane','0.20','$354,000','7/3/2024'],['P99999993','16 Nowhere Lane','0.30','$300,000','2/2/2025']])
    for r in D['comps']: r[0]='P'+r[0][-6:]
    g.click('#bPkt')
    with g.expect_file_chooser() as f: g.click('[data-d=p]')
    f.value.set_files(make(D,tmp)); g.wait_for_function('()=>__app.pk()&&__app.pk().pet',timeout=120000); r=g.evaluate('()=>{const p=__app.pk();return {base:p.base,name:p.name,mail:p.mail,date:p.petDate,est:p.pet.est,roll:p.roll,agent:p.pet.agent,reason:p.pet.reason,theirs:p.pet.theirs,ps:p.psales.map(q=>[q.parcel,q.also,q.price,q.date]),ev:p.ev.map(e=>e.k)}}')
    ck('parcel',r['base'],s['parcel']); ck('name',r['name'],D['name']); ck('mailing address',r['mail'],'PO Box 55\nMount Vernon, WA 98273'); ck('petition date',r['date'],'2026-06-22'); ck('agent',r['agent'],'Sam Agent'); ck('their estimate',r['est'],D['B']); ck('our value',[int(r['roll'][k]) for k in ('land','imp','tot')],[D['A'][k] for k in ('land','imp','tot')]); ck('reasons',r['reason'].startswith('We ask the Board') and r['reason'].endswith('cannot be developed.'),True)
    ck('sales',r['ps'],[['P999991','',387400,'2024-10-10'],['P999992','D10001',354000,'2024-07-03'],['P999993','',300000,'2025-02-02']]); ck('points to answer',r['ev'],['broker','limit']); ck('nothing sent out',[u for u in out if not(MAP.match(u) or PACS.search(u) or PIC.match(u))],[]); ck('page errors',er,[]); b.close()
assert not bad
