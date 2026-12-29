"""Builds the maker, make/index.html: the page where any assessor's office makes its own copy of the public page.

    python3 src/build.py && python3 src/build.py public
    python3 src/make/build_make.py

It starts from the finished public.html, takes out Skagit's homes and everything that is only true in Skagit, and puts marks where
an office's own name, phone number, seal, links, and homes go. The result is packed inside the maker. Neither live page is changed.

Every change below has to find exactly what it expects. When the public page changes and one no longer fits, the build stops and names it,
so a county's copy can never quietly go out with Skagit's name, phone number, or rules in it.
"""
import base64, gzip, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); src = os.path.dirname(here); root = os.path.dirname(src)
rd = lambda *p: open(os.path.join(*p), encoding="utf-8").read()
t = rd(os.environ.get("PUBLIC", os.path.join(root, "public.html")))
VER = re.search(r'const VER="([^"]*)"', t).group(1)

def sub(old, new, n=1):
    global t
    k = t.count(old)
    if k != n: sys.exit(f"build_make.py: expected {n} of this in public.html and found {k}. Bring the change up to date:\n  {old[:160]}")
    t = t.replace(old, new)
def rex(pat, new, n=1):
    global t
    t, k = re.subn(pat, lambda m: new, t, flags=re.S)
    if k != n: sys.exit(f"build_make.py: expected {n} matches and found {k}. Bring the change up to date:\n  {pat[:160]}")

# ---- the homes
rex(r'(<script[^>]* id="dat">)[^<]*(?=</script>)', '<script type="text/plain" id="dat">@@DATA@@')

# Skagit's homes land in three parts so a phone can search early. A made page holds its homes in one part, which the same code also reads
rex(r'\n<script type="text/plain" id="d\d">[^<]*</script>\s*<script>window\.part_&&part_\(\d\)</script>', "", 3)
sub("const d=await unpackHomes(dat);", 'const d=await unpackHomes(dat); document.body.classList.remove("wait");'); sub("}catch(e){ boot(S.D); toast(", '}catch(e){ document.body.classList.remove("wait"); toast(')

# ---- comments that only describe Skagit
t = re.sub(r"/\*(?:(?!\*/).)*?(?:[Ss]kagit|PACS)(?:(?!\*/).)*\*/", "", t, flags=re.S)

# ---- the top of the page. Marks like @@OFFICE@@ are filled in by the maker, already safe for HTML
rex(r"<title>Comparable Sales, Skagit[^<]*</title>", "<title>Comparable sales, @@PLACE@@</title>")
rex(r'<meta name="claude:search"[^>]*>', "")
sub("sold for in Skagit County, Washington. Looking", "sold for in @@PLACE@@. Looking"); sub('og:site_name" content="Skagit County Assessor"', 'og:site_name" content="@@OFFICE@@"')
sub("Comparable sales from the Skagit County Assessor. Looking", "Comparable sales from @@OFFICE@@. Looking"); rex(r'<meta property="og:image".*?<meta name="twitter:card"[^>]*>', "")   # the picture a texted link shows is Skagit's
sub('<span class="hh">Skagit County</span>', '<span class="hh">@@PLACE@@</span>')
rex(r'alt="Skagit County seal" src="data:image/png;base64,[^"]*"', 'alt="@@SEALALT@@" src="@@SEAL@@"')
sub("<h1>Comparable Sales</h1><span>Skagit County Assessor</span>", "<h1>Comparable Sales</h1><span>@@OFFICE@@</span>")
rex(r'<div class="seg" id="lng"', '<div class="seg" id="lng"@@NOES@@')
rex(r"(?<=</script>)\s*<script>", "\n<script>\n/* what this office filled in on the maker page */\nconst O=@@CFG@@;\n")
t = re.sub(r"1D4F7A", "@@BLUE@@", t)

