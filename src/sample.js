/* ===== Made up homes and sales, set in real Skagit towns ===== */
function makeSample(){
  let sd=20261223; const R=()=>{ sd=(sd+0x6D2B79F5)|0; let t=Math.imul(sd^sd>>>15,1|sd); t=t+Math.imul(t^t>>>7,61|t)^t; return((t^t>>>14)>>>0)/4294967296; };
  const N=()=>Math.sqrt(-2*Math.log(R()+1e-12))*Math.cos(6.283185*R()), pick=a=>a[Math.floor(R()*a.length)], rng=(a,b)=>a+(b-a)*R();
  const wp=o=>{ let r=R()*Object.values(o).reduce((a,b)=>a+b,0); for(const k in o){ r-=o[k]; if(r<=0) return k; } };
  const roads=[],P=[]; let pid=10417,xn=1000;
  const H=[
   {n:"Mount Vernon Central Area",r:"Mount Vernon",o:[48.4275,-122.3215],a:3,bx:4,by:5,k:6,w:68,d:112,yb:[1948,1984],q:2.6,f:1,st:{"1":7,"1.5":1,"2":1,"1BF":1.5,"SE":1},sf:[860,1950],st1:["Marigold","Heron","Willow","Harvest","Orchard"],av:["Tulip","Daffodil","Iris","Lupine","Aster","Clover"],mul:.04},
   {n:"Mount Vernon Skagit Highlands",r:"Mount Vernon",o:[48.4235,-122.2850],a:9,bx:4,by:5,k:5,w:64,d:104,yb:[2003,2024],q:3.8,f:1.1,st:{"2":7,"1":2,"2BF":1},sf:[1550,3300],st1:["Summit","Overlook","Ridgeline","Sunrise","Skyline"],av:["Harrier","Kestrel","Osprey","Merlin","Falcon","Eagle"],vw:.42},
   {n:"Burlington Central",r:"Burlington",o:[48.4705,-122.3225],a:0,bx:4,by:5,k:6,w:56,d:115,yb:[1910,1968],q:2.7,f:.97,st:{"1":5,"1.5":3,"2":1.5,"1BF":1.5,"1BU":1},sf:[780,1900],st1:["Cedar","Chapel","Depot","Granger","Mill"],av:["Berry","Potato","Clover","Barley","Oat","Wheat"],mul:.06},
   {n:"Burlington Condo and Townhome",r:"Burlington",o:[48.4635,-122.3190],a:0,bx:2,by:2,k:10,w:26,d:70,yb:[1996,2008],q:3.2,f:.95,use:"Condo",st:{"C":3,"TH":2},sf:[820,1500],st1:["Riverbend","Eddy","Landing"],av:["Current","Driftwood","Levee"]},
   {n:"Sedro Woolley North Town",r:"Sedro Woolley",o:[48.5075,-122.2320],a:0,bx:4,by:4,k:6,w:62,d:118,yb:[1908,1988],q:2.7,f:.93,st:{"1":6,"1.5":3,"2":1.5,"1BF":1.5},sf:[800,2000],st1:["Shingle","Bolt","Spar","Choker"],av:["Loggerodeo","Timber","Sawmill","Trestle","Caboose"],mul:.04},
   {n:"Sedro Woolley Manufactured Homes",r:"Sedro Woolley",o:[48.5165,-122.2200],a:-6,bx:3,by:4,k:7,w:60,d:100,yb:[1974,2016],q:3,f:.8,use:"Manufactured home",st:{"DW":7,"SW":3,"TW":1},sf:[840,1900],st1:["Timberline","Camas","Sorrel"],av:["Aspen","Juniper","Spruce","Tamarack","Hemlock"]},
   {n:"Big Lake Waterfront",r:"Sedro Woolley",o:[48.3735,-122.2235],a:96,bx:6,by:1,k:7,w:84,d:190,half:1,yb:[1946,2020],q:3.9,f:1.0,st:{"2":4,"1":3,"1BF":3,"2BF":2},sf:[1150,3300],st1:["Lakeside"],av:["Lakeside Dr"],wf:1,vw:1},
   {n:"Anacortes Skyline",r:"Anacortes",o:[48.4895,-122.6790],a:-5,bx:4,by:5,k:4,w:90,d:120,yb:[1968,2009],q:3.6,f:1.18,st:{"1":3,"2":3,"1BF":4,"SE":2},sf:[1300,3000],st1:["Compass","Beacon","Lantern","Spinnaker","Anchor"],av:["Marine","Vista","Signal","Harbor","Channel","Sound"],vw:.55},
   {n:"Anacortes Central",r:"Anacortes",o:[48.5040,-122.6330],a:2,bx:4,by:4,k:6,w:50,d:100,yb:[1908,1972],q:2.8,f:1.12,st:{"1":6,"1.5":3,"2":1.5},sf:[720,1650],st1:["Cannery","Wharf","Gillnet","Purse"],av:["Coho","Chinook","Sockeye","Pink","Chum"],mul:.05},
   {n:"La Conner Urban",r:"La Conner",o:[48.3880,-122.4930],a:4,bx:3,by:3,k:5,w:56,d:110,yb:[1905,2005],q:3,f:1.15,st:{"1":4,"1.5":3,"2":3},sf:[820,2200],st1:["Seine","Rainbow","Channel"],av:["Heron","Snow Goose","Swan","Trumpeter"],vw:.2},
   {n:"Mount Vernon East Rural",r:"Mount Vernon",o:[48.4080,-122.2790],a:3,bx:3,by:2,k:6,w:300,d:620,yb:[1934,2018],q:3.2,f:.98,st:{"1":4,"2":3,"1.5":2,"1BU":1},sf:[1050,3100],st1:["Silo","Pumphouse","Dairy"],av:["Valley","Creamery","Pasture"],lot:1},
   {n:"Concrete West",r:"Concrete",o:[48.5385,-121.7640],a:-8,bx:4,by:3,k:6,w:60,d:120,yb:[1910,1988],q:2.6,f:.78,st:{"1":6,"1.5":2,"2":1},sf:[760,1800],st1:["Cement","Silo","Baker","Sauk"],av:["Cascade","Glacier","Sockeye Run","Dillard"]}
  ];
  H.forEach(h=>{ h.o=SP(...h.o); });
  const T0=Date.UTC(2023,11,24),T1=Date.UTC(2026,11,18),VD=Date.UTC(2026,0,1);
  for(const h of H){
    const c=Math.cos(h.a*Math.PI/180),s=Math.sin(h.a*Math.PI/180),tr=(x,y)=>[h.o[0]+x*c-y*s,h.o[1]+x*s+y*c];
    const G=50,BW=h.k*h.w,BH=h.half?h.d:2*h.d,W=h.bx*(BW+G)-G,Ht=h.by*(BH+G)-G;
    const nm=(v,t)=>/ (Dr|St|Ave|Rd)$/.test(v)?v:v+" "+t;
    if(h.half) roads.push({n:"Lakeside Dr",p:[tr(-60,-25),tr(W+60,-25)],k:2});
    else{ for(let j=0;j<=h.by;j++) roads.push({n:nm(h.av[j%h.av.length],h.lot?"Rd":"Ave"),p:[tr(-25,j*(BH+G)-25),tr(W+25,j*(BH+G)-25)],k:1});
      for(let i=0;i<=h.bx;i++) roads.push({n:nm(h.st1[i%h.st1.length],h.lot?"Rd":"St"),p:[tr(i*(BW+G)-25,-25),tr(i*(BW+G)-25,Ht+25)],k:1}); }
    for(let i=0;i<h.bx;i++) for(let j=0;j<h.by;j++) for(let side=0;side<(h.half?1:2);side++) for(let k=0;k<h.k;k++){
      const x0=i*(BW+G)+k*h.w,y0=j*(BH+G)+(side?h.d:0),jd=h.lot?rng(.34,1):1,yy=side?y0+h.d*(1-jd):y0,hh=h.d*jd;
      const poly=[tr(x0,yy),tr(x0+h.w,yy),tr(x0+h.w,yy+hh),tr(x0,yy+hh)],lot=Math.round(h.w*hh*(.96+.08*R()));
      const vacant=!h.use&&!h.wf&&R()<.045,mul=!vacant&&h.mul&&R()<h.mul;
      const use=vacant?"Residential land":mul?"2 to 4 units":h.use||"Single family";
      const p={id:"D"+(pid+=1+Math.floor(R()*4)),nb:h.n,reg:h.r,use,lot,poly,x:0,y:0,wf:h.wf?1:0,view:h.wf?"Water":(h.vw&&R()<h.vw?(h.r==="Alder Bay"?"Water":"Territorial"):"None")};
      p.x=(poly[0][0]+poly[2][0])/2; p.y=(poly[0][1]+poly[2][1])/2;
      const num=(j+1)*100+(i*h.k+k)*2+(side?1:0)+2; p.addr=num+" "+(h.half?"Lakeside Dr":nm(h.av[(side?j+1:j)%h.av.length],h.lot?"Rd":"Ave"));
      if(use==="Condo") p.addr+=" Unit "+(k+1);
      p.code={"Single family":110,"2 to 4 units":120,"Condo":140,"Manufactured home":180,"Residential land":911}[use]; p.sub={"Single family":"RES","2 to 4 units":"PLEX","Condo":"CONDO","Manufactured home":"MH","Residential land":"VAC"}[use];
      if(!vacant){
        p.style=mul?pick(["DX","DX","TX"]):wp(h.st);
        p.yb=Math.round(rng(h.yb[0],h.yb[1])); const ren=R()<.3; p.eyb=Math.min(2026,Math.max(p.yb,Math.round(p.yb+(ren?rng(12,38):rng(0,(2026-p.yb)*.35)))));
        p.q=Math.max(1.5,Math.min(6,Math.round((h.q+N()*.42+(p.yb>2000?.2:0))*2)/2)); p.cd=Math.max(1,Math.min(6,Math.round(3+N()*.6+(ren?.6:0)+(p.yb>2012?.7:0))));
        let sf=h.sf[0]+(h.sf[1]-h.sf[0])*Math.pow(R(),1.25)+(p.q-h.q)*160; if(p.style==="SW") sf=rng(780,1050); if(mul) sf*=1.35;
        p.sf=Math.max(560,Math.round(sf)); p.bsf=/BF/.test(p.style)?Math.round(p.sf*rng(.45,.85)/(p.style[0]==="2"?2:1)):(p.style==="SE"?Math.round(p.sf*rng(.3,.5)):0); p.tsf=p.sf+p.bsf;
        p.bd=Math.max(1,Math.min(6,Math.round(p.tsf/640+N()*.45+.4))); p.ba=Math.max(1,Math.min(5,Math.round((p.tsf/900+N()*.35+(p.yb>1985?.5:0))*4)/4)); p.gar=use==="Condo"?0:(R()<(p.yb>1960?.82:.45)?Math.round(rng(240,p.yb>1995?760:520)):0);
      } else { p.style=null; p.sf=p.tsf=null; p.view=p.view; }
      const land=(h.lot?112e3+Math.pow(lot/43560,.62)*46e3:h.use==="Condo"?72e3:h.use?86e3:118e3+Math.pow(lot/6000,.45)*34e3)*h.f*(h.wf?2.9:1)*(p.view!=="None"&&!h.wf?1.22:1);
      const bld=vacant?0:p.tsf*(h.use==="Manufactured home"?96:[0,120,146,176,214,262,330][Math.floor(p.q)]+(p.q%1?18:0))*Math.pow(1500/p.sf,.16)*(1-Math.min(.62,(2026-p.eyb)*.0074)+ (p.cd-3)*.07)*(.72+.28*p.sf/p.tsf)+p.gar*38;
      const v=(land+bld)*h.f*1.5; p.v0=v; p.bk=h.n+i+"_"+j+"_"+side; p.k=k; p.city=h.r; p.ubs=/BU/.test(p.style||"")?Math.round(p.sf*.5):0; if(!vacant){ p.porch=R()<.7?Math.round(rng(40,420)):0; p.heat=p.yb>1990?"Forced air":pick(["Forced air","Baseboard","Forced air","Heat pump"]); p.fp=R()<.45?1:0; }
      p.av=Math.round(v*.955*Math.exp(N()*.045)/100)*100;
      const pr=vacant?.2:h.lot?.2:.29;
      if(R()<pr){ const t=T0+Math.floor(Math.pow(R(),.9)*(T1-T0)/DAY)*DAY,bad=R()<.085,why=bad?pick(["Family transfer","Foreclosure or bank sale","Partial interest","Estate sale"]):"";
        p.sales=[{t,exc:String(new Date(t).getUTCFullYear())+String(100+Math.floor(R()*8800)).padStart(4,"0")+(++xn),ok:!bad,why,price:Math.round(v*Math.exp(N()*.078+(t-VD)/DAY/365*.026)*(bad?rng(.32,.82):1)/500)*500-(R()<.3?100:0),deed:bad?"Quit claim deed":"Warranty deed"}]; }
      P.push(p);
    }
  }
  /* sales of several parcels together, and quick resales */
  const by={}; P.forEach(p=>(by[p.bk]=by[p.bk]||[])[p.k]=p); const bare=q=>{ Object.assign(q,{use:"Residential land",code:911,sub:"VAC",style:null,sf:null,tsf:null}); for(const z of ["yb","eyb","q","cd","bd","ba","gar","bsf","ubs","porch","heat","fp"]) delete q[z]; q.v0*=.36; q.av=Math.round(q.v0*.955/100)*100; };
  let n=0; for(const p of P){ if(!p.sales||!p.sales[0].ok||p.sf==null||p.use!=="Single family"||p.bk.startsWith("Big")) continue; const s=p.sales[0],row=by[p.bk],r=R();
    if(r<.085){ const far=n%6===4,two=n%6===2,w=far?1:p.nb.includes("Rural")?2:n%5===3?2:1,ex=[]; const okq=q=>q&&!q.sales&&!q.tk&&q.use!=="2 to 4 units"; if(far){ const q=by[p.bk.replace(/_(\d+)_/,(m,j)=>"_"+(+j?0:2)+"_")]?.[p.k]; if(okq(q)) ex.push(q); } else for(const dir of [1,-1]) for(let d=1;ex.length<w&&okq(row[p.k+d*dir]);d++) ex.push(row[p.k+d*dir]);
      if(!ex.length) continue; if(!two) ex.forEach(bare); n++; p.tk=1; const add=ex.reduce((a,q)=>a+q.v0*(two?1:.8),0); s.price=Math.round((s.price+add)/500)*500; ex.forEach(q=>{ q.tk=1; q.sales=[{...s}]; }); }
    else if(r<.125){ const b=s.t-Math.round(rng(55,230))*DAY; if(b>T0) p.sales.push({t:b,exc:"R"+(++xn),ok:true,why:"",price:Math.round(s.price*rng(.68,.84)/500)*500,deed:"Warranty deed"}); } }
  for(const p of P){ delete p.v0; delete p.bk; delete p.k; delete p.tk; }
  return {name:"Sample homes",sample:true,parcels:P,roads};
}
