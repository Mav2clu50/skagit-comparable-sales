/* ===== Matching engine: pure functions, no page access ===== */
const QN=["","Low","Fair","Average","Good","Very good","Excellent"];
const DAY=864e5, MI=5280;
/*SETTINGS*/
const CYCLES={1:"Burlington",2:"La Conner and Conway",3:"Anacortes",4:"Sedro Woolley",5:"Concrete and Darrington",6:"Mount Vernon"},CYR={Burlington:1,"La Conner":2,Conway:2,Anacortes:3,"Sedro Woolley":4,Hamilton:4,Lyman:4,Concrete:5,Darrington:5,"Mount Vernon":6},cyOf=p=>p&&(p.cy||CYR[p.reg])||0; /* the neighborhood says which cycle a home is in. The town only stands in when it does not */
/* the rules for one property: county standard, then its cycle, then anything loosened for this search */
function eff(cfg,s){ const o=cfg.cycles&&cfg.cycles[cyOf(s)],l=cfg.loose; if(!o&&!l) return cfg; const c={...cfg,weights:{...cfg.weights},limits:{...cfg.limits},curve:{...cfg.curve},lean:{...cfg.lean}}; for(const k in o||{}){ const i=k.indexOf("_"),g=k.slice(0,i); if(c[g]) c[g][k.slice(i+1)]=o[k]; } if(l) Object.assign(c.limits,l); return c; }
const BIG="Multifamily 5 or more",DUO="2 to 4 units",unitsOf=p=>p.use===DUO&&!p.pk?(p.un>1?p.un:p.hm>1?p.hm:0):homesOf(p),unitDiff=(s,c)=>(s.use===DUO||s.hm>1||c.hm>1)&&!(s.pk||c.pk)&&unitsOf(s)>0&&unitsOf(s)!==unitsOf(c); /* 0 means the count is not recorded. A home with no count takes sales of any count. A sale with no count ranks behind one that matches */
/* far: past the distance limit, or in another area when there is no map location */
const farOff=(s,c,mi)=>{ if(s.nb&&s.nb===c.nb) return false; const d=dist(s,c); return d===null?s.reg!==c.reg:d>mi*MI; };
/* property that is neither a home nor residential land gets no comparables, and neither do 5 or more units, unless a setting turns them on */
const NOHOME=new Set(["Commercial","Other"]),noComp=(s,L=DEF.limits)=>s.use===BIG?!L.big:NOHOME.has(s.use)&&!L.other;
/* living area means total living area: above ground plus finished basement. Above ground is shown beside it, and only stands in when there is no total */
const liv=p=>p.tsf||p.sf||null;
/* a home on farm, open space or timber land is compared with homes on their own land as well as other farm homes. The lot limit keeps the acreage alike */
const FARM="Open space, farm or timber",farmHome=s=>s.use===FARM&&liv(s)>0,sameKind=(s,c,L)=>s.use===c.use||L.farm!==false&&farmHome(s)&&liv(c)>0&&c.use===((styleKey(s.style)||{}).f==="mh"?"Manufactured home":"Single family");
/* a sale PACS codes Open Space: the land was in a current use program when it sold. It counts only for a farm home that came up short */
const cuSale=c=>!!c.sale&&!c.sale.ok&&c.sale.pt==="OPEN SPACE"&&!c.sale.part&&!c.sale.dup&&c.sale.price>=1000;
/* the kinds of property with few sales. When one comes up short, its dates reach back on their own */
/*OFFICE*//* kinds of sale the office can turn on beside valid sales: new building, estate, current use, and timber. The page says which kind a sale is, and that shows wherever the sale does */
let KINDOF=()=>"";
const ALSO=[["new","kNew"],["estate","kEst"],["open","kOpen"],["timber","kTim"],["reason","kRsn"],["imp","kImp"],["ratio","kRat"],["plot","kPlo"]],alsoOK=(c,L)=>{ if(!ALSO.some(a=>L[a[1]])) return false; const k=KINDOF(c),a=ALSO.find(x=>x[0]===k); return !!a&&!!L[a[1]]&&!c.sale.part&&!c.sale.dup&&c.sale.price>=1000; };
/*/OFFICE*//* the kind of water a waterfront home is on. The land table names the water, such as Campbell Lake in the Fidalgo neighborhood. Without a table, the name of the neighborhood tells. Empty when neither one does */
const WKN={salt:"Salt water",lake:"Lake",river:"River"},WB=[["river","River","river","471,349,591,344,563,592,269,191,594,403,361",/RIVER|CAPE HORN/],["tyee","Lake Tyee","lake","368",/TYEE/],["cav","Lake Cavanaugh","lake","421,150",/CAVANAUGH/],["big","Big Lake","lake","156",/BIG LAKE/],["clear","Clear Lake","lake","345",/CLEAR LAKE/],["mcm","Lake McMurray","lake","476,577",/MCMURRAY/],["bow","Bow Lake","lake","474",/^$/],["camp","Lake Campbell","lake","492",/CAMPBELL/],["fidl","Other Fidalgo lakes","lake","277,426",/^$/],["sky","Skyline","salt","50,146,514,165",/SKYLINE/],["gue","Guemes Island","salt","367,28,393,283,472",/GUEMES/],["isl","Islands without a ferry","salt","219,10,406",/UNSERVICED ISLAND/],["samish","Samish Island and Bay View","salt","9,565,152,87,247",/BURLINGTON|SAMISH/],["swin","Swinomish and Shelter Bay","salt","366,575",/SWINOMISH|SHELTER BAY|EAGLES NEST/],["fid","Fidalgo Island","salt","98,238,549,168,511,64",/FIDALGO/],["lac","La Conner channel","salt","479",/LA ?CONNER/],["ana","Anacortes","salt","139,226,248",/ANACORTES/]],
  WBT=new Map(WB.flatMap(w=>w[3].split(",").map(k=>[k,w]))),/* the lakes on Fidalgo share a neighborhood with the salt water, and their land tables are not settled from the download. So the spot on the map tells: middle of the lake in state plane feet, and how far out its lots reach */
  WAT=[["camp",1208000,530300,3600],["fidl",1201600,535400,2700],["fidl",1200700,529700,1500]],waterBody=p=>{ if(p.wf!==1) return null; const n=(p.nb||"").toUpperCase(),t=WBT.get(String(p.sub||"")),z=!t&&/FIDALGO/.test(n)&&has(p.x)&&WAT.find(q=>Math.hypot(p.x-q[1],p.y-q[2])<=q[3]); return t||z&&WB.find(w=>w[0]===z[0])||WB.find(w=>w[4].test(n))||null; },waterKind=p=>{ const w=waterBody(p); return w?w[2]:""; };
