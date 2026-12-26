/* ===== Coloring the map =====
   Each fact has its own family of colors, light to dark. The ranges come from the homes on the screen, rounded to clean numbers, so town lots and rural acreage each get ranges that say something.
   They change only after the map stops moving, and only when the ones in use no longer fit, so colors do not jump around as people move the map */
const RAMP={green:["Green",["#e3efa3","#a9d27c","#62b06b","#26804f","#0c4a33"]],blue:["Blue",["#cfe6f5","#8fc3e6","#4a97cf","#1f68a8","#0c3a6b"]],teal:["Teal",["#cdeee0","#8bd3c4","#43aaa9","#1a7a86","#0a4656"]],earth:["Earth",["#fbe39a","#ecbd59","#cc8c33","#955b1f","#553010"]],purple:["Purple",["#ecd6ee","#cba7dc","#a078c6","#7049a3","#412372"]],rose:["Rose",["#fcd9d0","#f5a59b","#de6b80","#ab3a72","#641a58"]],rust:["Rust",["#fde2b0","#f9b873","#eb8449","#c24d2b","#7a2213"]],gray:["Gray",["#e3e6e9","#b9c0c6","#8b949c","#5c666e","#2d343a"]],split:["Purple to orange",["#6b3fa0","#b592d0","#dcdcdc","#f0b45f","#b25e08"]]};
const HOMEU=new Set(["Single family","2 to 4 units","Condo","Manufactured home","Manufactured home on leased land","Cabin or recreation"]),FARMU="Open space, farm or timber";
const isHome=p=>liv(p)>0&&(HOMEU.has(p.use)||p.use===FARMU),isLot=p=>HOMEU.has(p.use)||p.use==="Residential land"||p.use===FARMU,run_=(a,b,s)=>{ const o=[]; for(let v=a;v<=b+1e-9;v+=s) o.push(+v.toFixed(3)); return o; };
/* s: colors every open market sale in the dates chosen. on: which property gets a color. st: comes in steps, so a range is named by its first and last step. L: the clean numbers a range may start at */
const SHD={
  price:{n:"Sale price",r:"green",s:1,f:v=>kfmt(v).replace(/\.?0+M$/,"M"),hi:"more",L:[5e3,1e4,2e4,3e4,4e4,5e4,75e3,1e5,15e4,2e5,...run_(25e4,1e6,5e4),...run_(11e5,2e6,1e5),25e5,3e6,4e6,5e6]},
  liv:{n:"Total living area",r:"blue",on:isHome,v:p=>liv(p),f:int,u:" sq ft",hi:"larger",L:[400,600,800,...run_(1e3,2e3,100),2250,2500,2750,3e3,3500,4e3,5e3,6e3]},
  lot:{n:"Acreage",r:"earth",on:isLot,v:p=>p.lot>0?p.lot/43560:null,f:v=>String(+(+v).toFixed(2)),u:" acres",hi:"larger",L:[.05,.08,.1,.12,.15,.2,.25,.3,.4,.5,.75,1,1.5,2,3,5,10,20,40,80,160,320]},
  yb:{n:"Year built",r:"purple",on:isHome,v:p=>p.yb,f:String,yr:1,hi:"newer",L:[1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,1995,2000,2005,2010,2015,2020,2025]},
  q:{n:"Quality",r:"teal",on:isHome,v:p=>p.q,f:gradeN,st:.5,lo:"lower",hi:"higher",L:run_(1.5,6,.5)},
  cd:{n:"Condition",r:"rust",on:isHome,v:p=>p.cd,f:gradeN,st:.5,lo:"lower",hi:"higher",L:run_(1.5,6,.5)},
  date:{n:"Sale date",r:"split",s:1,fix:[-183,-61,61,183],t:["More than 6 months before","2 to 6 months before","Within 2 months of January 1","2 to 6 months after","More than 6 months after"]}/*OFFICE*/,
  sf:{n:"Living area above ground",r:"blue",on:isHome,v:p=>p.sf,f:int,u:" sq ft",hi:"larger",L:[400,600,800,...run_(1e3,2e3,100),2250,2500,2750,3e3,3500,4e3,5e3],x:1},
  bsf:{n:"Finished basement",r:"teal",on:isHome,v:p=>p.bsf||null,f:int,u:" sq ft",hi:"larger",L:[200,400,...run_(500,1500,100),1750,2e3,2500],x:1},
  bd:{n:"Bedrooms",r:"rose",on:isHome,v:p=>p.bd||null,f:String,st:1,lo:"fewer",hi:"more",L:run_(2,8,1),x:1},
  ba:{n:"Bathrooms",r:"rose",on:isHome,v:p=>p.ba||null,f:v=>String(+(+v).toFixed(2)),hi:"more",L:run_(1.5,6,.5),x:1},
  gar:{n:"Garage size",r:"gray",on:isHome,v:p=>p.gar||null,f:int,u:" sq ft",hi:"larger",L:[200,300,400,500,600,700,800,900,1e3,1250,1500,2e3],x:1},
  eyb:{n:"Effective year built",r:"purple",on:isHome,v:p=>p.eyb,f:String,yr:1,hi:"newer",L:[1900,1920,1940,1950,1960,1970,1980,1990,1995,2000,2005,2010,2015,2020,2025],x:1}/*/OFFICE*/
};
/* what staff changed, kept on their own device. The public page never has any */
let MC={}; /*OFFICE*/MC=store.get("mapcolors")||{};/*/OFFICE*/
const shK=()=>{ const k=$("shade").value; return SHD[k]?k:""; },mcOf=k=>(MC.f||{})[k]||{};
const hexN=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),mixC=(a,b,t)=>{ const x=hexN(a),y=hexN(b); return "#"+x.map((v,i)=>Math.round(v+(y[i]-v)*t).toString(16).padStart(2,"0")).join(""); };
/* a family of colors cut to any number of ranges */
const rampN=(r,n)=>Array.from({length:n},(_,i)=>{ const t=n<2?.5:i/(n-1),x=t*(r.length-1),j=Math.min(r.length-2,Math.floor(x)); return mixC(r[j],r[j+1],x-j); });
function colorsOf(k,n,m=mcOf(k)){ if(m.c&&m.c.length===n) return m.c; const r=(RAMP[m.r]||RAMP[SHD[k].r])[1],o=rampN(m.rev?[...r].reverse():r,n); return o; }
/* every open market sale in the dates chosen, with each piece of a sale of several parcels. The sales in the list are always in it */
let SOLD=null; function soldNow(){ if(SOLD&&SOLD.r===rows&&SOLD.D===S.D) return SOLD.m; const m=new Map(),x=S.sx,y=S.rx; S.sx=null; S.rx=null; const w=window_(); S.sx=x; S.rx=y; const put=(ids,s)=>{ for(const id of ids) m.set(id,s); };
  for(const p of SL){ const s=choose(p,w); if(!s||!s.ok||s.t<w[0]||s.t>w[1]) continue; put(s.pk?s.pk.ids:[p.id],s); } for(const r of [...rows,...(S.top?chosen():[])]) if(r.c.sale) put([...idsOf(r.c),r.c.id],r.c.sale); SOLD={r:rows,D:S.D,m}; return m; }
