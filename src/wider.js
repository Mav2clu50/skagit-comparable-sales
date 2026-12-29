/* ===== Looking further. The public page only =====
   Most people should find something. When fewer than five close matches sold in the usual dates, the page keeps the close ones and fills the rest one step at a time.
   The order was tested on real sales. An older sale of a home that is truly alike came closer to the real price than a recent sale of one that is less alike, so time goes first.
   Prices and assessed values never decide how far it looks, and nothing already picked is taken out */
const RES=["Single family","2 to 4 units","Condo","Manufactured home","Manufactured home on leased land","Cabin or recreation","Residential land"],LEASED="Manufactured home on leased land";
const bare=p=>!!p&&!(liv(p)>0);
/* why this page does not offer comparables for a property, or nothing. Homes and home sites only */
function noCmp(p){ if(!S.pub||!p) return ""; if(p.use===BIG) return "big"; if(p.use===OPEN) return bare(p)?"farm":""; if(!RES.includes(p.use)) return "kind"; return bare(p)&&!LOTS.includes(p.use)?"size":""; }
const NOC={big:"<b>Please call us about this one.</b> Properties with 5 or more units differ too much for this tool to pick fair comparables. Our office is glad to go over the value with you.",
 kind:"<b>Please call us about this one.</b> This page compares homes and home sites. This property is another kind, so sales of homes would not be a fair comparison. Our office is glad to go over the value with you.",
 farm:"<b>Please call us about this one.</b> This is farm, open space, or timber land with no home on it. This page compares homes and home sites. Our office is glad to go over the value with you.",
 size:"<b>Please call us about this one.</b> Our records do not show a living area here, so there is nothing to match it with. Our office is glad to go over the value with you."};
/* kinds of property close enough to stand in for each other when nothing else is left */
const KIN={"Single family":["Residential land",OPEN,"Cabin or recreation"],[OPEN]:["Single family","Residential land","Manufactured home","Cabin or recreation"],"Manufactured home":["Single family","Cabin or recreation",OPEN],"Cabin or recreation":["Single family","Residential land","Manufactured home"],"2 to 4 units":["Single family"],"Residential land":["Single family","Cabin or recreation","Manufactured home",OPEN],Condo:["Single family"]};
/* the steps, in order. Each one keeps what the last one allowed */
function further(s){ const L=eff(S.cfg,s).limits,A={sizePct:Math.max(L.sizePct,40),ageYrs:Math.max(L.ageYrs,60),lotX:Math.max(L.lotX,10),qualSteps:L.qualSteps+1,condSteps:L.condSteps+1},B={sizePct:75,ageYrs:250,lotX:40,qualSteps:6,condSteps:6},kin=KIN[s.use]&&{kin:KIN[s.use],lim:A,ms:45},far={lim:B,ms:45};
  return [{per:"24"},{per:"60"},{lim:A},...(s.use==="Single family"&&!bare(s)?[far,kin]:[kin,far]),s.wf===1&&{lim:{dry:true},ms:40},{lim:{lotX:1e9,sizePct:150},ms:20}].filter(Boolean); }
/* fills the list up to five. Notes on each added sale say what makes it a wider match */
function reach(t){ const s=S.subj,N=S.cfg.count||5; S.sx=null; if(!S.pub||S.mode!=="sale"||!s||noCmp(s)||t.length>=N) return t;
  const base=CF(),w0=window_(),out=[...t],got=new Set(out.map(r=>r.c.id)),acc={per:null,lim:{},ms:base.minScore,kin:null},why={}; let used=null;
  const sidesOf=s.av>0?[r=>r.c.sale.price>=s.av,r=>r.c.sale.price<=s.av]:[];
  const note_=c=>{ const g=gate(s,c,{...base.limits,sameUse:false,water:false},"sale",S.cfg.valueDate),o=[]; if(c.sale.t<w0[0]) o.push("older sale"); else if(c.sale.t>w0[1]) o.push("later sale"); if(!sameKind(s,c,base.limits)&&!(bare(s)&&bare(c))) o.push("another kind of property"); if(s.wf===1&&c.wf!==1) o.push("not on the water"); if(!c.ownSale&&(g&&g!=="self"&&g!=="use"&&g!=="water"||Math.round(score(s,c,base).score)<base.minScore)) o.push("less alike"); return o; };
  for(const q of further(s)){ if(out.length>=N) break;
    if(q.per){ if(S.perSet||S.per==="custom"||S.per!=="v9"&&+q.per<=+S.per) continue; acc.per=q.per; } if(q.lim) Object.assign(acc.lim,q.lim); if(q.kin) acc.kin=q.kin; if(q.ms) acc.ms=Math.min(acc.ms,q.ms);
    S.sx={per:acc.per,lim:{...acc.lim},ms:acc.ms,kin:acc.kin}; const E=CF(),mi=E.limits.far||1e9,r=rank(s,pool_(),E,S.where==="auto"?"all":S.where),nb=x=>s.nb&&x.c.nb===s.nb?0:1,rk=x=>(unitDiff(s,x.c)?4:0)+(farOff(s,x.c,mi)?2:0)+(q.per?nb(x):0),n0=out.length;
    if(r.own&&!got.has(r.own.c.id)&&!whyOut(r.own.c)){ out.unshift(r.own); got.add(r.own.c.id); why[r.own.c.id]=note_(r.own.c); }
    const C=r.list.filter(x=>Math.round(x.score)>=acc.ms&&!got.has(x.c.id)&&!S.gone.has(x.c.id)&&!whyOut(x.c)).map((x,i)=>[rk(x),i,x]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).map(x=>x[2]);
    while(out.length<N&&C.length){ const W=sidesOf.filter(f=>!out.some(f)); let i=0; if(W.length&&W.length>=N-out.length) for(const f of W){ const k=C.findIndex(f); if(k>=0){ i=k; break; } } const x=C.splice(i,1)[0]; out.push(x); got.add(x.c.id); why[x.c.id]=note_(x.c); }
    if(out.length>n0) used=S.sx; }
  if(!used){ S.sx=null; return t; }
  const has_=f=>out.some(f),P=s.av>0?!has_(sidesOf[0])?"up":!has_(sidesOf[1])?"dn":"":"";
  S.sx={...used,why,near:t.length,n:out.length,br:s.av>0?{miss:P,alt:null}:null,ln:null}; return out; }