/*OFFICE*//* what can fill in when the same water has too few sales. Danny Hagen's answers, December 30, 2026: fresh water and salt water never mix, except that Fidalgo salt water can fill in for Lake Campbell. Lakes that are mostly recreational stay apart from full time ones, and rivers stay apart from lakes. Guemes stands alone, because of the ferry */
const WFULL=["big","clear","mcm","bow","fidl"],WSALT=["fid","swin","samish","lac","ana"],WFILL={sky:["fid","swin","samish"],camp:["fid","big"],isl:["gue"],gue:[],tyee:["cav"],cav:["tyee"],river:[],...Object.fromEntries(WFULL.map(k=>[k,WFULL])),...Object.fromEntries(WSALT.map(k=>[k,WSALT]))};
const waterFits=(s,c,wide)=>{ const a=waterBody(s),b=waterBody(c); return !a||!b||a===b||!!wide&&WFILL[a[0]].includes(b[0]); };
/*/OFFICE*/const thin3=s=>s.wf===1||s.use==="Residential land"||farmHome(s)||s.use===DUO&&!s.pk&&unitsOf(s)!==2;
const FACT=[["size","Total living area"],["distance","Distance"],["location","Neighborhood"],["quality","Quality"],["age","Age"],["condition","Condition"],["style","Building style"],["lot","Lot size"],["date","Sale date"],["view","Home site and view"]];
const clamp=v=>Math.max(0,Math.min(1,v));
const has=v=>v!==null&&v!==undefined&&v!=="";
const dist=(a,b)=>has(a.x)&&has(b.x)?Math.hypot(a.x-b.x,a.y-b.y):null;
function styleKey(s){ // stories, basement, family
  s=String(s||"").toUpperCase().trim();
  if(!s) return null;
  if(/^(SW|DW|TW|PM|PARK|MOD)/.test(s)) return {f:"mh",st:1,b:0,s};
  if(/^(C|C\d|CA|CB|CC|CD)$/.test(s)) return {f:"condo",st:1,b:0,s};
  if(/^(TH|DX|TX|FX|DUP|TRI$)/.test(s)) return {f:"attached",st:2,b:0,s};
  if(/^(SE|S|B|TL|SL|TRI)$/.test(s)) return {f:"house",st:2,b:null,s,m:1};
  const m=s.match(/^(\d(?:\.5)?)/); if(m&&m[1]==="1.5") return {f:"house",st:2,b:/B/.test(s)?1:0,s,m:1};
  return {f:"house",st:m?+m[1]:1,b:/B/.test(s)?1:0,s,m:m?+m[1]>1?1:0:null};
}
/* one and a half story, two story, split entry, and tri level count as the same. One story stands apart. The lower floor of a split entry or a tri level is part of the style, so it is not a missing or an extra basement */
function simStyle(a,b,K=DEF.curve){
  const p=styleKey(a),q=styleKey(b); if(!p||!q) return null;
  if(p.s===q.s) return 1;
  if(p.f!==q.f) return 0;
  return clamp(1-K.storyDrop/100*Math.abs(p.st-q.st)-(p.b===null||q.b===null?0:p.b!==q.b?K.bsmtDrop/100:p.b&&p.st!==q.st?0.1:0));
}
/* a view that is not noted is unknown, not "no view", so two homes with nothing noted leave this item out */
function simView(a,b,K=DEF.curve){ const k=v=>has(v)&&v!=="None",A=k(a),B=k(b); if(!A&&!B) return a==="None"&&b==="None"?1:null; if(A!==B) return K.viewMiss/100; const t=v=>v.split(",")[0],l=v=>/limited/.test(v); return (t(a)===t(b)?1:K.viewDiff/100)-(l(a)!==l(b)?.25:0); }
/* how alike two home sites are. Inside one neighborhood the land table already holds the view and the water, so the price says it all.
   Across neighborhoods it is the home site value the county recorded, with the view level and the height of the bank beside it. A table price is never compared across neighborhoods, because the modifiers come after it */