# ---- words that change with the office
sub("Skagit County seal|Sello del Condado de Skagit\n", "")
sub("Skagit County Assessor|Evaluador del Condado de Skagit\nSkagit County Assessor,|Evaluador del Condado de Skagit,\nSkagit County Assessor, (360) 416-1780.|Evaluador del Condado de Skagit, (360) 416-1780.\n", "")
sub("Skagit County|Condado de Skagit\n", "")
sub("Data from the Skagit County Assessor and Skagit County GIS.|Datos del Evaluador del Condado de Skagit y del departamento GIS del Condado de Skagit.\n", "")
rex(r"\nThese starting weights are a first guess and need testing on real Skagit sales\.\|[^\n]*", "")
rex(r"\nFree downloads from the county turn this into a real Skagit search\.\|[^\n]*", "")
rex(r"\nLoading Skagit homes\|[^\n]*\nLoading Skagit homes\. This takes a few seconds\.\|[^\n]*", "\nLoading homes|Cargando casas\nLoading homes. This takes a few seconds.|Cargando casas. Tarda unos segundos.")
sub("Prototype with real Skagit homes as of {#}.|Prototipo con casas reales de Skagit al $1.\nPrototype with real Skagit homes.|Prototipo con casas reales de Skagit.\n", "Homes and sales as of {#}.|Casas y ventas al $1.\nIn testing. Homes and sales as of {#}.|En prueba. Casas y ventas al $1.\nVersion {#}.|Versión $1.\nVersion {#}, in testing.|Versión $1, en prueba.\n")
sub("weigh each one by how much it has mattered in Skagit sales.", "weigh each one by how much it mattered in home sales in Skagit County, Washington, where this tool was first built.", 2)
t = t.replace("(360) 416-1780", "${O.phone}").replace("+13604161780", "${O.tel}")
sub("<b>Skagit County Assessor</b>", "<b>${O.office}</b>")
sub("<b>Skagit County Assessor, ${O.phone}</b>", "<b>${O.office}, ${O.phone}</b>")
sub("<span>Skagit County Assessor</span>", "<span>${O.office}</span>")
sub('alt="Skagit County seal"', 'alt="${O.office}"')
sub("version ${VER}, prototype".replace("version", "Version"), "Version ${VER}${O.test?\", in testing\":\"\"}", 2)
sub("`Tool version ${VER}, prototype`", "`Tool version ${VER}${O.test?\", in testing\":\"\"}`")
rex(r"`Prototype with real Skagit homes\$\{d\.asof\?` as of (.*?)`:\"\"\}\. \$\{S\.pub\?\"Looking here never changes your value\.\":.*?\}`; \}",
    '`${O.test?"In testing. ":""}Homes and sales as of ${O.asof}. Looking here never changes your value.`; }')
sub("Loading Skagit homes", "Loading homes", 3)
sub("80,000 properties are opening. This takes a few seconds.", "${O.n} properties are opening. This takes a few seconds.")
sub('name:"Skagit County data"', 'name:"Homes"', 2)
sub("the county assessor makes the official determination of assessed value", "the assessor's office makes the official determination of assessed value", 4)
sub('NOTAP="From county records.', 'NOTAP="From our office\'s records.')
sub("comes from county records and real sales.", "comes from our records and real sales.", 2)
sub("We use county records, such as", "We use our own records, such as", 2)
sub(">Any part of the county<", ">Any area<"); sub("Pick a part of the county first", "Pick an area first", t.count("Pick a part of the county first"))
sub('LANG==="es"?"es-US":"en-US",{timeZone:"America/Los_Angeles",', 'LANG==="es"?"es-US":"en-US",{', t.count('LANG==="es"?"es-US":"en-US",{timeZone:"America/Los_Angeles",'))
sub('"January 1, 2026 the home sold', '"January 1, ${O.year} the home sold', 0)
sub("How long before or after January 1, 2026 the home sold.|", "How long before or after January 1, ${O.year} the home sold.|"); sub("1 de enero de 2026", "1 de enero de ${O.year}", 2); sub("January 1, 2026|", "January 1, ${O.year}|")
sub('"How long before or after January 1, 2026 the home sold.', '"How long before or after January 1, "+O.year+" the home sold.')
sub('valueDate:"2026-01-01"', 'valueDate:O.year+"-01-01"')

sub("en las ventas de Skagit.", "en las ventas de casas del condado de Skagit, Washington, donde se creó esta herramienta.")
sub("come from 2,984 Skagit home sales.", "come from 2,984 home sales in Skagit County, Washington.")

