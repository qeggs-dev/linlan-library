import os,tempfile,sys
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:4173"
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True)
 c=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=c.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" else None)
 pg.goto(BASE+"/planes/zero.html",wait_until="load"); pg.wait_for_timeout(500); pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
 print("init gate",pg.locator("#zeroGate").is_hidden(),"zeroDoor",pg.locator("#zeroDoor").is_hidden(),"invites",pg.locator(".zero-invite:visible").count(),"returnHidden",pg.locator("#returnWrap").is_hidden())
 for i in range(7): pg.click("#register"); pg.wait_for_timeout(40)
 pg.wait_for_timeout(500)
 print("after7 awake",pg.evaluate("document.body.classList.contains('awake')"),"zeroDoorHidden",pg.locator("#zeroDoor").is_hidden(),"invites",pg.locator(".zero-invite:visible").count(),"msg",pg.inner_text("#registerMsg"))
 print("rift before",pg.evaluate("sessionStorage.getItem('linlan-rift')"))
 pg.evaluate("document.getElementById('seatInvite').scrollIntoView({block:'center'})"); pg.wait_for_timeout(700)
 print("seat rift",pg.evaluate("sessionStorage.getItem('linlan-rift')"),"seatInviteVisible",pg.locator("#seatInvite").is_visible())
 pg.fill("#readerName","访客"); pg.click("#nameForm button"); pg.wait_for_timeout(180); print("name immediate",pg.inner_text("#nameOut"))
 pg.wait_for_timeout(3000); print("name late",pg.inner_text("#nameOut"),"gateHidden",pg.locator("#zeroGate").is_hidden(),"named",pg.evaluate("localStorage.getItem('linlan-zero-named')"))
 pg.evaluate("document.getElementById('gateTitle').scrollIntoView({block:'center'})"); pg.wait_for_timeout(700)
 print("rift at gate (expect maybe none; zero-zero invite might enter?)",pg.evaluate("sessionStorage.getItem('linlan-rift')"))
 pg.fill("#gateAnswer","37"); pg.click("#gateForm button"); pg.wait_for_timeout(200); print("wrong",pg.inner_text("#gateOut"),"door hidden",pg.locator("#zeroDoor").is_hidden())
 pg.fill("#gateAnswer","38"); pg.click("#gateForm button"); pg.wait_for_timeout(800); print("right",pg.inner_text("#gateOut"),"door visible",pg.locator("#zeroDoor").is_visible(),"rift",pg.evaluate("sessionStorage.getItem('linlan-rift')"),"ret",not pg.locator("#returnWrap").is_hidden(),"solved",pg.evaluate("localStorage.getItem('linlan-zero-solved')"))
 print("errors",errs[:5]); pg.screenshot(path=str(_b/"screenshots"/"v4-zero-gate-solved.png"))
 c.close(); b.close()