function valOf(k,p){ const h=SHD[k]; if(h.s){ const s=soldNow().get(p.id); return s?k==="price"?s.price:Math.round((s.t-vd())/DAY):null; } if(!h.on(p)) return null; const v=h.v(p); return has(v)&&v!==0?v:null; }
/* n ranges from the clean numbers, as close to the same number of homes in each as they allow. Fewer when the homes are too much alike to split */
function fitCuts(a,L,n){ a=[...a].sort((x,y)=>x-y); const N=a.length; if(!N) return []; const below=v=>{ let i=0,j=N; while(i<j){ const m=i+j>>1; a[m]<v?i=m+1:j=m; } return i/N; }; const C=L.map(v=>[v,below(v)]).filter(c=>c[1]>0&&c[1]<1);
  for(let k=Math.min(n,C.length+1);k>1;k--){ let T=C.map(c=>c[1]>=.04?[(c[1]-1/k)**2,null]:[1/0,null]); const hist=[T]; for(let s=2;s<k;s++){ const U=C.map(()=>[1/0,null]); for(let i=0;i<C.length;i++) for(let j=0;j<i;j++){ const w=C[i][1]-C[j][1]; if(w<.04) continue; const v=T[j][0]+(w-1/k)**2; if(v<U[i][0]) U[i]=[v,j]; } hist.push(T=U); }
    let b=-1,bv=1/0; C.forEach((c,i)=>{ const w=1-c[1]; if(w<.04) return; const v=T[i][0]+(w-1/k)**2; if(v<bv){ bv=v; b=i; } }); if(b<0) continue; const q=[]; for(let s=hist.length-1,i=b;s>=0;s--){ q.unshift(C[i][0]); i=hist[s][i][1]; } return q; } return []; }
