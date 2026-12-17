import os,tempfile,sys
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from playwright.sync_api import sync_playwright
def waitframe(pg,suf,timeout=8000):
 for _ in range(int(timeout/100)):
  for f in pg.frames:
   if f.url.split('?')[0].endswith(suf):
    try:
     if f.evaluate("document.readyState")=="complete": return f
    except: pass
  pg.wait_for_timeout(100)
 raise RuntimeError("no frame "+suf+" "+str([x.url for x in pg.frames]))
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True); c=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=c.new_page(); errs=[]
 pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" else None)
 pg.goto("http://127.0.0.1:4173/",wait_until="load"); f=waitframe(pg,"/home.html"); f.wait_for_timeout(700)
 top0=pg.url
 print("start",pg.url,"| top title",pg.title(),"| frame",f.url,"seen",f.evaluate("window.__LINLAN__.getTrace()"))
 f.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('hourStep4').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
 print("home zone",f.evaluate("window.__LINLAN__.getRiftZone()"),"rift",pg.evaluate("sessionStorage.getItem('linlan-rift')"),"clock",f.inner_text("#hoursClock"),"line",f.inner_text("#hoursLine"))
 pg.reload(wait_until="load"); f=waitframe(pg,"/planes/zero.html"); f.wait_for_timeout(600)
 print("after reload1",pg.url,"| frame",f.url,"| title",pg.title(),"| top same",pg.url==top0,"| body plane",f.evaluate("document.body.dataset.plane"),"visit",f.inner_text("#visitNo"))
 pg.reload(wait_until="load"); f=waitframe(pg,"/planes/zero.html"); f.wait_for_timeout(500); print("reload in zero stays zero: visit",f.inner_text("#visitNo"),"top same",pg.url==top0)
 for _ in range(7): f.click("#register"); f.wait_for_timeout(60)
 f.wait_for_timeout(800)
 print("zero door hidden?",f.evaluate("document.getElementById('zeroDoor').hidden"),"rift",pg.evaluate("sessionStorage.getItem('linlan-rift')"),"door rect",f.evaluate("(()=>{let r=document.getElementById('zeroDoor').getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom),innerHeight]})()"))
 pg.reload(wait_until="load"); f=waitframe(pg,"/planes/mirror.html"); f.wait_for_timeout(600); print("after zero->mirror",pg.url,"| frame",f.url,"| plane",f.evaluate("document.body.dataset.plane"),"| top same",pg.url==top0)
 f.locator("#lookBack").scroll_into_view_if_needed(); f.click("#lookBack"); f.wait_for_timeout(700)
 print("mirror door",f.evaluate("document.getElementById('mirrorDoor').hidden"),"rift",pg.evaluate("sessionStorage.getItem('linlan-rift')"))
 pg.reload(wait_until="load"); f=waitframe(pg,"/planes/flesh.html"); f.wait_for_timeout(600); print("after mirror->flesh",pg.url,"| frame",f.url,"| plane",f.evaluate("document.body.dataset.plane"))
 for _ in range(7): f.click("#nextPage"); f.wait_for_timeout(100)
 f.wait_for_timeout(800); print("flesh door",f.evaluate("document.getElementById('fleshDoor').hidden"),"rift",pg.evaluate("sessionStorage.getItem('linlan-rift')"), "rect",f.evaluate("(()=>{let r=document.getElementById('fleshDoor').getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom),innerHeight]})()"))
 pg.reload(wait_until="load"); f=waitframe(pg,"/planes/zero.html"); f.wait_for_timeout(600); print("after flesh->zero",pg.url,"| frame",f.url,"| top same",pg.url==top0)
 print("errs",errs[:5])
 pg.screenshot(path=str(_b/"screenshots"/"v3-flow-zero-after-cycle.png"))
 b.close()