# ---- how values are set, appeals, and links. Skagit's answers are not everyone's
rex(r'study:\["Sales ratio study",".*?"\]', 'study:["How values are set",O.how]')
sub('<p>Not from the sales on this page. ${TIPS.study[1]}</p>', '<p>${TIPS.study[1]}</p>')
sub('<b>These sales did not set your value.</b> <span>It comes from a yearly study of many sales.</span>', '<b>How values are set:</b> <span>${O.how}</span>')
sub('A group of similar homes that the Assessor\\\'s Office studies together. Values are updated by neighborhood, so sales from the same one come first.' if "Assessor\\'s Office studies together. Values" in t else "A group of similar homes that the Assessor's Office studies together. Values are updated by neighborhood, so sales from the same one come first.", "A group of similar homes in one area. Sales from the same one come first.")
rex(r'view:\["View","[^"]*"\]', 'view:["View","Shown when the office\'s records note a view."]')
sub(" <span>State law lists what a value can rest on, and an online estimate is not on that list.</span>", "")
rex(r"<p>State law lists what a value can rest on:.*?</p>", "")
rex(r'const DUE_="[^"]*",BOE_="[^"]*";', "const DUE_=O.due;")
rex(r"const LINKS_=`.*?`;", 'const LINKS_=`<div class="sk-pad plinks"><p><b>Next steps</b></p><ul>${O.disagree?`<li><a href="${O.disagree}" target="_blank" rel="noopener">What to do if you disagree with your value</a></li>`:""}${O.appeal||DUE_?`<li>${O.appeal?`<a href="${O.appeal}" target="_blank" rel="noopener">Appeal your value</a>`:"Appeal your value"}${DUE_?`<p class="su">${DUE_}</p>`:""}</li>`:""}<li><button type="button" class="tx" data-a="zil">Why Zillow or Redfin shows a different number</button></li>${O.relief?`<li><a href="${O.relief}" target="_blank" rel="noopener">Exemptions and other ways to lower your taxes</a></li>`:""}</ul></div>`;')
rex(r'const SITE="[^"]*";', "")
sub('<span>Call us, or visit</span> <a href="https://${SITE}/">${SITE}</a>. <span>You can also appeal.</span>', '<span>${O.site?"Call us, or visit":"Call us."}</span> ${O.site?`<a href="${O.site}">${O.site.replace(/^https?:\\/\\/|\\/$/g,"")}</a>.`:""} <span>You can also appeal.</span>')
rex(r'\$\{S\.D\.sample\?"":`<p><a target="_blank" rel="noopener" href="https://classic\.skagitcountywa\.gov/search/Property/\?id=\$\{encodeURIComponent\(p\.id\)\}">', '${!O.prop?"":`<p><a target="_blank" rel="noopener" href="${O.prop.replace("{parcel}",encodeURIComponent(p.id))}">')

# ---- photos: off unless the office has a web address for them
rex(r"const photoURL=id=>`[^`]*`", 'const photoURL=id=>O.photo.replace("{parcel}",encodeURIComponent(id))')
sub(r"&&/^P\d+$/.test(c.id)&&(c.sf>0||c.use===BIG)", "&&!!O.photo&&(c.sf>0||c.use===BIG)", 2)
sub("The one page report has a photo of each home, a map, the prices,", "The one page report has a map, the prices,", 2)
sub("<b>Report language</b> prints it in English or Spanish. Turn <b>Photos</b> off to leave the pictures out. ", '${O.es?"<b>Report language</b> prints it in English or Spanish. ":""}')
rex(r'\$\{`(?=<div class="row"><b>Report language</b>)', '${!O.es?"":`')
sub('$("lng").hidden=!S.pub;', '$("lng").hidden=!O.es;')
sub('${S.pub?`<button data-d="lang"', '${O.es&&S.pub?`<button data-d="lang"')
sub('if(S.pub&&(new URLSearchParams', 'if(O.es&&S.pub&&(new URLSearchParams')

