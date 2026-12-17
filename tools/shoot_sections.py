import os, sys, json, tempfile
from pathlib import Path
_base = Path(__file__).resolve().parent.parent
_tmp = _base.parent / ".dsh-new-page" / "pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
from playwright.sync_api import sync_playwright
out = _base / "screenshots"; out.mkdir(exist_ok=True)
ids = ["notices","stats","books","night","music","bell","rules","faq","contact","colophon","editorial"]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    for name,w,h in [("desktop",1440,900),("mobile",390,844)]:
        ctx=b.new_context(viewport={"width":w,"height":h}, locale="zh-CN")
        page=ctx.new_page(); page.goto("http://127.0.0.1:4173/?v=1", wait_until="load", timeout=60000); page.wait_for_timeout(700)
        if name=="mobile":
            page.screenshot(path=str(out/"mobile-v1-top.png")); page.screenshot(path=str(out/"mobile-v1-full.png"), full_page=True)
        for sid in ids:
            loc=page.locator("#"+sid)
            loc.scroll_into_view_if_needed(); page.wait_for_timeout(650)
            page.screenshot(path=str(out/(name+"-v1-"+sid+".png")))
            print(name, sid, page.evaluate("window.scrollY"), page.evaluate("Math.round(document.getElementById('"+sid+"').getBoundingClientRect().top)"))
        ctx.close()
    b.close()
