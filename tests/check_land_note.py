"""Checks that the note about land is true, not just present, on the page and in the report.

    python3 tests/check_land_note.py

It may say land explains part of the difference only when the land runs the same way as the prices.
"""
import os
from playwright.sync_api import sync_playwright
PAGE = 'file://' + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'index.html')
JS = """()=>{const A=__app,S=A.S,mid=a=>{a=[...a].sort((x,y)=>x-y);const m=a.length>>1;return a.length%2?a[m]:(a[m-1]+a[m])/2},o={homes:0,explains:0,states:0,wrong:[]};
 for(const p of S.D.parcels.filter(p=>p.sf>0&&p.av&&p.id.length>2).filter((_,i)=>i%31===9)){A.setSub(p.id);S.top=true;S.gone.clear();A.retop();const c=A.chosen();if(!c.length)continue;o.homes++;
  const m=A.gist(c).replace(/<[^>]+>/g,' ').match(/Most of these homes have (more|less) land(, which may explain)?/),t=A.meaning(c).t;if(!!m!==/Keep land in mind/.test(t)){o.wrong.push(p.id);continue}if(!m)continue;
  const price=mid(c.map(r=>r.c.sale.price)),same=m[1]==='more'?price>S.subj.av:price<S.subj.av,says=!!m[2];says?o.explains++:o.states++;if(says!==same||says!==/may explain/.test(t))o.wrong.push(p.id)}
 return o}"""
with sync_playwright() as p:
    g = p.chromium.launch(**({"executable_path":os.environ["CHROME"]} if os.environ.get("CHROME") else {})).new_page(); g.set_default_timeout(200000); g.route('**/*skagitcountywa.gov/**', lambda r: r.abort()); g.goto(PAGE)
    g.wait_for_function('()=>__app.S.D.parcels.length>5000'); r = g.evaluate(JS); print(r); assert not r['wrong']
