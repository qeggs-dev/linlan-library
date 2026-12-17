import os, tempfile
from pathlib import Path
_base=Path(__file__).resolve().parent.parent
_tmp=_base.parent/".dsh-new-page"/"pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
from playwright.sync_api import sync_playwright
out=_base/"screenshots"
with sync_playwright() as p:
    b=p.chromium.launch(channel="msedge", headless=True)
    ctx=b.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=ctx.new_page()
    pg.goto("http://127.0.0.1:4173/?v=1", wait_until="load"); pg.wait_for_timeout(500)
    pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
    for label, js in [("night-start", "document.getElementById('night').getBoundingClientRect().top+scrollY"), ("night-photo", "document.querySelector('.night-photo').getBoundingClientRect().top+scrollY"), ("hours-21", "document.querySelectorAll('.hours-step')[0].getBoundingClientRect().top+scrollY"), ("hours-00", "document.querySelectorAll('.hours-step')[4].getBoundingClientRect().top+scrollY"), ("hours-04", "document.querySelectorAll('.hours-step')[6].getBoundingClientRect().top+scrollY")]:
        y=pg.evaluate(js); pg.evaluate("y => window.scrollTo(0,y)", y); pg.wait_for_timeout(500); pg.screenshot(path=str(out/("desktop-v1-"+label+".png"))); print(label,round(y))
    # scroll ending dialog to bottom to verify footnote visible
    pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
    pg.locator("#codeInput").scroll_into_view_if_needed(); pg.fill("#codeInput","2741"); pg.click("#codeSubmit"); pg.wait_for_timeout(500); pg.click("#openEnding"); pg.wait_for_timeout(200)
    d=pg.evaluate("(()=>{const d=document.getElementById('endingDialog'); return {sh:d.scrollHeight,ch:d.clientHeight,st:d.scrollTop,sr:getComputedStyle(d).overflowY, innerOverflow:getComputedStyle(d.querySelector('.ending-inner')).overflowY};})()")
    print("dialog metrics", d)
    pg.evaluate("document.getElementById('endingDialog').scrollTop=document.getElementById('endingDialog').scrollHeight")
    pg.wait_for_timeout(300); pg.screenshot(path=str(out/"desktop-v1-ending-bottom.png"))
    b.close()