# ---- parcel numbers: any letters, digits, dashes, dots, or spaces, shown just as the office writes them
sub("id:P.map(p=>+p.id.slice(1))", "id:P.map(p=>p.id)"); sub('id:"P"+J.id[i]', "id:J.id[i]")
rex(r'why:ok\?"":"Deed type: "\+\(J\.d\[d\]\?nice\(J\.d\[d\]\):"unknown"\),src:"deed"', 'no:!ok,why:ok?"":J.d[d]?"Kind of sale: "+nice(J.d[d]):"Not marked as a market sale",src:J.rt?"office":"deed"', 2)
sub('if(!deedOn(s.deed,Q)) return "deed"', 'if(s.no) return "deed"')
sub('unver:true,asof:d.asof', 'unver:!O.coded,asof:d.asof'); sub('unver:true,asof:WAIT.asof', 'unver:!O.coded,asof:WAIT.asof'); sub(" pacsStart();", "", 2)
rex(r"  function parcel\(v\)\{.*?\n(?=  function address)", '''  let NK=null; const nk=x=>String(x).toUpperCase().replace(/[^A-Z0-9]/g,"");
  function parcel(v){ const t=nk(v); if(t.length<2||!/\\d/.test(t)) return null; if(!NK) NK=parcels.map(p=>[nk(p.id),p]); const z=t.replace(/^0+/,""),r=NK.filter(k=>k[0].startsWith(t)||(z&&k[0].replace(/^0+/,"").startsWith(z))); r.sort((a,b)=>(b[0]===t)-(a[0]===t)||a[0].length-b[0].length||(a[0]<b[0]?-1:1)); return {how:"",rows:r.slice(0,12).map(([k,p])=>({k:"i",p,ct:town(p)||""}))}; }
''')
sub('const p=IDS.get("P"+W[0]); if(p)', 'const p=((parcel(W[0])||{rows:[]}).rows[0]||{}).p; if(p&&nk(p.id)===nk(W[0]))')
sub("Parcel number, P is optional", "Parcel number", 2); sub("Número de parcela, la P es opcional", "Número de parcela")
sub('q.inputMode=pc&&!one_()?"numeric":"text"', 'q.inputMode="text"')
sub(r"const m=/^#(P\d+)(?:&(.*))?$/.exec(location.hash||\"\")".replace('\\"', '"'), 'const m=/^#([^&]+)(?:&(.*))?$/.exec(location.hash||""); if(m) try{ m[1]=decodeURIComponent(m[1]); }catch(e){}')
sub(r'ids=v=>String(v||"").split(",").filter(i=>/^P\d+$/.test(i)&&PARC(i))', 'ids=v=>String(v||"").split(",").map(i=>{ try{ return decodeURIComponent(i); }catch(e){ return i; } }).filter(i=>PARC(i))')
sub('"#"+[S.base,S.withs.length&&"with="+S.withs.join(","),', '"#"+[encodeURIComponent(S.base),S.withs.length&&"with="+S.withs.map(encodeURIComponent).join(","),')
sub('"sales="+[...S.sel].join(",")', '"sales="+[...S.sel].map(encodeURIComponent).join(",")')
sub(r"const pc=/^p?\s*\d{4,}$/i.test(v)", r"const pc=/\d/.test(v)&&!/[a-z]{3}/i.test(v)")

# ---- "Use my location" works when the office's map came in degrees, because then the page knows where on earth it is
sub("const [x,y]=SP(e.coords.latitude,e.coords.longitude);", "const x=(e.coords.longitude-O.geo[0])*365221.4*Math.cos(O.geo[1]*Math.PI/180),y=(e.coords.latitude-O.geo[1])*364500;")
sub("S.pub&&navigator.geolocation?`", "S.pub&&O.geo&&navigator.geolocation?`"); sub('$("zme").onclick=locate;', '$("zme").onclick=locate; $("zme").hidden=!O.geo;')
sub(" If you are at home, <b>Use my location</b> finds the lot you are on. We do not save where you are.", '${O.geo?" If you are at home, <b>Use my location</b> finds the lot you are on. We do not save where you are.":""}')
sub("if(!B||x<B[0]||x>B[2]||y<B[1]||y>B[3]){", "if(!B||x<B[0]-600||x>B[2]+600||y<B[1]-600||y>B[3]+600){")   # the edges are the middles of the outside lots
sub("You are not in Skagit County right now.", "You are not in the area this page covers right now.", 2); sub("no está en el condado de Skagit.", "no está en el área que cubre esta página.")