const near2=(a,b,K)=>clamp(1-Math.log(Math.max(a,b)/Math.min(a,b))/Math.log(K.siteZero));
/* view level: 0 none, 1 fair to 6 prime, 9 a view with no level given. Null when either one is not known */
function simGrade(s,c,K){ const a=s.vg,b=c.vg; if(!has(a)||!has(b)) return null; if(!a!==!b) return K.viewMiss/100; if(a===b) return 1; return a===9||b===9?K.viewDiff/100:clamp(1-K.viewStep/100*Math.abs(a-b)); }
const simBank=(s,c,K)=>s.wf===1&&c.wf===1&&s.bk&&c.bk?clamp(1-K.bankStep/100*Math.abs(s.bk-c.bk)):null;
function simSite(s,c,K=DEF.curve){ const same=!!s.nb&&s.nb===c.nb,t=s.ls&&c.ls?near2(s.ls,c.ls,K):same&&s.lb&&c.lb&&s.lm===c.lm?near2(s.lb,c.lb,K):null; if(same&&t!==null&&(s.vt||c.vt||has(s.vg)&&has(c.vg))) return t; const v=[simGrade(s,c,K)??simView(s.view,c.view,K),simBank(s,c,K)].filter(x=>x!==null),m=v.length?v.reduce((x,y)=>x+y,0)/v.length:null; return t===null?m:m===null?t:.6*t+.4*m; }
const simDist=(d,K=DEF.curve)=>d===null?null:clamp(1-Math.log1p(d/MI/.25)/Math.log1p(K.distZero/.25));
const onWater=p=>p.wf===1;
function ageOf(p,m=.5){ if(has(p.yb)&&has(p.eyb)) return p.yb*(1-m)+p.eyb*m; return has(p.yb)?p.yb:(has(p.eyb)?p.eyb:null); }
/* each factor returns 0 to 1, or null when either side is missing */
/*OFFICE*//* neighborhoods the office uses together, such as Alger and Highway 9, count as one area even when they are in different school districts */
const sameArea=(s,c,G)=>!!G&&!!s.nbc&&!!c.nbc&&G.some(g=>g.k.includes(s.nbc)&&g.k.includes(c.nbc));
/*/OFFICE*/function factors(s,c,cfg){
  const f={},K=cfg.curve||DEF.curve,pm=(K.sizeMain||0)/100,A=liv(s),B=liv(c);
  const pc=(a,b)=>clamp(1-Math.abs(b-a)/a/(K.sizeZero/100));
  f.size=A&&B?(pm&&s.sf>0&&c.sf>0?(1-pm)*pc(A,B)+pm*pc(s.sf,c.sf):pc(A,B)):null;
  /* distance is its own item. It drops fastest close in, where a few blocks matter, and reaches 0 at K.distZero miles. The neighborhood is scored beside it, because two homes can be close and still be in different markets */
  f.distance=simDist(dist(s,c),K);
  f.location=s.nb&&s.nb===c.nb?1:s.reg&&s.reg===c.reg/*OFFICE*/||sameArea(s,c,cfg.nbg)/*/OFFICE*/?K.regTop/100:Math.min(K.regTop,K.outTop)/100;
  f.quality=has(s.q)&&has(c.q)?clamp(1-K.qualStep/100*Math.abs(s.q-c.q)):null;
  f.condition=has(s.cd)&&has(c.cd)?clamp(1-K.condStep/100*Math.abs(s.cd-c.cd)):null;
  const a=ageOf(s,K.ageEff/100),b=ageOf(c,K.ageEff/100);
  f.age=a!==null&&b!==null?clamp(1-Math.abs(a-b)/K.ageZero):null;
  f.style=simStyle(s.style,c.style,K);
  f.lot=s.lot>0&&c.lot>0?clamp(1-Math.log(Math.max(s.lot,c.lot)/Math.min(s.lot,c.lot))/Math.log(K.lotZero)):null;
  f.date=clamp(1-Math.abs(c.sale.t-Date.parse(cfg.valueDate))/DAY/30.4375/K.dateZero);
  f.view=simSite(s,c,K);
  return f;
}
function score(s,c,cfg){
  const f=factors(s,c,cfg); let n=0,w=0,all=0; const miss=[];
  for(const [k] of FACT){ const wt=+cfg.weights[k]||0; if(f[k]===undefined) continue; all+=wt; if(f[k]===null){ if(wt) miss.push(k); continue;} n+=wt*f[k]; w+=wt; }
  const q=unitDiff(s,c)?(cfg.curve||DEF.curve).unitMiss||0:0; return {score:w?Math.max(0,100*n/w-q):0,f,miss,known:all?w/all:0};
}
const own=p=>p.hm||(p.sf>0?1:0),homesOf=p=>p.pk?p.pk.homes:own(p),idsOf=p=>p.pk?p.pk.ids:[p.id];
/* hard limits, in the order they are reported. Returns the first one failed, or "" */
const LOTS=["Residential land","Single family","Cabin or recreation","Manufactured home"]; /* with no home on it, any of these is a home site */
const GATES=[
  ["self","The home being compared",()=>true],
  ["verified","Not a verified market sale",(s,c,L,m)=>m==="av"||!L.verified||c.sale.ok||!!L.cu&&cuSale(c)/*OFFICE*/||alsoOK(c,L)/*/OFFICE*/],
  ["multi","Sold with other parcels",(s,c,L,m)=>m==="av"||!c.pk||L.multi],
  ["after","Sold after the valuation date",(s,c,L,m,v)=>L.after!==false||!(v&&c.sale.t>=Date.parse(v)+DAY)],
  ["apart","Sold with land that is not next door",(s,c,L,m)=>m==="av"||!c.pk||c.pk.touch!==false],
  ["homes","A different number of homes in the sale",(s,c,L)=>L.sameHomes===false||!(s.pk||c.pk||s.hm>1||c.hm>1)||homesOf(s)===homesOf(c)/*OFFICE*/||!!L.k112&&c.code===112&&s.use===c.use&&!s.pk&&!c.pk&&homesOf(s)===1&&homesOf(c)===2/*/OFFICE*/||!s.pk&&!c.pk&&(s.use===DUO&&c.use===DUO||L.second!==false&&s.hm>1&&c.sf>0&&homesOf(c)<s.hm)],
  ["use","Different property type",(s,c,L)=>L.sameUse===false||sameKind(s,c,L)||!!L.kin&&L.kin.includes(c.use)||!!L.split&&!(liv(s)>0)&&!(liv(c)>0)&&LOTS.includes(s.use)&&LOTS.includes(c.use)],
  /* land is never compared with a home, or a home with land. On the public page (lotCap), a lot whose price is far over its own recorded value is left out, because it most likely sold with a home that is not on the roll yet. The office page keeps it, since staff can look and a value should not screen their sales */
  ["bare","One has a home and the other does not",(s,c,L)=>!L.split||(liv(s)>0)===(liv(c)>0)&&(liv(s)>0||!L.lotCap||!(c.av>0)||c.sale.price<=2*c.av)],
  ["water","Waterfront does not match",(s,c,L)=>!L.water||onWater(s)===onWater(c)||!!L.dry&&onWater(s)],
  /*OFFICE*/["shore","On different water",(s,c,L)=>!L.waterKind||waterFits(s,c,L.waterWide)],/*/OFFICE*/
  ["size","Total living area too different",(s,c,L)=>!liv(s)||(liv(c)>0&&Math.abs(liv(c)-liv(s))/liv(s)<=L.sizePct/100+1e-9)],
  ["age","Year built too different",(s,c,L)=>!has(s.yb)||(has(c.yb)&&Math.abs(c.yb-s.yb)<=L.ageYrs)],
  ["quality","Quality too different",(s,c,L)=>!has(s.q)||!has(c.q)||Math.abs(c.q-s.q)<=L.qualSteps],
  ["condition","Condition too different",(s,c,L)=>!has(s.cd)||!has(c.cd)||Math.abs(c.cd-s.cd)<=L.condSteps],
  ["lot","Lot size too different",(s,c,L)=>!(s.lot>0)||!(c.lot>0)&&!farmHome(s)||c.lot>0&&Math.max(s.lot,c.lot)/Math.min(s.lot,c.lot)<=L.lotX+1e-9]
];
function gate(s,c,L,m,v){ if(s.id===c.id||((s.pk||c.pk)&&idsOf(s).some(i=>idsOf(c).includes(i)))) return "self"; for(const [k,,t] of GATES) if(!t(s,c,L,m,v)) return k; return ""; }
/* ranks the pool. where: auto, nb, a number of miles, or all. Auto starts close and widens until enough sales score well */
const AUTO=["nb","3","5","10","all"];
function rank(s,pool,cfg,where){
  if(noComp(s,cfg.limits)) pool=pool.filter(c=>idsOf(c).some(i=>idsOf(s).includes(i)));
  const out={fail:{},total:pool.length,used:"",tried:[],list:[],low:0,s,wide:[]};
  const pass=[];
  const same=c=>idsOf(c).length===idsOf(s).length&&idsOf(c).every(i=>idsOf(s).includes(i)); out.own=null;
  for(const c of pool){ const g=gate(s,c,cfg.limits,cfg.mode,cfg.valueDate); if(g==="self"&&cfg.ownFirst!==false&&c.sale&&c.sale.ok&&same(c)&&(cfg.limits.after!==false||c.sale.t<Date.parse(cfg.valueDate)+DAY)){ const o={...c,ownSale:1}; out.own=Object.assign({c:o,own:1},score(s,o,cfg)); } if(g) out.fail[g]=(out.fail[g]||0)+1; else pass.push(c); }
  out.passed=pass.length;
  /* an area is the same neighborhood, a number of miles, or the whole county. A sale in the same neighborhood is always close enough. With no spot on the map, only the neighborhood can tell */
  const nbd_=c=>!!s.nb&&c.nb===s.nb,area=k=>k==="all"?()=>true:k==="nb"?nbd_:c=>{ if(nbd_(c)) return true; const d=dist(s,c); return d!==null&&d<=+k*MI; };
  const good=k=>pass.filter(area(k)).map(c=>Object.assign({c},score(s,c,cfg)));
  const steps=where==="auto"?AUTO:[where];
  for(const k of steps){
    out.list=good(k); out.used=k;
    const n=out.list.filter(r=>Math.round(r.score)>=cfg.minScore).length; out.tried.push([k,n]);
    if(n>=(cfg.count||5)) break;
  }
  out.list.sort((a,b)=>b.score-a.score||(b.c.sale?b.c.sale.t:0)-(a.c.sale?a.c.sale.t:0)||(a.c.id<b.c.id?-1:1));
  if(where==="auto"&&out.used!=="all"){ const n=new Set(out.list.map(r=>r.c)); out.wide=pass.filter(c=>!n.has(c)).map(c=>Object.assign({c,far:1},score(s,c,cfg))).filter(r=>Math.round(r.score)>=cfg.minScore).sort((a,b)=>b.score-a.score||(a.c.id<b.c.id?-1:1)); }
  out.low=out.list.filter(r=>Math.round(r.score)<cfg.minScore).length;
  return out;
}
/* sales within tie points of the best one left count as even, and the one closest to the valuation date goes first. Only the front of the list matters, so only that is worked out */
function evenDate(Q,tie,vd,n){ if(!(tie>0)||!isFinite(vd)) return Q; for(let i=0;i<Math.min(n,Q.length);i++){ const a=Q[i]; let b=i; const f=q=>Math.abs(q[2].c.sale.t-vd); for(let j=i+1;j<Q.length&&Q[j][0]===a[0];j++) if(Math.abs(a[2].score-Q[j][2].score)<=tie+1e-9&&f(Q[j])<f(Q[b])) b=j; if(b!==i) Q.splice(i,0,Q.splice(b,1)[0]); } return Q; }
/* the home's own sale leads when it sold inside the sales window. Then the highest scores, the same neighborhood first.
   If every sale is on one side of the assessed value, the last one gives way to the best match on the other side. The limits and the lowest score still apply */
