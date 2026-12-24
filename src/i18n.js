/* ===== English and Spanish. The page is written in English; this swaps in Spanish as text appears. Rules only, no translation service ===== */
let LANG="en"; const MISS=new Set(),SEEN=new WeakMap(),TC=new Map();
const RX=[]; /* {#} keeps what it finds, {*} translates it too */
const rule=(a,b)=>{ const kinds=[]; const re=a.replace(/[.*+?^$()|[\]\\]/g,m=>m==="*"?"*":"\\"+m).replace(/\{([#*])\}/g,(_,k)=>{ kinds.push(k); return k==="#"?"([$\\d][\\d.,%$KM]*|\\d[^,;:]*? (?:19|20)\\d\\d)":"((?:(?!\\. [A-Z]|; ).)+?)"; }); RX.push([new RegExp("^"+re+"$"),b,kinds]); };
const low=s=>s[0].toLowerCase()+s.slice(1),cap=s=>s[0].toUpperCase()+s.slice(1);
function look1(s){ if(!s) return s; if(ES[s]!==undefined) return ES[s]; const l=low(s),c=cap(s); if(l!==s&&ES[l]!==undefined) return cap(ES[l]); if(c!==s&&ES[c]!==undefined) return low(ES[c]); if(s===s.toUpperCase()&&s.length>4){ if(!look1.u) look1.u=new Map(Object.keys(ES).map(k=>[k.toUpperCase(),ES[k]])); if(look1.u.has(s)) return look1.u.get(s); } for(const [r,b,k] of RX){ const m=r.exec(s); if(m){ let i=0; return b.replace(/\$(\d)/g,(_,n)=>k[n-1]==="*"?tr(m[n],1):m[n]); } } return null; }
function tr(s,quiet){ if(LANG!=="es"||typeof s!=="string"||!/[A-Za-z]{2}/.test(s)) return s; if(TC.has(s)) return TC.get(s); const a=s.match(/^\s*/)[0],z=s.match(/\s*$/)[0],t=s.trim().replace(/\s+/g," "); let o=/\), P\d/.test(t)&&/^P\d/.test(t)?null:look1(t);
  if(o===null){ const p=t.split(/(?<=[.?!]) +(?=[A-Z0-9$])/); if(p.length>1||/: /.test(t)){ const q=p.map(x=>{ const y=look1(x); if(y!==null) return y; const i=x.indexOf(": "); if(i<0) return null; const a=look1(x.slice(0,i+1)); return a===null?null:a+" "+tr(x.slice(i+2),1); }); if(q.some(x=>x!==null)){ p.forEach((x,i)=>{ if(q[i]===null&&!quiet) MISS.add(x); }); o=q.map((x,i)=>x??p[i]).join(" "); } } }
  if(o===null&&t.includes(" · ")){ const p=t.split(" · "),q=p.map(x=>look1(x)); if(q.some(x=>x!==null)) o=q.map((x,i)=>x??p[i]).join(" · "); }
  if(o===null&&/\), /.test(t)){ const p=t.replace(/\.$/,"").split(/(?<=\)), /),q=p.map(x=>look1(x)); if(q.every(x=>x!==null)) o=q.join(", "); }
  if(o===null&&/; /.test(t)){ const p=t.replace(/\.$/,"").split("; "),q=p.map(x=>look1(x)); if(q.every(x=>x!==null)) o=q.join("; ")+(t.endsWith(".")?".":""); }
  if(o===null&&/\.$/.test(t)){ const x=look1(t.slice(0,-1)); if(x!==null) o=x+"."; }
  if(o===null&&/[,;] /.test(t)){ const p=t.split(/([,;] )/),q=p.map((x,i)=>i%2?x:look1(x)??(/[A-Za-z]{2}/.test(x)?null:x)); if(q.every(x=>x!==null)) o=q.map((x,i)=>i&&!(i%2)&&/^[a-z0-9]/.test(p[i])&&/^[A-ZÁÉÍÓÚ]/.test(x)&&!/^P\d/.test(x)?low(x):x).join(""); }
  if(o===null){ if(!quiet) MISS.add(t); TC.set(s,s); return s; } o=a+o+z; TC.set(s,o); return o; }
const ATTR=["placeholder","aria-label","title","alt"];
function trNode(n){ if(n.nodeType===3){ const v=SEEN.get(n); if(v&&v[1]===n.data) return; const p=n.parentNode; if(p&&(/^(SCRIPT|STYLE)$/.test(p.nodeName)||p.closest&&p.closest("[translate=no]"))) return; const o=n.data,t=tr(o); if(t!==o){ SEEN.set(n,[o,t]); n.data=t; } return; }
  if(n.nodeType!==1||/^(SCRIPT|STYLE)$/.test(n.nodeName)||n.getAttribute("translate")==="no") return; for(const k of ATTR){ const o=n.getAttribute(k); if(o){ const t=tr(o); if(t!==o){ const m=SEEN.get(n)||{}; if(m[k]===undefined||m["_"+k]!==o) m[k]=o; m["_"+k]=t; SEEN.set(n,m); n.setAttribute(k,t); } } } for(const c of [...n.childNodes]) trNode(c); }
const tx=el=>{ if(LANG==="es") trNode(el); return el; };
function untr(n){ if(n.nodeType===3){ const v=SEEN.get(n); if(v&&v[1]===n.data) n.data=v[0]; return; } if(n.nodeType!==1) return; const m=SEEN.get(n); if(m) for(const k of ATTR) if(m[k]!==undefined&&n.getAttribute(k)===m["_"+k]) n.setAttribute(k,m[k]); for(const c of n.childNodes) untr(c); }
const OBS=typeof MutationObserver!=="undefined"?new MutationObserver(L=>{ for(const m of L){ if(m.type==="childList") m.addedNodes.forEach(trNode); else trNode(m.target); } }):null;
/* only listens while the page is in Spanish */
function listen(on){ if(!OBS) return; OBS.disconnect(); if(on) OBS.observe(document.documentElement,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTR}); }