# ---- areas, maps, and lists that are only Skagit's
rex(r"const CYCLES=\{.*?\},CYR=\{.*?\},cyOf=p=>p&&\(p\.cy\|\|CYR\[p\.reg\]\)\|\|0;", "const CYCLES={},CYR={},cyOf=()=>0;")
rex(r"  cycles:\{2:\{.*?\}\}\n\};", "  cycles:{}\n};")
rex(r"const BASE=\(\(\)=>\{.*?\n\}\)\(\);", "const BASE={roads:[],towns:[],names:[],hills:[],forks:[],lakes:[],isles:[],out:[],lines:[],tulips:[],river:[],salt:[],box:[0,0,1,1]};")
rex(r"function makeSample\(\)\{.*?\n\}\n", 'function makeSample(){ return {name:"",sample:true,parcels:[],roads:[]}; }\n')
sub("function sketch(c,X,Y,s,P){", "function sketch(){ return; } function sketch0(c,X,Y,s,P){")
sub("if(S.D.sample||(B[0]>1.1e6&&B[2]<1.75e6)){ const q=BASE.box;", "if(false){ const q=BASE.box;")
rex(r"inSkagit=\(\)=>.*?,tilesOn=", "hasTiles=()=>false,tilesOn="); t = t.replace("inSkagit()", "hasTiles()")
rex(r"const TB=\[\{.*?\}\];\n", 'const TB=[{n:"",u:()=>"",a:16,b:19}];\n')
sub(" <b>Street map</b> turns the background map on or off.", "")
rex(r'const GIS="[^"]*",PACSQ=.*?;\n', 'const PACSQ="";\n')
rex(r"async function pacsStart\(\)\{.*?\n(?=function pacsUse)", "")
rex(r"async function pacsGet\(.*?\n", "")
rex(r"const regOf=.*?; \};\n", "const regOf=()=>null;\n")
rex(r'nbKind=c=>\{.*?\};', 'nbKind=()=>"Neighborhoods";'); sub("function nbList(){", "function nbList(){ /* areas come from the office's own file */")
rex(r'r:!o\.c\|\|/\^All County.*?:r,kd:', 'r:r||"All neighborhoods",kd:')
for a, b in ((r"\n[^\n|]*PACS[^\n|]*\|[^\n]*", ""),): t = re.sub(a, b, t)   # Spanish lines for sentences that are never shown
sub("Not coded in PACS", "Not coded by the office"); sub("Not coded as a valid sale in PACS", "Not coded as a valid sale"); sub("PACS does not list it as a valid sale", "The office does not list it as a valid sale")
t = re.sub(r"sales coded Open Space in PACS are used too", "sales coded open space are used too", t); t = re.sub(r"\.replace\(/\\blaconner/g,\"la conner\"\)", "", t)

# ---- the credit
sub("<p>Version ${VER}${O.test", "<p>This page started from the free, open source comparable sales tool by the Skagit County, Washington, Assessor's Office, shared under the MIT license. That office does not run this page or check what is on it.</p><p>Version ${VER}${O.test")

# ---- "the county" is a city, town, or parish somewhere else
sub("PACS could not be reached, so ${int(LK.set)} sales", "${int(LK.set)} sales"); sub("The current county website preset is the exception: it limits sale prices to within 20% of the assessed value.</p>`; open_", "</p>`; open_")
sub("`A sale counts when PACS codes it a valid sale. `", '""')
sub("S.D.unver&&!usePacs()?\"The county's sale list could not be reached, so these sales were checked by deed and price instead.\":\"\",", "")
sub(':"PACS could not be reached, so these are sorted by deed and price."}', ':"These are sorted by kind of sale and price."}')
for a, b in (("across the whole county", "across the whole area"), ("in the whole county", "in the whole area"), ("the whole county", "the whole area"), ("Whole county", "Whole area"), ("whole county", "whole area"), ("across the county", "across the whole area"), ("rest of the county", "rest of the area"),
             ("Any part of the county", "Any area"), ("Part of the county", "Area"), ("The county property page", "The office's property page"), ("Open the county property page", "Open the office's property page"), ("See the county photo", "See the office's photo"), ("County photo", "Office photo"),
             ("The county's land value", "The office's land value"), ("The county homes could not be opened in this browser, so this shows the sample.", "The homes could not be opened in this browser. Try a current version of Chrome, Edge, Safari, or Firefox."), ("From county records.", "From our office's records."),
             ("La ?Conner|Shelter Bay|Swinomish", "All Areas"), ("Mount Vernon Central Area", "-"), ('"All county"', '"All neighborhoods"')):
    if a not in t: sys.exit("build_make.py: nothing says this any more: " + a)
    t = t.replace(a, b)