/* how far a set of ranges is from even, 0 is perfect */
const fitMiss=(a,q,n)=>{ const c=new Array(q.length+1).fill(0); for(const v of a) c[q.filter(x=>v>=x).length]++; return c.reduce((s,x)=>s+(x/a.length-1/n)**2,0)+Math.max(0,n-c.length)/n/n; };
/* the narrow side of a lot, in feet */
function dimOf(p){ if(p.dm===undefined){ let a=1/0,b=1/0,c=-1/0,d=-1/0; for(const z of p.poly){ if(z[0]<a) a=z[0]; if(z[0]>c) c=z[0]; if(z[1]<b) b=z[1]; if(z[1]>d) d=z[1]; } p.dm=Math.min(c-a,d-b); } return p.dm; }
/* the homes on the screen, leaving out lots too small to see from far out. When there are only a few, it looks a little past the edge */
function inView(k){ const need=SHD[k].s?12:30,far=V.s<.03; let o=[]; for(const g of [1,1.8,3.2,6,12,1e3]){ const a=W/2/V.s*g,b=HH/2/V.s*g; o=[]; if(SHD[k].s){ for(const id of soldNow().keys()){ const p=PARC(id); if(!p||!has(p.x)||Math.abs(p.x-V.x)>a||Math.abs(p.y-V.y)>b) continue; const v=valOf(k,p); if(v!==null) o.push(v); } } else if(g>500) for(const p of S.D.parcels){ const v=valOf(k,p); if(v!==null) o.push(v); } else near(V.x-a,V.y-b,V.x+a,V.y+b,p=>{ if(Math.abs(p.x-V.x)>a||Math.abs(p.y-V.y)>b||far&&!(p.poly&&dimOf(p)*V.s>=1)) return; const v=valOf(k,p); if(v!==null) o.push(v); }); if(o.length>=need) break; } return o; }
let FITQ=null,FITT=0; const viewAt=()=>[V.x,V.y,V.s,W,HH].join();
function refit(k){ const n=mcOf(k).n||5,a=inView(k),same=FITQ&&FITQ.k===k&&FITQ.n===n&&FITQ.D===S.D&&FITQ.r===(SHD[k].s?rows:0); const q=fitCuts(a,SHD[k].L,n); if(same&&a.length&&FITQ.q.length&&fitMiss(a,FITQ.q,n)<=fitMiss(a,q,n)+.035){ FITQ.at=viewAt(); return false; } const was=same&&FITQ.q.join(); FITQ={k,n,D:S.D,r:SHD[k].s?rows:0,q,at:viewAt()}; return was!==q.join(); }
function cuts(k){ const h=SHD[k],m=mcOf(k); if(h.fix) return m.q||h.fix; if(m.q) return m.q; if(!FITQ||FITQ.k!==k||FITQ.n!==(m.n||5)||FITQ.D!==S.D||FITQ.r!==(h.s?rows:0)) refit(k); return FITQ.q; }
/* called each time the map is drawn. Waits until it has been still for a moment, or goes right away after a jump to another place */
function settle(){ const k=shK(); if(!k||SHD[k].fix||mcOf(k).q||!FITQ||FITQ.k!==k||FITQ.at===viewAt()) return; const [x,y,z]=FITQ.at.split(",").map(Number),jump=V.s/z>1.6||z/V.s>1.6||Math.abs(V.x-x)*V.s>W||Math.abs(V.y-y)*V.s>HH; clearTimeout(FITT); FITT=setTimeout(()=>{ if(shK()===k&&refit(k)){ keyBox(); draw(); } },jump?30:350); }
const binOf=(k,v)=>cuts(k).filter(q=>v>=q).length;
let SHC=null; function shadeOf(p){ const k=shK(); if(!k) return null; const v=valOf(k,p); if(v===null) return null; const q=cuts(k); if(!SHC||SHC.q!==q||SHC.k!==k||SHC.m!==MC) SHC={k,q,m:MC,c:colorsOf(k,q.length+1)}; let i=0; while(i<q.length&&v>=q[i]) i++; return SHC.c[i]; }
/* anything that changes the colors, so the lots drawn far out are drawn again */
const shadeSig=()=>{ const k=shK(); return k?k+cuts(k)+colorsOf(k,cuts(k).length+1)+(SHD[k].s?rows.length+S.per:""):""; };
/* white letters only on a color dark enough to read them */
const darkC=c=>!!c&&parseInt(c.slice(1,3),16)*.299+parseInt(c.slice(3,5),16)*.587+parseInt(c.slice(5),16)*.114<135;
/* the words for each range */
function rangeT(k,q){ const h=SHD[k],u=h.u||"",one=v=>k==="lot"&&v===1?" acre":u,f=h.f,dy=d=>`${Math.abs(d)} days ${d<0?"before":"after"}`; if(h.fix) return q.join()===h.fix.join()?h.t:q.length?[`More than ${dy(q[0])}`,...q.slice(1).map((v,i)=>`${dy(q[i])} to ${dy(v)}`),`${dy(q[q.length-1])} or later`]:["All sales"]; if(!q.length) return ["All about the same"];
  if(h.st){ const z=v=>f(+(v-h.st).toFixed(2)); return [`${z(q[0])} or ${h.lo}`,...q.slice(1).map((v,i)=>f(q[i])===z(v)?f(q[i]):`${f(q[i])} to ${z(v)}`),`${f(q[q.length-1])} or ${h.hi}`]; } if(h.yr) return [`Before ${q[0]}`,...q.slice(1).map((v,i)=>`${q[i]} to ${v-1}`),`${q[q.length-1]} or newer`]; return [`Under ${f(q[0])}${one(q[0])}`,...q.slice(1).map((v,i)=>`${f(q[i])} to ${f(v)}${u}`),`${f(q[q.length-1])}${one(q[q.length-1])} or ${h.hi}`]; }