function top5(r,cfg,skip){ const s=r.s,gone=x=>skip&&skip.has(x.c.id),ok=l=>l.filter(x=>Math.round(x.score)>=cfg.minScore&&!gone(x)),nbd=x=>r.s&&r.s.nb&&x.c.nb===r.s.nb,A0=ok(r.list),mi=cfg.limits.far||1e9,rk=x=>(unitDiff(s,x.c)?4:0)+(farOff(s,x.c,mi)?2:0)+(cfg.nbFirst&&!nbd(x)?1:0),by=L=>evenDate(L.map((x,i)=>[rk(x),i,x]).sort((p,q)=>p[0]-q[0]||p[1]-q[1]),cfg.mode==="av"?0:cfg.dateTie,Date.parse(cfg.valueDate),Math.max(12,cfg.count||5)).map(q=>q[2]),W0=by(ok(r.wide||[])),A=by(s&&(s.use===DUO||s.hm>1)&&!s.pk?[...A0,...W0]:A0),own=r.own&&!gone(r.own)?[r.own]:[],_=r.ln=null,N=cfg.count||5,m=N-own.length,out=[...own,...A.slice(0,m)]; r.br=null; if(!s||!out.length) return out; if(!cfg.bracket||!(s.av>0)) return sides(r,cfg,out,own,A,W0,null);
  const v=x=>x.c.sale.price,up=x=>v(x)>=s.av,dn=x=>v(x)<=s.av,miss=!out.some(up)?"up":!out.some(dn)?"dn":""; r.br={miss,alt:null}; const K=[up,dn]; if(!miss) return sides(r,cfg,out,own,A,W0,K);
  const f=miss==="up"?up:dn,x=A.slice(m).find(f)||W0.find(f); if(!x) return sides(r,cfg,out,own,A,W0,K); r.br={miss:"",side:miss,alt:x.c.id}; return sides(r,cfg,[...out.slice(0,Math.max(own.length,Math.min(out.length,N-1))),x],own,A,W0,K); }
