"""A made up list of PACS sale types for the tests, in the same shape the county's server sends. Most sales are valid, some are estates, some are missing."""
import base64,datetime,gzip,json,os,random,re,struct
def data():
    t=open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html'),encoding='utf-8').read()
    b=gzip.decompress(base64.b64decode(re.search(r'<script[^>]* id="dat">([^<]*)</script>',t).group(1))); n=struct.unpack('<I',b[:4])[0]; return json.loads(b[4:4+n])
def rows():
    J=data(); R=random.Random(7); F=[{'attributes':{'SaleDate':'08/24/02','SaleType':'VALID SALE','SalePrice':507000,'maxPNumber':'P126344'}}]; nbc=J['w']['nbc']
    for i,t,price,deed,ok,*_ in J['s']:
        if t<19358 or str(nbc[1][nbc[0][i]] or '').startswith('4'): continue   # from 2023, and never homes on leased land
        x=R.random(); k='VALID SALE' if x<.80 else 'ESTATE' if x<.88 else 'OPEN SPACE' if x<.90 else None
        if k: F.append({'attributes':{'SaleDate':(datetime.date(1970,1,1)+datetime.timedelta(t+(1 if x<.02 else 0))).strftime('%m/%d/%y'),'SaleType':k,'SalePrice':price,'maxPNumber':'P%d'%J['id'][i]}})
    return F
