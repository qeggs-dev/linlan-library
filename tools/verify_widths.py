import os, sys, json, tempfile
from pathlib import Path
_base=Path(__file__).resolve().parent.parent
_tmp=_base.parent/".dsh-new-page"/"pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
from playwright.sync_api import sync_playwright
res={}
with sync_playwright() as p:
    b=p.chromium.launch(channel="msedge", headless=True)
    for w in [1920, 1280, 1024, 768, 390, 360, 320]:
        ctx=b.new_context(viewport={"width":w,"height":900 if w>=1000 else 844}, locale="zh-CN")
        pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://127.0.0.1:4173/home.html?v=1", wait_until="load"); pg.wait_for_timeout(400)
        pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
        ys=[0,0.2,0.4,0.6,0.8,1.0]
        h=pg.evaluate("document.documentElement.scrollHeight - innerHeight")
        over=[]
        for t in ys:
            pg.evaluate("y => scrollTo(0,y)", int(h*t)); pg.wait_for_timeout(120)
            d=pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
            if d>0: over.append([t,d])
        res[w]={"overflow":over,"pageErrors":errs[:3],"docH":pg.evaluate("document.documentElement.scrollHeight")}
        ctx.close()
    # file:// smoke test (same directory)
    fctx=b.new_context(viewport={"width":1440,"height":900}, locale="zh-CN")
    fp=fctx.new_page(); ferr=[]; fp.on("pageerror", lambda e: ferr.append(str(e)))
    fpath=(_base/"home.html").as_uri()
    fp.goto(fpath, wait_until="load"); fp.wait_for_timeout(500)
    fi=fp.evaluate("({title:document.title, ed:document.body.getAttribute('data-edition'), ready:document.body.classList.contains('is-ready'), lead:document.getElementById('leadChar').textContent, stats:document.getElementById('statsGrid').children.length, w:innerWidth, sw:document.documentElement.scrollWidth, css:document.styleSheets.length, imgs:[...document.images].map(i=>i.complete&&i.naturalWidth>0)})")
    res["file"]={"info":fi,"errors":ferr[:3]}
    fp.reload(wait_until="load"); fp.wait_for_timeout(400); res["file"]["afterReloadEd"]=fp.evaluate("document.body.getAttribute('data-edition')")
    fctx.close(); b.close()
(_base/"docs"/"verification-widths.json").write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(res,ensure_ascii=True)[:2000])