/* then, when it can, at least one more desirable and one less desirable sale. It never undoes the price balance, never drops the home's own sale, and never gives up more than cfg.giveUp points of similarity on the sale it swaps out */
function sides(r,cfg,out,own,A,W0,K){ if(cfg.both===false) return out; const s=r.s,N=cfg.count||5,D=new Map(),d=x=>{ if(own.includes(x)) return 0; let v=D.get(x); if(v===undefined){ const l=lean(s,x.c,cfg.lean); D.set(x,v=l?l.d:0); } return v; },L={miss:[],add:{}},want=[x=>d(x)===1,x=>d(x)===-1],keep=(K||[]).filter(f=>out.some(f));
  for(const [i,f] of want.entries()){ if(out.some(f)){ keep.push(f); continue; } const has_=x=>out.includes(x),pool=[...A,...W0].filter(x=>!has_(x)&&f(x)); let done=false;
    for(const x of pool){ if(out.length<N){ out=[...out,x]; done=true; } else for(let j=out.length-1;j>=own.length&&!done;j--){ const y=out[j],n=[...out.slice(0,j),...out.slice(j+1),x]; if(y.score-x.score<=(cfg.giveUp??15)&&keep.every(k=>n.some(k))){ if(r.br&&r.br.alt===y.c.id) r.br.alt=null; out=n; done=true; } } if(done){ L.add[x.c.id]=i?-1:1; keep.push(f); break; } }
    if(!done) L.miss.push(i?-1:1); }
  r.ln=L; return out; }