t = re.sub(r"/\* RCW 84\.40\.038.*?\*/", "", t, flags=re.S)
sub("function boot(D){ const T0", "function boot(D){ if(!D.parcels.length) return; const T0")

# ---- nothing of Skagit's may be left, apart from the credit and where the strengths came from
seen = re.sub(r"base64,[A-Za-z0-9+/=]{200,}", "", t)
for ok in ("home sales in Skagit County, Washington", "casas del condado de Skagit, Washington", "comparable sales tool by the Skagit County, Washington, Assessor's Office"): seen = seen.replace(ok, "")
seen = re.sub(r"/\*.*?\*/", "", seen, flags=re.S)
left = sorted(set(m.group(0) + "  in  " + seen[max(0, m.start() - 60):m.end() + 40].replace("\n", " ") for m in re.finditer(r"[Ss]kagit|416.?1780|Hagen|Mount Vernon|La Conner|Anacortes|Burlington|Sedro|Concrete and|Darrington|State law lists what a value|Board of Equalization|July 1|geo\.|arcgis", seen) if not re.search(r"^[^\n|]*\|", seen[seen.rfind("\n", 0, m.start()) + 1:m.start() + 400].split("\n")[0]) or "kagit" in m.group(0)))
if left: sys.exit("build_make.py: this is still in a county's copy:\n  " + "\n  ".join(left))
marks = sorted(set(re.findall(r"@@[A-Z]+@@", t)))
want = ["@@BLUE@@", "@@CFG@@", "@@DATA@@", "@@NOES@@", "@@OFFICE@@", "@@PLACE@@", "@@SEALALT@@", "@@SEAL@@"]
if marks != sorted(want): sys.exit(f"build_make.py: marks are {marks}")

# ---- the maker page
if "--kit" in sys.argv: open("/tmp/kit.html", "w", encoding="utf-8").write(t)
kit = base64.b64encode(gzip.compress(t.encode(), 9, mtime=0)).decode()
sheet, fonts = rd(src, "skagit-tool-style.css").split("/* Fonts, built in", 1)
io = re.sub(r"/\*(?:(?!\*/).)*\*/", "", rd(src, "io.js"), flags=re.S)
io = io[:io.index("const u16")] + io[io.index("const u16"):io.index("function parseDbf")] + io[io.index("function splitRows"):io.index("const ALIAS=")] + io[io.index("const num="):io.index("const regOf=")] + io[io.index("const goodDeed="):io.index("function readTable")]
pack = rd(src, "pack.js"); a = pack.index("const COLS="); b = pack.index("async function unpackHomes"); pack = re.sub(r"/\*(?:(?!\*/).)*\*/", "", pack[a:b], flags=re.S)
if pack.count("id:P.map(p=>+p.id.slice(1))") != 1: sys.exit("build_make.py: packHomes has changed")
pack = pack.replace("id:P.map(p=>+p.id.slice(1))", "id:P.map(p=>p.id),pub:1,rt:P.coded?1:0")
m = rd(here, "make.html")
for k, v in (("/*FONTS*/", "/* Fonts, built in" + fonts), ("/*STYLE*/", sheet), ("/*IO*/", io), ("/*PACK*/", pack), ("/*MAKE*/", rd(here, "make.js")), ("[[SEAL64]]", base64.b64encode(open(os.path.join(src, "seal.png"), "rb").read()).decode()),
             ("[[KIT]]", kit), ("[[TRY]]", json.dumps(rd(root, "examples", "made-up-county.csv")).replace("</", "<\\/")), ("[[MVER]]", rd(here, "version.txt").strip()), ("[[PVER]]", VER)):
    if k not in m: sys.exit("make.html has no " + k)
    m = m.replace(k, v)
out = os.path.join(root, "make", "index.html"); open(out, "w", encoding="utf-8").write(m); print(out, len(m), "from public page", VER)
