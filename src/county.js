/* ===== The office's own sale types, straight from PACS =====
   The county's map server lists the sales the office has coded, with the sale type from PACS. It holds a sale number, date, price, type, parcel number, and total assessed value. No names.
   The page asks for the whole list, so nothing about the home being looked up is ever sent. When the server cannot be reached, the deed rules decide, as before */
const GIS="https://geo.skagitcountywa.gov/server/rest/services/",PACSQ=GIS+"PortalServiceLayers/PACS_Sales_Data/MapServer/0/query?where=1%3D1&outFields=SaleDate,SaleType,SalePrice,maxPNumber,SumAssessedValueBySaleID&orderByFields=OBJECTID&returnGeometry=false&f=json";
/* PACS sale types and the short key each one gets here */
const PTY={"VALID SALE":"market","ESTATE":"estate","OPEN SPACE":"open","NEW BUILDING":"new","LEASE, LEASEHOLD":"lease"};
const pacsDay=v=>{ const m=String(v||"").match(/^(\d{1,2})\/(\d{1,2})\/(\d{2}|\d{4})$/); return m?Date.UTC(m[3].length<3?2000+ +m[3]:+m[3],m[1]-1,+m[2])/DAY:0; };
/* rows from the server become [parcel, day, price, type, assessed value of everything in the sale] */
const pacsRows=F=>F.map(f=>f.attributes||f).map(a=>[+String(a.maxPNumber||"").replace(/\D/g,""),pacsDay(a.SaleDate),Math.round(+a.SalePrice||0),String(a.SaleType||"").trim().toUpperCase(),Math.round(+a.SumAssessedValueBySaleID||0)]).filter(r=>r[0]&&r[1]&&r[2]>0&&r[3]);
/* the list starts where it is steady. One stray row from years earlier must not make the page think PACS lists those years */
function pacsBook(R){ if(!R||R.length<200) return null; const d=R.map(r=>r[1]).sort((a,b)=>a-b),M=new Map(); for(const r of R){ const a=M.get(r[0]); a?a.push(r):M.set(r[0],[r]); } const y=new Date(d[Math.floor(d.length*.01)]*DAY).getUTCFullYear(); return {M,n:R.length,from:Date.UTC(y,0,1),to:d[d.length-1]*DAY}; }
async function pacsGet(ms=20000){ const R=[],stop=new AbortController(),t=setTimeout(()=>stop.abort(),ms); try{ for(let k=0;k<12;k++){ const j=await (await fetch(`${PACSQ}&resultOffset=${k*2000}&resultRecordCount=2000`,{signal:stop.signal,credentials:"omit",referrerPolicy:"no-referrer"})).json(); if(!j||!Array.isArray(j.features)) throw Error("no list"); R.push(...pacsRows(j.features)); if(!j.exceededTransferLimit) break; } }finally{ clearTimeout(t); } return R; }
/* same parcel, same price, within a week. Of 6,186 matches, 6,183 were on the very same day */
const pacsFind=(B,ids,s)=>{ for(const i of ids) for(const r of B.M.get(+i.slice(1))||[]) if(r[2]===s.price&&Math.abs(r[1]*DAY-s.t)<=7*DAY) return r; return null; };
/* homes on leased land sell as personal property, so PACS does not list them with the other sales */
const leased=p=>/^4[0-4]/.test(p.nbc||"")||/leased land/i.test(p.use||"");
/* s.pt: the PACS sale type. s.pn: PACS lists sales for that time, but not this one */
function pacsMark(P,B){ const seen=new Set(),G=new Map(); let n=0,near=0; for(const p of P) for(const s of p.sales){ if(seen.has(s)) continue; seen.add(s); delete s.pt; delete s.pn; delete s.dn; if(!B||s.src!=="deed") continue; const r=pacsFind(B,s.pk?s.pk.ids:[p.id],s); if(B&&s.t>=B.from&&s.t<=B.to&&!leased(s.pk?s.u:p)) near++; if(r){ s.pt=r[3]; n++; } else if(s.t>=B.from&&s.t<=B.to&&!leased(s.pk?s.u:p)) s.pn=1; if(s.dup){ const k=s.t+"|"+s.price+"|"+(s.deed||""),a=G.get(k); a?a.push(s):G.set(k,[s]); } }
  /* another county's file, or an old one, will not line up with this list. Then the list is not used at all */
  if(n<near*.4){ for(const s of seen){ delete s.pt; delete s.pn; } return 0; }
  /* the same price on the same day on several homes is one sale of several, unless PACS has a sale of its own for every one of them */
  for(const a of G.values()) if(a.length>1&&a.every(s=>s.pt)) for(const s of a) s.dn=1; return n; }
/* ===== Sales the county file no longer holds =====
   The county file keeps one transfer for each parcel, the latest. A deed to a trust or an LLC for $0 after a sale takes the sale's place, and so does a resale. PACS still lists the sale, so it comes from there.
   PACS names one parcel for each sale, even when the sale had several. The assessed value it gives is for everything in the sale, so when that is not this parcel's value, the sale is marked s.part and does not count.
   Returns how many were added, or -1 when the values in the two do not line up, as when one is a year ahead. Then nothing is added, because a sale of several parcels could not be told from a sale of one */
const PARTOFF=.02;
function pacsDrop(P){ for(const p of P) if(p.sales.some(s=>s.add)){ p.sales=p.sales.filter(s=>!s.add); p.sale=p.sales[0]; } }
function pacsAdd(P,B,now=Date.now()){ const ix=new Map(P.map(p=>[p.id,p])),off=(p,r)=>!(p.av>0&&r[4]>0)||Math.abs(r[4]/p.av-1)>PARTOFF,new_=[]; let known=0,same=0,n=0;
  for(const a of B.M.values()) for(const r of a){ const p=ix.get("P"+r[0]),t=r[1]*DAY; if(!p||t<B.from||t>now) continue; const h=p.sales.find(s=>s.price===r[2]&&Math.abs(s.t-t)<=7*DAY); if(!h) new_.push([p,r,t]); else if(!h.pk&&p.av>0&&r[4]>0){ known++; if(!off(p,r)) same++; } }
  if(known<200||same<known*.8) return -1;
  /* the same price within 45 days of a sale PACS already accounts for is that sale entered twice */
  for(const [p,r,t] of new_){ if(p.sales.some(s=>s.pt&&s.price===r[2]&&Math.abs(s.t-t)<=45*DAY)) continue; const s={t,price:r[2],deed:"",ok:false,why:"",src:"deed",exc:"",pt:r[3],add:1}; if(off(p,r)) s.part=1; p.sales=[...p.sales,s].sort((x,y)=>y.t-x.t); p.sale=p.sales[0]; n++; }
  return n; }