const median=a=>{ if(!a.length) return null; const b=[...a].sort((x,y)=>x-y),m=b.length>>1; return b.length%2?b[m]:(b[m-1]+b[m])/2; };

/* ===== Sales of several parcels ===== */
function gapAt(a,b){ if(!a.poly||!b.poly) return null; let m=1/0,at=null; for(const [P,Q] of [[a.poly,b.poly],[b.poly,a.poly]]) for(const p of P) for(let i=0;i<Q.length;i++){ const A=Q[i],B=Q[(i+1)%Q.length],x=B[0]-A[0],y=B[1]-A[1],l=x*x+y*y,t=l?clamp(((p[0]-A[0])*x+(p[1]-A[1])*y)/l):0,qx=A[0]+t*x,qy=A[1]+t*y,d=Math.hypot(p[0]-qx,p[1]-qy); if(d<m){ m=d; at=[(p[0]+qx)/2,(p[1]+qy)/2]; } } return {d:m,at}; }
const inside=(x,y,P)=>{ let c=false; for(let i=0,j=P.length-1;i<P.length;j=i++){ const [a,b]=P[i],[d,e]=P[j]; if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a) c=!c; } return c; };
/* the public page brings the answer for every recorded sale of several parcels, because the outlines arrive last */
let NEAR=null,LOTSIN=true;
let LAND=[],LG=null; /* every parcel, to see whether someone else's land sits in between */
function landAt(x,y,skip){ if(!LG){ LG=new Map(); LAND.forEach(p=>{ if(!p.poly) return; let a=1/0,b=1/0,c=-1/0,d=-1/0; for(const z of p.poly){ if(z[0]<a) a=z[0]; if(z[0]>c) c=z[0]; if(z[1]<b) b=z[1]; if(z[1]>d) d=z[1]; } for(let i=Math.floor(a/1000);i<=Math.floor(c/1000);i++) for(let j=Math.floor(b/1000);j<=Math.floor(d/1000);j++){ const k=i*100000+j,g=LG.get(k); if(g) g.push(p); else LG.set(k,[p]); } }); } const g=LG.get(Math.floor(x/1000)*100000+Math.floor(y/1000)); return !!g&&g.some(p=>!skip.includes(p.id)&&inside(x,y,p.poly)); }
/* next door: touching, or up to 80 feet apart with no other parcel in between, such as straight across a street */
function nextDoor(a,b){ const g=gapAt(a,b); if(!g||g.d>NEXT) return false; return g.d<=3||!landAt(g.at[0],g.at[1],[a.id,b.id]); }
const NEXT=80;
/* one property made of several parcels. The home comes from the parcel that has it, land and value are added up */
function combine(ps,sale){
  const m=[...ps].sort((a,b)=>(b.tsf||0)-(a.tsf||0)||(b.av||0)-(a.av||0)||(b.lot||0)-(a.lot||0)||(a.id<b.id?-1:1))[0],o=[m,...ps.filter(p=>p!==m)],sum=k=>{ const v=o.map(p=>p[k]).filter(has); return v.length?v.reduce((a,b)=>a+b,0):null; },homes=o.reduce((n,p)=>n+own(p),0),u={...m,lot:sum("lot"),av:sum("av")};
  if(o.filter(p=>p.sf>0).length>1) for(const k of ["sf","tsf","bsf","ubs","xf","bd","ba","gar","porch"]) u[k]=sum(k);
  let tv; const calc=()=>{ if(o.some(p=>!p.poly)) return null; const seen=[o[0]],left=o.slice(1); let go=true; while(go&&left.length){ go=false; for(let i=left.length-1;i>=0;i--) if(seen.some(s=>nextDoor(s,left[i]))){ seen.push(...left.splice(i,1)); go=true; } } return !left.length; };
  u.pk={ids:o.map(p=>p.id),n:o.length,homes,parts:o,get touch(){ if(tv!==undefined) return tv; if(NEAR){ const k=o.map(p=>p.id).sort().join(); if(NEAR.has(k)) return tv=NEAR.get(k); } return LOTSIN?tv=calc():null; }}; if(sale) u.sale=sale; const ob=o.map(p=>p.ob).filter(Boolean).join(";"); if(ob) u.ob=ob; return u; }
