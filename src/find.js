/* ===== Search. Address and parcel number are separate, chosen by the switch on the search box =====
   An address is split into house number, street, unit and town, so a house number is only ever matched with house numbers.
   When nothing matches as typed, the search relaxes in order: extra words like Ave or N, words run together, spelling, then the nearest house number. */
const FABB={STREET:"ST",AVENUE:"AVE",AV:"AVE",AVN:"AVE",ROAD:"RD",DRIVE:"DR",DRV:"DR",LANE:"LN",PLACE:"PL",COURT:"CT",CRT:"CT",CIRCLE:"CIR",CRCL:"CIR",CI:"CIR",BOULEVARD:"BLVD",BL:"BLVD",BLV:"BLVD",HIGHWAY:"HWY",PARKWAY:"PKWY",TERRACE:"TER",TERR:"TER",TRAIL:"TRL",TR:"TRL",WAY:"WY",ALLEY:"ALY",HEIGHTS:"HTS",NORTH:"N",SOUTH:"S",EAST:"E",WEST:"W",NORTHEAST:"NE",NORTHWEST:"NW",SOUTHEAST:"SE",SOUTHWEST:"SW",MOUNTAIN:"MTN",MOUNT:"MT",SAINT:"ST",FIRST:"1ST",SECOND:"2ND",THIRD:"3RD",FOURTH:"4TH",FIFTH:"5TH",SIXTH:"6TH",SEVENTH:"7TH",EIGHTH:"8TH",NINTH:"9TH",TENTH:"10TH"};
const FSOFT=new Set(["ST","AVE","RD","DR","LN","PL","CT","CIR","BLVD","HWY","PKWY","TER","TRL","WY","ALY","LOOP","N","S","E","W","NE","NW","SE","SW"]),FSR=new Set(["SR","HWY","HIGHWAY","ROUTE","RTE","RT","STATE"]);
const fwords=v=>v.toUpperCase().replace(/['’]/g,"").replace(/[.,;/]/g," ").replace(/([A-Z])-(?=[A-Z])/g,"$1 ").replace(/\b(SR|HWY|RTE)(\d+)\b/g,"$1 $2").split(/\s+/).filter(Boolean),fcan=w=>FABB[w]||w;
/* letters added, dropped, changed or swapped, stopping at m */
function typo(a,b,m){ if(Math.abs(a.length-b.length)>m) return m+1; let p2=null,p=Array.from({length:b.length+1},(_,i)=>i); for(let i=1;i<=a.length;i++){ const c=[i]; let lo=i; for(let j=1;j<=b.length;j++){ let v=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1)); if(p2&&i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1]) v=Math.min(v,p2[j-2]+1); c[j]=v; if(v<lo) lo=v; } if(lo>m) return m+1; p2=p; p=c; } return p[b.length]; }
function makeFind(parcels,town){
  const ST=new Map(),IDS=new Map(),VOC=new Set(),SEEN=new Map();
  for(const p of parcels){ IDS.set(p.id.toUpperCase(),p); const a=(p.addr||"").trim(); if(!a||a==="No street address") continue; let s=a.replace(/[,\s]+$/,""),unit="";
    const n=/^(\d+)[A-Z]?((?:[-/]\d+[A-Z]?)*)(?=\s)/i.exec(s); let lo=null,hi=null; if(n){ lo=hi=+n[1]; for(const x of n[2].match(/\d+/g)||[]) hi=Math.max(hi,+x); s=s.slice(n[0].length).trim(); }
    const u=/[,\s]+(?:(?:UNIT|APT|STE|SUITE|SLIP|SPC|SPACE)\s*#?|#)\s*([A-Z]?-?\d*[A-Z]?)$/i.exec(s); if(u&&u[1]){ unit=u[1].toUpperCase(); s=s.slice(0,u.index); }
    const ct=town(p)||""; let g=SEEN.get(s); if(!g){ const raw=fwords(s),key=raw.map(fcan).join(" "); g=ST.get(key); if(!g){ const toks=raw.map(w=>[w,fcan(w)]); if(/\b(STATE ROUTE|SR|HWY|ROUTE) \d+/.test(key)) for(const w of FSR) toks.push([w,w]); ST.set(key,g={key,names:new Map(),toks,flat:key.replace(/ /g,""),all:[],towns:new Map()}); for(const t of toks) for(const w of t) if(w.length>3&&!/\d/.test(w)) VOC.add(w); } SEEN.set(s,g); }
    g.names.set(s,(g.names.get(s)||0)+1); let tg=g.towns.get(ct); if(!tg) g.towns.set(ct,tg=fwords(ct).flatMap(w=>w==="MOUNT"?[w,"MT"]:[w])); g.all.push({p,lo,hi,unit,ct,g}); }
  const L=[...ST.values()]; for(const g of L) g.name=[...g.names].sort((a,b)=>b[1]-a[1])[0][0];
  const hitTok=(w,last,g)=>{ const c=fcan(w); let best=9; for(const [r,k] of g.toks){ if(r===w||k===c) return 0; if(r.startsWith(w)||k.startsWith(w)) best=Math.min(best,last?1:w.length>1?2:9); } if(best===9&&last&&w.length>2) for(const k in FABB) if(k.startsWith(w)&&g.toks.some(t=>t[1]===FABB[k])) return 1; return best; };
  /* streets where every word fits. A word can also be the town or a unit, which then has to fit the property itself */
  function streets(W,open){ const o=[]; for(const g of L){ let s=0,own=0; const ex=[]; for(let i=0;i<W.length;i++){ const h=hitTok(W[i],open&&i===W.length-1,g); if(h<9){ s+=h; own++; } else ex.push(W[i]); } if(ex.length&&!ex.every(w=>[...g.towns.values()].some(t=>t.some(x=>x.startsWith(w)))||/^[A-Z]?\d+[A-Z]?$/.test(w)||/^(UNIT|APT|WA|98\d{3}|[A-Z])$/.test(w))) continue; o.push({g,s,own,ex}); } return o; }
  const fits=(a,ex)=>ex.every(w=>/^(UNIT|APT|WA|98\d{3})$/.test(w)||(a.g.towns.get(a.ct)||[]).some(x=>x.startsWith(w))||(a.unit&&a.unit.replace(/\W/g,"").startsWith(w)));
  function run(house,W,open){ const nW=W.filter(w=>!/^(UNIT|APT|WA|98\d{3})$/.test(w)),h=String(house),own=x=>x.own; let near=null;
    /* properties on these streets with this house number. A miss is kept in case nothing else turns up */
    const tier=a=>a.lo===null?9:a.lo===house?0:a.hi!==a.lo&&house>a.lo&&house<=a.hi?1:String(a.lo).startsWith(h)?2:9;
    const take=(G,how)=>{ const R=[]; if(house===null){ for(const x of G) for(const a of x.g.all) if(fits(a,x.ex)) R.push([a,x.s]); return R.length?{how,C:R,street:true}:null; }
      let best=9; for(const x of G) for(const a of x.g.all){ const t=tier(a); if(t<9&&fits(a,x.ex)){ R.push([a,x.s,t]); if(t<best) best=t; } } if(best<2||(R.length&&!how)) return {how,R};
      if(!near&&nW.length){ const N=[]; for(const x of G) for(const a of x.g.all) if(a.lo!==null&&fits(a,x.ex)) N.push([a,x.s,3+Math.abs(a.lo-house)/1e6]); if(N.length) near={how:"near",R:N}; } return null; };
    let r=take(streets(W,open).filter(x=>x.own||(house!==null&&!nW.length)||(house!==null&&x.ex.length&&nW.every(w=>x.ex.includes(w)))),""); if(r) return r;
    const w2=W.filter(w=>!FSOFT.has(fcan(w))); if(w2.length&&w2.length<W.length&&(r=take(streets(w2,open).filter(own),"near"))) return r;
    const f=W.map(fcan).join(""),f2=w2.join(""); if(f.length>3&&(r=take(L.filter(g=>g.flat.startsWith(f)||(f2.length>3&&g.flat.includes(f2))).map(g=>({g,s:1,own:1,ex:[]})),""))) return r;
    const alt=W.map(w=>{ if(w.length<4||/\d/.test(w)||(VOC.has(w)&&house===null)||FABB[w]) return [w]; const m=w.length>6?2:1; let b=m+1,o=[]; for(const v of VOC){ if(v===w) continue; for(const t of open&&v.length>w.length?[v,v.slice(0,w.length),v.slice(0,w.length+1)]:[v]){ const d=typo(w,t,m); if(d<b){ b=d; o=[v]; } else if(d===b&&d<=m&&!o.includes(v)) o.push(v); } } return VOC.has(w)?[w,...o.slice(0,20)]:o.length?o.slice(0,40):[w]; });
    if(alt.some((a,i)=>a.length>1||a[0]!==W[i])){ const one=new Map(); let combos=[[]]; for(const a of alt) combos=combos.flatMap(c=>a.map(x=>[...c,x])).slice(0,80); for(const c of combos) for(const k of [c,c.filter(w=>!FSOFT.has(fcan(w)))]) for(const x of streets(k,false)) if(x.own&&!one.has(x.g.key)) one.set(x.g.key,x); if(r=take([...one.values()],"spell")) return r; }
    return near; }
  const row=a=>({k:"p",p:a.p,ct:a.ct}),alpha=(a,b)=>a.g.name.localeCompare(b.g.name);
  /* many properties can share one address, such as a park. They become one line that opens */
  function fold(A,max){ const M=new Map(),k=a=>a.lo+"|"+a.g.key+"|"+a.ct+"|"+a.unit; for(const a of A) M.set(k(a),[...(M.get(k(a))||[]),a]); const o=[],seen=new Set(); for(const a of A){ const x=M.get(k(a)); if(x.length>3){ if(seen.has(x)) continue; seen.add(x); o.push({k:"a",name:a.p.addr.replace(/[,\s]+$/,""),ct:a.ct,list:x.map(row)}); } else o.push(row(a)); if(o.length>=max) break; } return o; }
  function parcel(v){ const t=v.toUpperCase().replace(/[\s-]/g,""),m=/^([A-Z]?)(\d{2,})$/.exec(t); if(!m) return null; const pre=m[1]||"P",one=IDS.get(pre+m[2]),o=one?[one]:[]; const r=[]; for(const p of parcels) if(p!==one&&p.id.toUpperCase().startsWith(pre+m[2])) r.push(p); r.sort((a,b)=>a.id.length-b.id.length||(a.id<b.id?-1:1)); return {how:"",rows:[...o,...r.slice(0,12-o.length)].map(p=>({k:"i",p,ct:town(p)||""}))}; }
  function address(v){ if(/^\s*P\s*\d{3,}\s*$/i.test(v)) return parcel(v); const open=!/\s$/.test(v),W=fwords(v).map(w=>/^\d+[-]\d+$/.test(w)?w.split("-")[0]:w); if(!W.length) return {rows:[]};
    const isN=w=>/^\d{1,6}[A-Z]?$/.test(w),tries=[]; W.forEach((w,i)=>{ if(isN(w)&&!(i&&FSR.has(W[i-1]))&&!/^98\d{3}$/.test(i?w:"")) tries.push([parseInt(w),W.filter((_,j)=>j!==i)]); }); tries.push([null,W]); let r=null,near=null; for(const [h,w] of tries){ if(h===null&&!w.length) continue; const x=run(h,w,open&&(h===null||w.length>0)); if(x&&x.how==="near"){ near=near||x; continue; } if(x&&!(x.street&&x.how==="spell"&&near)){ r=x; break; } } r=r||near; let out;
    if(!r) out={how:"",rows:[]};
    else if(r.street){ const M=new Map(); for(const [a,s] of r.C){ const k=a.g.key+"|"+a.ct,x=M.get(k); if(x) x.A.push(a); else M.set(k,{a,s,A:[a]}); } const S=[...M.values()].sort((x,y)=>x.s-y.s||y.A.length-x.A.length); const num=A=>A.sort((a,b)=>(a.lo??1e9)-(b.lo??1e9)||(b.p.sf>0)-(a.p.sf>0)||(a.p.id<b.p.id?-1:1));
      out=S.length===1?{how:r.how,rows:fold(num(S[0].A),250)}:{how:r.how,rows:S.slice(0,12).map(x=>x.A.length===1?row(x.A[0]):{k:"s",name:x.a.g.name,ct:x.a.ct,n:x.A.length,rows:()=>fold(num(x.A),250)})}; }
    else out={how:r.how,rows:fold(r.R.sort((x,y)=>Math.min(x[2],3)-Math.min(y[2],3)||x[1]-y[1]||x[2]-y[2]||(y[0].p.sf>0)-(x[0].p.sf>0)||String(x[0].lo).length-String(y[0].lo).length||(x[2]===2?x[0].lo-y[0].lo:0)||alpha(x[0],y[0])||(x[0].p.id<y[0].p.id?-1:1)).map(t=>t[0]),12)};
    /* a long number alone may be a parcel number typed on the wrong side of the switch */
    if(W.length===1&&/^\d{5,}$/.test(W[0])){ const p=IDS.get("P"+W[0]); if(p) out.rows=[...out.rows.slice(0,11),{k:"i",p,ct:town(p)||""}]; }
    return out; }
  return (v,by)=>{ if(by==="parcel"){ const r=parcel(v); return r||(/[A-Z]{3}/i.test(v)?address(v):{how:"",rows:[]}); } return address(v); };
}
