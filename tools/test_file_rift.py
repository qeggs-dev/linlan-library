import os,tempfile
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True); c=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=c.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
 pg.goto((_b/"index.html").as_uri(),wait_until="load"); pg.wait_for_timeout(500)
 print("file initial",pg.url[-90:], "zone",pg.evaluate("window.__LINLAN__.getRiftZone()"), "seen",pg.evaluate("localStorage.getItem('linlan-seen')"))
 pg.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('hourStep4').scrollIntoView({block:'center'})"); pg.wait_for_timeout(900)
 print("file zone",pg.evaluate("window.__LINLAN__.getRiftZone()"),"rift",pg.evaluate("sessionStorage.getItem('linlan-rift')"))
 try: pg.reload(wait_until="load",timeout=10000)
 except Exception as e: print("reload exc",repr(e)[:100])
 pg.wait_for_timeout(1200)
 print("after file reload url",pg.url[-100:], "title",pg.title(), "errs",errs[:3])
 b.close()
