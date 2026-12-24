/* node tests/check_search.js addresses.json
   addresses.json is a list of [parcel, address, city, neighborhood, use, living area, value, sales, region].
   Types every 37th home's address four ways, then every 61st with one spelling mistake, and counts how many are found. */
const fs=require("fs"),path=require("path"),vm=require("vm");
const P=JSON.parse(fs.readFileSync(process.argv[2])).map(x=>({id:x[0],addr:x[1],city:x[2],use:x[4],sf:x[5],reg:x[8]}));
vm.runInThisContext(fs.readFileSync(path.join(__dirname,"../src/find.js"),"utf8")+";globalThis.makeFind=makeFind");
const F=makeFind(P,p=>p.city||p.reg),H=P.filter(p=>p.sf>0&&/^\d/.test(p.addr)),has=(r,p)=>r.rows.some(x=>x.p?x.p.addr===p.addr:(x.list||x.rows()).some(y=>y.p?y.p.id===p.id:y.list.some(z=>z.p.id===p.id)));
const V=[a=>a,a=>a.toLowerCase(),a=>a.replace(/ (Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Place|Pl|Court|Ct|Way|Wy)$/,""),a=>a.replace(/Street$/,"St").replace(/Rd$/,"Road").replace(/Ave$/,"Avenue")];
let n=0,ok=0; for(let i=0;i<H.length;i+=37) for(const f of V){ n++; if(has(F(f(H[i].addr)),H[i])) ok++; } console.log("typed four ways",n,"found",ok);
let m=0,g=0,z=7; const R=k=>(z=(z*16807)%2147483647)%k; for(let i=5;i<H.length;i+=61){ const w=H[i].addr.split(" "),j=w.findIndex((x,k)=>k&&x.length>5&&!/\d|Street|Avenue/.test(x)); if(j<0) continue; const x=w[j],k=1+R(x.length-2); w[j]=[x.slice(0,k)+x.slice(k+1),x.slice(0,k)+x[k+1]+x[k]+x.slice(k+2),x.slice(0,k)+"e"+x.slice(k)][R(3)]; m++; if(has(F(w.join(" ")),H[i])) g++; } console.log("one typo",m,"found",g);
let q=0,b=0; for(let i=3;i<P.length;i+=211){ q++; const r=F(P[i].id.slice(1),"parcel"); if(r.rows[0]?.p===P[i]&&F(P[i].id,"addr").rows[0]?.p===P[i]) b++; } console.log("parcel numbers",q,"first",b);
