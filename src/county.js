/* ===== The office's own sale types, straight from PACS =====
   The county's map server lists the sales the office has coded, with the sale type from PACS. It holds a sale number, date, price, type, and parcel number. No names.
   The page asks for the whole list, so nothing about the home being looked up is ever sent. When the server cannot be reached, the deed rules decide, as before */
const GIS="https://geo.skagitcountywa.gov/server/rest/services/",PACSQ=GIS+"PortalServiceLayers/PACS_Sales_Data/MapServer/0/query?where=1%3D1&outFields=SaleDate,SaleType,SalePrice,maxPNumber&orderByFields=OBJECTID&returnGeometry=false&f=json";
/* PACS sale types and the short key each one gets here */
const PTY={"VALID SALE":"market","ESTATE":"estate","OPEN SPACE":"open","NEW BUILDING":"new","LEASE, LEASEHOLD":"lease"};
const pacsDay=v=>{ const m=String(v||"").match(/^(\d{1,2})\/(\d{1,2})\/(\d{2}|\d{4})$/); return m?Date.UTC(m[3].length<3?2000+ +m[3]:+m[3],m[1]-1,+m[2])/DAY:0; };
/* rows from the server become [parcel, day, price, type] */
const pacsRows=F=>F.map(f=>f.attributes||f).map(a=>[+String(a.maxPNumber||"").replace(/\D/g,""),pacsDay(a.SaleDate),Math.round(+a.SalePrice||0),String(a.SaleType||"").trim().toUpperCase()]).filter(r=>r[0]&&r[1]&&r[2]>0&&r[3]);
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