/* the note a sale carries when it came from the wider search */
const sxNote=c=>{ const w=S.pub&&S.sx&&S.sx.why[c.id]; return w?w.length?"Wider search: "+w.join(", "):"Wider search":""; };
/* what the page says over the list */
function pickText(n){ const x=S.sx; if(!n) return "Choose sales from the list below, from the map, or by address."; if(S.mine) return "These are the sales you chose. Add or remove any of them.";
  if(!x) return fv("These are the most similar sales. We try to include one above and one below the assessed value, so you see both sides."); if(!x.near) return "Nothing close to this has sold lately, so we looked further. These sales are from other dates or less alike. They are a starting point, not a close match."; return `${x.near} of these ${x.near===1?"is a close match":"are close matches"}. We looked further to fill the list, so the rest are from other dates or less alike.`; }
function sumText(ch){ const v=ch.map(r=>r.c.sale.price); if(!v.length) return ""; return v.length===1?`This sale was ${usd(v[0])}.`:`These ${v.length} sales run from ${usd(Math.min(...v))} to ${usd(Math.max(...v))}. The middle price is ${usd(median(v))}.`; }
const NOTAP="From county records. Not an appraisal, and not an official determination of value.";
/* a sale whose price runs against its direction. Said once, on the sale that stands out */
function oddOne(r,ch){ if(r.own||ch.length<3) return 0; const D=ch.filter(x=>!x.own).map(x=>[(leanOf(x.c)||{d:0}).d,x.c.sale.price]),l=leanOf(r.c),p=r.c.sale.price,m=median(D.map(x=>x[1])); if(!l||!l.d) return 0; return l.d>0?p<m*.95&&D.some(x=>x[0]<0&&x[1]>p*1.05)?-1:0:p>m*1.05&&D.some(x=>x[0]>0&&x[1]<p*.95)?1:0; }
/* homes that share one street address, such as a park or a condo, need more than the address to tell them apart */
let SHR=null; const shared=p=>{ if(!SHR||SHR.d!==S.D){ const m=new Map(); for(const x of S.D.parcels) if(x.use===LEASED||x.use==="Condo"||x.use==="Manufactured home") m.set(x.addr,(m.get(x.addr)||0)+1); SHR={d:S.D,m}; } return (p.use===LEASED||p.use==="Condo"||p.use==="Manufactured home")&&SHR.m.get(p.addr)>1; },which_=p=>[`<span>${esc(p.id)}</span>`,liv(p)&&`<span>${int(liv(p))} sq ft</span>`,p.yb&&`<span>built ${p.yb}</span>`].filter(Boolean).join(", ");
/* a property with no home on it is not called a home */
const plainW=h=>S.pub&&S.subj&&bare(S.subj)&&LANG==="en"?h.replace(/This home/g,"This property").replace(/this home/g,"this property"):h;
/* ----- a link for each home. It rides after the # sign, which the browser keeps to itself and never sends to a server ----- */
let LINKED=null,LNKON=false;
const linkOf=()=>!S.subj?"":"#"+[S.base,S.withs.length&&"with="+S.withs.join(","),S.perSet&&"dates="+(S.per==="custom"?`${S.F.from||""}_${S.F.to||""}`:S.per),S.mine&&"sales="+[...S.sel].join(",")].filter(Boolean).join("&");
/* ----- the Back button on a phone. An open window, and the map, each take one step in the history, so Back closes them and keeps the home -----
   OV holds what is open. When a person closes it with a button instead, its step is taken back out, and SKIP says that step was ours */