const swatch=(c,t)=>`<span><i class="sq" style="background:${c}"></i><span>${t}</span></span>`;
function shadeKey(){ const k=shK(); if(!k) return ""; const q=cuts(k),c=colorsOf(k,q.length+1),own=mcOf(k).q; return `<span class="kt">${SHD[k].n}</span>`+rangeT(k,q).map((t,i)=>swatch(c[i],SHD[k].st?t.replace(/^(.+) to (.+)$/,"<span>$1</span> <span>to</span> <span>$2</span>"):t)).join("")+(SHD[k].fix||own?"":`<span class="kn">Ranges fit what is on the map</span>`)/*OFFICE*/+`<button type="button" class="tx" id="kEd">Edit colors</button>`/*/OFFICE*/; }
function keyBox(){ const h=shadeKey(); $("key").innerHTML=h?`<div>${h}</div>`:""; $("key").hidden=!h; /*OFFICE*/if($("kEd")) $("kEd").onclick=()=>openColors(shK());/*/OFFICE*/ if(LANG==="es") trNode($("key")); }
/* a small square on each sale, because most lots are too small to see their color from far out */
function soldDots(tl){ const k=shK(); if(!k||!SHD[k].s||V.s>.06) return; const z=V.s<.006?5:V.s<.02?7:9,L=[]; for(const id of soldNow().keys()){ const p=PARC(id); if(!p||!has(p.x)) continue; const x=sx(p.x),y=sy(p.y); if(x<-9||y<-9||x>W+9||y>HH+9) continue; const f=shadeOf(p); if(f) L.push([x,y,f]); } cx.lineWidth=V.s<.006?.75:1; cx.strokeStyle="#111"; for(const [x,y,f] of L){ cx.fillStyle=f; cx.fillRect(x-z/2,y-z/2,z,z); cx.strokeRect(x-z/2,y-z/2,z,z); } }
/* the facts in the Color by box */
function shadeMenu(){ const e=$("shade"),was=e.value,on=k=>(MC.on||{})[k]??!SHD[k].x; e.innerHTML=`<option value="">Color by</option>`+Object.keys(SHD).filter(on).map(k=>`<option value="${k}">${SHD[k].n}</option>`).join("")/*OFFICE*/+`<option value="+">Edit colors</option>`/*/OFFICE*/; e.value=[...e.options].some(o=>o.value===was)?was:""; if(LANG==="es") trNode(e); }
/*OFFICE*/
/* ----- the editor, on the office page only. Nothing changes on the map until Save ----- */
const toCut=(k,v)=>{ const h=SHD[k]; return k==="price"?Math.round(v):h.fix?Math.round(v):+v; };
function openColors(k0){ let k=SHD[k0]?k0:"price",T=clone({on:{},f:{},...MC}); const cur=()=>T.f[k]||(T.f[k]={}),n_=()=>{ const m=cur(); return m.q?m.q.length+1:SHD[k].fix?SHD[k].fix.length+1:m.n||5; },qs=()=>{ const m=cur(); return m.q||(SHD[k].fix?SHD[k].fix:fitCuts(inView(k),SHD[k].L,m.n||5)); };
  const unit=()=>k==="price"?"dollars":k==="date"?"days from January 1. Before is a minus number":SHD[k].st&&k!=="bd"?"":(SHD[k].u||"").trim();
  const paint_=()=>{ const h=SHD[k],m=cur(),q=qs(),c=colorsOf(k,q.length+1,m),t=rangeT(k,q),own=!!m.q,r=m.c?"":m.r||h.r,fitT=h.fix?"Standard":"Fit the map";
    open_("Edit colors",`<div class="mcx"><label for="mcK"><b>Fact</b></label><select id="mcK">${Object.keys(SHD).map(x=>`<option value="${x}"${x===k?" selected":""}>${SHD[x].n}</option>`).join("")}</select>
    <h3 class="sk-bar"><span>Ranges</span></h3><div class="seg" role="group" aria-label="Ranges"><button type="button" data-m="fit" aria-pressed="${!own}">${fitT}</button><button type="button" data-m="own" aria-pressed="${own}">Set my own</button></div>
    <p class="su">${own?`Type where each range starts${unit()?`, in ${unit()}`:""}.`:h.fix?"Counted from January 1 of the appeal year.":"The ranges come from the homes on the map, in round numbers, and change when you move it."}</p>
    ${!own&&!h.fix?`<label class="mcn" for="mcN">How many ranges <select id="mcN">${[3,4,5,6,7].map(x=>`<option${x===(m.n||5)?" selected":""}>${x}</option>`).join("")}</select></label>`:""}
    <div class="mcl">${t.map((x,i)=>`<div class="mcr"><input type="color" value="${c[i]}" data-c="${i}" aria-label="Color for ${esc(x)}">${own&&i?h.st&&k!=="bd"?`<select data-q="${i-1}" aria-label="Range ${i+1} starts at">${h.L.map(v=>`<option value="${v}"${v===q[i-1]?" selected":""}>${h.f(v)}</option>`).join("")}</select>`:`<input type="number" step="any" data-q="${i-1}" value="${q[i-1]}" aria-label="Range ${i+1} starts at">`:own?`<span class="su">Start</span>`:""}<span>${x}</span>${own&&i&&q.length>1?`<button type="button" class="tx" data-r="${i-1}" aria-label="Remove the range ${esc(x)}">Remove</button>`:""}</div>`).join("")}</div>
    ${own&&q.length<6?`<button type="button" data-d="add">Add a range</button>`:""}<p class="er" id="mcE" role="alert" hidden></p>
    <h3 class="sk-bar"><span>Colors</span></h3><div class="mcp" role="group" aria-label="Colors">${Object.entries(RAMP).map(([x,[nm,rr]])=>`<button type="button" data-p="${x}" aria-pressed="${x===r}"><span class="mcs">${rampN(m.rev?[...rr].reverse():rr,5).map(z=>`<i style="background:${z}"></i>`).join("")}</span>${nm}</button>`).join("")}</div>
    <label class="mck"><input type="checkbox" id="mcV"${m.rev?" checked":""}> Dark to light</label><p class="su">To change one color, press its square above.</p>
    <h3 class="sk-bar"><span>Facts in the Color by box</span></h3><div class="mcf">${Object.keys(SHD).map(x=>`<label class="mck"><input type="checkbox" data-o="${x}"${T.on[x]??!SHD[x].x?" checked":""}> ${SHD[x].n}</label>`).join("")}</div>
    <p class="su">Saved on this device only. The public page does not change.</p></div>
    <div class="row mcb"><button class="go" data-d="ok">Save</button><button data-d="one">Start this fact over</button><button data-d="all">Start everything over</button></div>`,true);
    const keep=f=>{ const y=dlg.scrollTop,z=dlg.querySelector(".db").scrollTop; f(); paint_(); dlg.scrollTop=y; dlg.querySelector(".db").scrollTop=z; },on=(s,ev,f)=>dlg.querySelectorAll(s).forEach(e=>e.addEventListener(ev,()=>f(e)));
    $("mcK").onchange=e=>keep(()=>{ k=e.target.value; }); if($("mcN")) $("mcN").onchange=e=>keep(()=>{ cur().n=+e.target.value; delete cur().c; }); $("mcV").onchange=e=>keep(()=>{ cur().rev=e.target.checked; delete cur().c; });
    on("[data-m]","click",e=>keep(()=>{ const m=cur(); if(e.dataset.m==="own") m.q=m.q||[...(qs().length?qs():[SHD[k].L[Math.floor(SHD[k].L.length/2)]])]; else{ if(m.c&&m.c.length!==(m.n||5)) delete m.c; delete m.q; } }));
    on("[data-p]","click",e=>keep(()=>{ const m=cur(); m.r=e.dataset.p; delete m.c; })); on("[data-c]","change",e=>keep(()=>{ const m=cur(),q=qs(); m.c=[...colorsOf(k,q.length+1,m)]; m.c[+e.dataset.c]=e.value; }));
    on("[data-q]","change",e=>{ const m=cur(),v=toCut(k,e.value),q=[...m.q]; q[+e.dataset.q]=v; if(e.value===""||!isFinite(v)||q.some((x,i)=>i&&x<=q[i-1])){ const E=$("mcE"); E.textContent="Each range has to start higher than the one before it."; E.hidden=false; e.setAttribute("aria-invalid","true"); e.focus(); return; } keep(()=>{ m.q=q; }); });
    on("[data-r]","click",e=>keep(()=>{ const m=cur(); m.q=m.q.filter((_,i)=>i!==+e.dataset.r); delete m.c; })); on("[data-o]","change",e=>{ T.on[e.dataset.o]=e.checked; });
    act("add",()=>keep(()=>{ const m=cur(),q=m.q,z=q[q.length-1],nx=SHD[k].fix?z+60:SHD[k].L.find(v=>v>z)??z+(z-(q[q.length-2]??z*.8)||1); m.q=[...q,nx]; delete m.c; }));
    act("one",()=>keep(()=>{ delete T.f[k]; })); act("all",()=>keep(()=>{ T={on:{},f:{}}; }));
    act("ok",()=>{ if(dlg.querySelector("[aria-invalid]")){ $("mcE").hidden=false; return; } for(const x in T.f) if(!Object.keys(T.f[x]).length) delete T.f[x]; MC=T; store.set("mapcolors",MC); FITQ=null; if((MC.on[k]??!SHD[k].x)===false) MC.on[k]=true; shadeMenu(); $("shade").value=k; dlg.close(); keyBox(); draw(); toast("Colors saved on this device."); }); };
  paint_(); }
/*/OFFICE*/
