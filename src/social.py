"""Makes social.png, the picture that shows when a link to the public page is texted or posted.

    CHROME=/usr/bin/google-chrome python3 src/social.py
"""
import base64, os
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); css = open(os.path.join(here, "skagit-tool-style.css")).read()
seal = base64.b64encode(open(os.path.join(here, "seal.png"), "rb").read()).decode()
H = f"""<!DOCTYPE html><meta charset="utf-8"><style>{css}
body{{width:1200px;height:630px;margin:0;background:#fff;font-family:"Public Sans",sans-serif;color:#111;text-align:center}}
i{{display:block;height:150px;background:#1D4F7A}}img{{position:absolute;top:36px;left:485px;width:230px;height:230px;border-radius:50%;border:8px solid #fff;background:#fff}}
h1{{font-size:70px;line-height:1.12;margin:148px 60px 0;letter-spacing:-.5px;text-wrap:balance}}p{{font-size:36px;font-weight:600;margin:26px 0 0}}</style>
<body><i></i><img src="data:image/png;base64,{seal}"><h1>What did homes like yours sell for?</h1><p>Comparable Sales, Skagit County Assessor</p></body>"""
with sync_playwright() as p:
    path = os.environ.get("CHROME"); b = p.chromium.launch(**({"executable_path": path} if path else {}))
    g = b.new_page(viewport={"width": 1200, "height": 630}); g.set_content(H); g.wait_for_timeout(500); g.screenshot(path=os.path.join(os.path.dirname(here), "social.png")); b.close()
