import os,tempfile,sys
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from playwright.sync_api import sync_playwright
out=_b/"screenshots"
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True)
 for pid in ["echo","stair"]:
  c=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=c.new_page(); errs=[]; bad=[]
  pg.on("pageerror",lambda e: errs.append(str(e))); pg.on("console",lambda m: errs.append("console:"+m.text) if m.type=="error" else None); pg.on("response",lambda r: bad.append(str(r.status)+" "+r.url) if r.status>=400 else None)
  pg.goto(f"http://127.0.0.1:4173/planes/{pid}.html",wait_until="load"); pg.wait_for_timeout(700)
  print(pid,"title",pg.title(),"overflow",pg.evaluate("document.documentElement.scrollWidth-innerWidth"),"errs",errs[:2],bad[:2])
  pg.screenshot(path=str(out/f"v4-{pid}-top.png"))
  pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
  if pid=="echo":
   pg.locator("#dial").scroll_into_view_if_needed()
   for i in range(9): pg.click("#dial"); pg.wait_for_timeout(40)
   print("echo door",pg.locator("#echoDoor").is_visible(),"lines",pg.locator("#transcript p").count(),"dialDisabled",pg.locator("#dial").is_disabled())
   pg.locator("#echoDoor").scroll_into_view_if_needed(); pg.wait_for_timeout(250); pg.screenshot(path=str(out/"v4-echo-door.png"))
   pg.click("#hang"); print("echo after hang door",pg.locator("#echoDoor").is_visible(),"dialEnabled",not pg.locator("#dial").is_disabled()); pg.click("#dial"); pg.wait_for_timeout(100); print("redial first line count",pg.locator("#transcript p").count())
  else:
   pg.locator("#climb").scroll_into_view_if_needed()
   for i in range(7): pg.click("#climb"); pg.wait_for_timeout(70)
   print("stair",pg.inner_text("#stepNo"),pg.inner_text("#stepMsg"),pg.locator("#stairDoor").is_visible(),pg.locator("#climb").is_disabled())
   pg.locator("#stairDoor").scroll_into_view_if_needed(); pg.wait_for_timeout(250); pg.screenshot(path=str(out/"v4-stair-door.png"))
  print("errs end",errs[:3],bad[:3]); c.close()
  c=b.new_context(viewport={"width":390,"height":844},locale="zh-CN"); pg=c.new_page(); pg.goto(f"http://127.0.0.1:4173/planes/{pid}.html",wait_until="load"); pg.wait_for_timeout(500); pg.screenshot(path=str(out/f"v4-mobile-{pid}.png")); print("mobile",pid,"overflow",pg.evaluate("document.documentElement.scrollWidth-innerWidth")); c.close()
 b.close()