/* finds sales recorded on more than one parcel. Excise number first; without one, same date, price and deed */
function linkSales(P){ LAND=P; LG=null; const G=new Map(),st={packs:0,parcels:0,guess:0,odd:0}; for(const p of P){ p.sales=(p.sales||[]).filter(Boolean).sort((a,b)=>b.t-a.t); for(const s of p.sales){ const k=s.exc?"e"+s.exc:"g"+s.t+"|"+s.price+"|"+(s.deed||""); let g=G.get(k); if(!g) G.set(k,g=[]); if(!g.some(x=>x[0]===p)) g.push([p,s]); } }
  for(const [k,g] of G){ if(g.length<2) continue; const guess=k[0]==="g",ps=g.map(x=>x[0]);
    if(guess&&(ps.filter(p=>p.sf>0).length>1||g.length>12)){ st.odd+=g.length; g.forEach(([,s])=>{ s.dup=true; if(s.ok){ s.ok=false; s.why="Same date and price as another home, so it may be one sale of several"; } }); continue; }
    const s={...g[0][1],ok:g.every(x=>x[1].ok),why:(g.find(x=>!x[1].ok)||g[0])[1].why,guess}; s.u=combine(ps,s); s.pk=s.u.pk; g.forEach(([p,old])=>{ p.sales[p.sales.indexOf(old)]=s; }); st.packs++; st.parcels+=g.length; if(guess) st.guess++; }
  for(const p of P) p.sale=p.sales[0]||undefined; return st; }
/* Which sales count when the file has no office sales codes. The rules run in this order and the first one that applies is the reason.
   saleWhy only answers. screen writes the answer on the sales, and can be run again after a setting changes */
