/* ===== Home sites: which land table, what kind of view and bank, and how the recorded value was built =====
   Land value = (home site price x size and other adjustments + utilities) x neighborhood modifier x plat modifier.
   A price from the land tables is fair to compare only inside one neighborhood, because the modifiers come after it. So homes are compared on the home site value the county recorded, which already has them */
const UTILS=[20000,10000,30000,40000,50000,20600,15000,44000,6000,4000]; /* utility amounts found in the county's land file, most common first */
const LTP=(()=>{ const o={}; for(const k in LTM){ const i=k.indexOf("@"); if(i>0) (o[k.slice(0,i)]=o[k.slice(0,i)]||[]).push([new Set(k.slice(i+1).split(",")),k]); } return o; })();
const SITEV={1:"Fair view",2:"Average view",3:"Good view",4:"Very good view",5:"Excellent view",6:"Prime view"},BANKS={1:"no bank",2:"low bank",3:"medium bank",4:"high bank"};
const modOf=p=>{ const m=LMOD[p.nbc]; if(!m) return null; const k=m[3][p.pl]; return {n:m[0]/100,k:k?k[0]/100:1,bn:m[1]/100,bk:k?k[1]/100:1,plat:!!k,open:!!m[4]&&!k}; };
/* the land table for a home. A subset code in the data always wins. Returns the code and how sure it is: 0 from the data, 1 to 3 as in LTS */
function tableOf(p){ const c=String(p.sub??"").match(/^\d{1,3}/); if(c&&!p.sm) return [String(+c[0]),0]; if(!p.lb) return null; const k=p.nbc+"|"+(p.lm||""); for(const [S_,q] of LTP[k]||[]) if(S_.has(p.pl)&&LTM[q][p.lb]) return [LTM[q][p.lb],LTS[q][p.lb]]; return LTM[k]&&LTM[k][p.lb]?[LTM[k][p.lb],LTS[k][p.lb]]:null; }
/* p.ls is what home sites are compared on: the value the county recorded for the home site, exactly as downloaded. A lot that is only partly on the roll says nothing about its site, so it gets none.
   lu only explains that value: the utility amount that makes this year's formula land on it, or null when none does. The formula never produces a value the page uses */
function siteFit(p){ delete p.ls; delete p.lu; if(!p.lb||!p.lh) return; const f=p.lf||1; if(p.lh>=p.lb*f*.5) p.ls=p.lh; const m=modOf(p); if(!m) return; p.lu=null; const g=m.n*m.k; for(const x of p.use==="Condo"||p.use==="Cabin or recreation"||!p.sf?[...UTILS,0]:UTILS) if(Math.abs((p.lb*f+x)*g-p.lh)<=Math.max(100,p.lh*.0006)){ p.lu=x; break; } }
function applyTables(P){ if(!Object.keys(LTAB).length) return; /* the public page is built with the answers already worked out, and without the tables */
  for(const p of P){ const t=tableOf(p); if(t){ p.sub=t[0]; if(t[1]) p.sm=t[1]; else delete p.sm; } else { p.sub=null; delete p.sm; } const T=t&&LTAB[t[0]],k=p.nbc+"|"+(p.lm||""); delete p.vg; delete p.bk; delete p.vt;
    if(T){ if(T[5]!==null&&T[5]!==undefined) p.vg=T[5]&&t[1]===3?9:T[5]; if(T[6]&&t[1]!==3) p.bk=T[6]; } else if(p.lb&&LTV[k]&&LTV[k].includes(p.lb)) p.vg=9;
    if(p.vg>0){ p.vt=1; if(!p.view||p.view==="None") p.view=p.vg===9?"Table":"T"+p.vg; } else if(p.vg===0&&!p.view) p.view="None";
    p.cy=LMOD[p.nbc]&&LMOD[p.nbc][2]||0; siteFit(p); } }
const tabName=c=>{ const t=LTAB[c]; return t?`${c}, ${t[0]}${t[1]?", "+t[1]:""}`:c?String(c):""; };
/* what is not settled about a home's land. Office only */
function landDoubt(p){ const o=[]; if(!p||!p.lb||!Object.keys(LTAB).length) return o; if(!p.sub) o.push(p.vg===9?"It is a view home site, but the grade is not settled.":"The land table is not known. The county download does not list it."); else if(p.sm===3) o.push("The land table is a best guess. The office's records do not settle it."); if(LMOD[p.nbc]&&p.lh&&p.lu===null) o.push("This year's modifiers do not lead to the home site value on the roll, so those steps are left out."); if(modOf(p)&&modOf(p).open) o.push("A plat here has its own modifier, but the records do not say which plat number."); return o; }