const OV=[]; let SKIP=0;
function ovOpen(k){ if(!S.pub||!phone()||OV.includes(k)) return; try{ history.pushState({ov:k},"",location.href); OV.push(k); }catch(e){} }
function ovClose(k){ const i=OV.indexOf(k); if(i<0) return; OV.splice(i,1); SKIP++; history.back(); }
function onBack(){ if(!S.pub) return; if(SKIP){ SKIP--; toLink(); return; } const k=OV.pop(); if(k){ k==="dlg"?dlg.close():mapv(false); toLink(); return; } if(LNKON){ if(dlg.open) dlg.close(); fromLink(); } }
function toLink(){ if(!S.pub||!LNKON||SKIP) return; const h=linkOf(); if(h===(location.hash||"")) return; try{ let go=S.base&&S.base!==LINKED?"pushState":"replaceState"; if(go==="pushState"&&OV.length){ go="replaceState"; OV.length=0; } LINKED=S.base; history[go](null,"",h||location.pathname+location.search); }catch(e){ LNKON=false; } }
function fromLink(){ if(!S.pub) return false; const m=/^#(P\d+)(?:&(.*))?$/.exec(location.hash||""); LNKON=false; try{ if(!m||!PARC(m[1])){ if(S.subj) clearHome(); return false; }
  const o=Object.fromEntries((m[2]||"").split("&").map(x=>x.split("="))),ids=v=>String(v||"").split(",").filter(i=>/^P\d+$/.test(i)&&PARC(i)).slice(0,20),d=o.dates||""; S.perSet=false; S.per=pubPer(HOUSE.per); delete S.F.from; delete S.F.to;
  if(["v9","12","24"].includes(d)){ S.per=d; S.perSet=true; } else if(/^(\d{4}-\d\d-\d\d)?_(\d{4}-\d\d-\d\d)?$/.test(d)&&d!=="_"){ const [a,b]=d.split("_"); S.per="custom"; S.perSet=true; if(a) S.F.from=a; if(b) S.F.to=b; }
  pick(m[1],false); const w=ids(o.with); if(w.length){ setSub(m[1],w); S.sel.clear(); retop(); } if("sales" in o){ S.sel=new Set(ids(o.sales).filter(i=>UN(i)&&UN(i).sale).slice(0,10)); S.mine=true; } refresh(); fit([S.subj,...chosen().map(r=>r.c)]); return true; }finally{ LINKED=S.base; LNKON=true; } }
async function share(){ toLink(); const url=location.href,t=`Comparable sales for ${lab_()}`; try{ if(phone()&&navigator.share){ await navigator.share({title:t,url}); return; } await navigator.clipboard.writeText(url); toast("Link copied. It opens this home with these sales."); }catch(e){ if(e&&e.name==="AbortError") return; open_("Link to this home",`<p>Copy this address to come back to this home, or to send it to someone.</p><input type="text" readonly id="shr" aria-label="Link to this home" value="${esc(url)}">`,true); $("shr").select(); } }
/* what the person can undo when their own choices leave the list short */
function pubLoosen(){ const o=[]; if(S.poly) o.push({t:"Clear the area",f:()=>{ S.poly=null; }}); if(S.inView) o.push({t:"Look past the edge of the map",f:()=>{ S.inView=false; }}); if(nF()) o.push({t:"Clear my filters",f:()=>{ S.F={from:S.F.from,to:S.F.to}; }}); if(S.where!=="auto") o.push({t:"Look beyond this area",f:()=>{ S.where="auto"; }}); if(S.perSet) o.push({t:"Let the page choose the dates",f:()=>{ S.perSet=false; S.per=pubPer(HOUSE.per); delete S.F.from; delete S.F.to; }}); return o; }
/* RCW 84.40.038: July 1, or 30 days after the notice, whichever is later. The Board counts from the date on the notice */
const DUE_="The deadline is July 1 or 30 days after the date on your value notice, whichever is later.",BOE_="https://www.skagitcountywa.gov/government/boards-and-committees/board-of-equalization/";
const LINKS_=`<div class="sk-pad plinks"><p><b>Next steps</b></p><ul><li><a href="https://www.skagitcountywa.gov/government/assessor-s-office/frequently-asked-questions-of-the-assessor/" target="_blank" rel="noopener">What to do if you disagree with your value</a></li><li><a href="${BOE_}" target="_blank" rel="noopener">Appeal to the Board of Equalization</a><p class="su">${DUE_}</p></li><li><button type="button" class="tx" data-a="zil">Why Zillow or Redfin shows a different number</button></li><li><a href="https://www.skagitcountywa.gov/government/assessor-s-office/senior-exemption/" target="_blank" rel="noopener">Lower taxes for seniors and people with disabilities</a></li></ul></div>`;
const offNote=()=>S.pub&&S.D.unver&&PBS==="off"?msg_("look","","The county's sale list could not be reached, so these sales were checked by deed and price instead."):"";