const deedKey=d=>String(d||"").toUpperCase().trim(),deedOn=(d,Q)=>{ const o=Q.deeds&&Q.deeds[deedKey(d)]; return typeof o==="boolean"?o:!d||goodDeed(d); };
function saleWhy(s,p,Q=DEF.screen){ if(s.src!=="deed") return s.ok?"":"code"; const u=s.pk?s.u:p,pc=Q.pacs!==false; if(s.part) return "part"; if((pc||s.add)&&s.pt){ if(s.pt!=="VALID SALE") return "pacs"; if(Q.dup&&s.dup&&!s.dn) return "dup"; return Q.built&&u.yb&&u.yb>new Date(s.t).getUTCFullYear()?"built":""; } if(!deedOn(s.deed,Q)) return "deed"; if(s.price<Q.minPrice) return "min"; if(Q.dup&&s.dup) return "dup"; if(Q.built&&u.yb&&u.yb>new Date(s.t).getUTCFullYear()) return "built"; if(pc&&s.pn) return "np"; if(Q.ratio&&u.av){ const r=s.price/u.av*100; if(r<Q.low) return "low"; if(r>Q.high) return "high"; } return ""; }
const WHYT={part:"PACS gives a different assessed value for what sold than this parcel has, so it may have sold with other parcels",np:"PACS does not list it as a valid sale",min:"The price is below the lowest price that counts",dup:"Same date and price as another home, so it may be one sale of several",built:"The home was built after this sale",low:"Price is far below the assessed value, so the office should confirm it",high:"Price is far above the assessed value, so the office should confirm it"};
function screen(P,Q=DEF.screen){ let n=0; const rec=Date.now()-3*365.25*DAY,seen=new Set(); for(const p of P) for(const s of p.sales){ if(seen.has(s)) continue; seen.add(s); if(s.src!=="deed") continue; const w=s.wk=saleWhy(s,p,Q); s.ok=!w; s.why=!w?"":w==="pacs"?"PACS sale type: "+nice(s.pt):w==="deed"?"Deed type: "+(s.deed?nice(s.deed):"unknown"):WHYT[w]; if(["built","low","high"].includes(w)&&s.t>rec) n++; } return n; }
/* which way a sale leans against the subject. Strengths are percent of price, fitted on Skagit sales. This only sorts a sale into more, about as, or less desirable. It never changes a price */
function lean(s,c,L=DEF.lean){ let seen=0; const w=[],ad=(k,v,up,dn)=>{ if(isFinite(v)) seen++; if(isFinite(v)&&Math.abs(v)>1e-9) w.push([k,v,v>0?up:dn]); },ln=(a,b)=>Math.log(b/a),g=p=>Math.log(1+p/100),A=liv(s),B=liv(c);
  if(A>0&&B>0){ const p=Math.round(Math.abs(B-A)/A*100); ad("size",g(L.size)/Math.log(1.1)*ln(A,B),p+"% larger",p+"% smaller"); { const x=styleKey(s.style),z=styleKey(c.style); if(x&&z&&x.f==="house"&&z.f==="house"&&has(x.m)&&has(z.m)) ad("one",g(L.one||0)*(x.m-z.m),"One story","Not one story"); } }
  if(s.q&&c.q) ad("qual",g(L.qual)*(c.q-s.q),"Higher quality","Lower quality"); if(s.cd&&c.cd) ad("cond",g(L.cond)*(c.cd-s.cd),"Better condition","Worse condition");
  const y=p=>p.eyb||p.yb; if(y(s)&&y(c)){ const d=y(c)-y(s),r=s.yb&&c.yb?c.yb-s.yb:0,o=Math.abs(r)>=3&&r*d>0; ad("age",g(L.age)*d/10,o?Math.abs(r)+" years newer":"Newer effective year",o?Math.abs(r)+" years older":"Older effective year"); }
  if(unitDiff(s,c)){ const a=unitsOf(s),b=unitsOf(c); if(a>0&&b>0) s.use===DUO?ad("units",g(L.units)/Math.log(2)*ln(a,b),"More units","Fewer units"):ad("second",g(L.second)*((b-(c.xu||0))-(a-(s.xu||0))),"Has another home on it","No second unit"); }
  if(s.lot>0&&c.lot>0) ad("lot",g(L.lot)/Math.log(2)*ln(s.lot,c.lot),"More land","Less land");
  /* the recorded home site value already holds its view and its water, so those are not added again. A table price stands in only inside one neighborhood */
  const st=s.ls&&c.ls?[s.ls,c.ls]:s.nb&&s.nb===c.nb&&s.lb&&c.lb&&s.lm===c.lm?[s.lb,c.lb]:null; if(st) ad("site",g(s.nb&&s.nb===c.nb?L.site:L.siteFar??L.site)/Math.log(1.1)*ln(...st),"Better home site","Lesser home site");
  if(!st) ad("water",g(L.water)*((c.wf===1)-(s.wf===1)),"On the water","Not on the water");
  if(!st&&s.view&&c.view) ad("view",g(L.view)*((c.view!=="None")-(s.view!=="None")),"Has a view","No view");
  if(A>0&&B>0){ ad("gar",g(L.gar)*((c.gar>0)-(s.gar>0)),"Has a garage","No garage"); if(s.ba&&c.ba) ad("bath",g(L.bath)*(c.ba-s.ba),"More baths","Fewer baths"); }
  if(!seen||!(A>0&&B>0||s.lot>0&&c.lot>0)) return null; const t=w.reduce((x,q)=>x+q[1],0),b=g(L.band),d=t>b?1:t<-b?-1:0; const on=k=>w.filter(q=>q[1]*k>0&&Math.abs(q[1])>=.01).sort((p,q)=>Math.abs(q[1])-Math.abs(p[1])).map(q=>q[2]); return {t,d,up:on(1),dn:on(-1),why:w.filter(q=>(d===0||q[1]*d>0)&&Math.abs(q[1])>=.01).sort((p,q)=>Math.abs(q[1])-Math.abs(p[1])).map(q=>q[2])}; }
