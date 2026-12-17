import os,tempfile,json
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
from playwright.sync_api import sync_playwright
out=_b/"screenshots"
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True)
 for plane in ["zero","flesh","mirror"]:
  ctx=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=ctx.new_page(); errs=[]
  pg.on("pageerror",lambda e: errs.append(str(e))); pg.on("console",lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
  pg.goto(f"http://127.0.0.1:4173/planes/{plane}.html",wait_until="load"); pg.wait_for_timeout(700)
  print(plane, "title", pg.title(), "docW", pg.evaluate("document.documentElement.scrollWidth"), "overflow", pg.evaluate("document.documentElement.scrollWidth-innerWidth"), "errs",errs[:3])
  pg.screenshot(path=str(out/f"v2-{plane}-top.png"))
  pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
  if plane=="zero":
   for i in range(7):
    pg.click("#register"); pg.wait_for_timeout(80)
   print(" zero state", pg.inner_text("#registerMsg"), pg.evaluate("document.body.className"))
   pg.evaluate("document.getElementById('nameForm').scrollIntoView({block:'center'})"); pg.fill("#readerName","测试读者"); pg.click("#nameForm button"); pg.wait_for_timeout(300)
   print(" zero name", pg.inner_text("#nameOut")[:80])
   pg.screenshot(path=str(out/"v2-zero-registered.png"))
  if plane=="flesh":
   for i in range(7):
    pg.click("#nextPage"); pg.wait_for_timeout(120)
   print(" flesh last", pg.inner_text("#pageNo"), pg.inner_text("#pageText")[:100], "next hidden", pg.locator("#nextPage").is_hidden(), "back hidden", pg.locator("#climbBack").is_hidden())
   pg.screenshot(path=str(out/"v2-flesh-page7.png"))
  if plane=="mirror":
   pg.mouse.move(1100,300); pg.wait_for_timeout(200); pg.click("#lookBack"); pg.wait_for_timeout(300); pg.click("#blink"); pg.wait_for_timeout(300)
   print(" mirror act", pg.inner_text("#actOut"), "| seen:", pg.inner_text("#seenReport")[:120], "| heard:", pg.inner_text("#heardReport")[:120], "| visit:",pg.inner_text("#visitNo"))
   pg.screenshot(path=str(out/"v2-mirror-actions.png"))
  pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(500); pg.screenshot(path=str(out/f"v2-{plane}-bottom.png"))
  print(" tail overflow",pg.evaluate("document.documentElement.scrollWidth-innerWidth"),"errs end",errs[:4])
  ctx.close()
 # mobile
 for plane in ["zero","flesh","mirror"]:
  ctx=b.new_context(viewport={"width":390,"height":844},locale="zh-CN"); pg=ctx.new_page(); pg.goto(f"http://127.0.0.1:4173/planes/{plane}.html",wait_until="load"); pg.wait_for_timeout(500); pg.screenshot(path=str(out/f"v2-mobile-{plane}.png")); print("mobile",plane,"overflow",pg.evaluate("document.documentElement.scrollWidth-innerWidth")); ctx.close()
 b.close()
