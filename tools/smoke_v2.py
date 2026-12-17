import os,tempfile,json
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True); ctx=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=ctx.new_page()
 errs=[]; pg.on("pageerror",lambda e: errs.append(str(e))); pg.on("console",lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
 pg.goto("http://127.0.0.1:4173/?v=1",wait_until="load"); pg.wait_for_timeout(700)
 print("initial", pg.evaluate("({trace:window.__LINLAN__&&window.__LINLAN__.getTrace(),zone:document.body.getAttribute('data-rift-zone'),seen:localStorage.getItem('linlan-seen'),seals:document.getElementById('traceSeals').innerText.replace(/\\n/g,'|'),heard:document.getElementById('traceHeard').innerText})"))
 print("errs so far",errs[:4])
 pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
 pg.evaluate("document.getElementById('hourStep4').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500)
 print("hour4", pg.evaluate("({zone:document.body.getAttribute('data-rift-zone'),rift:sessionStorage.getItem('linlan-rift'),hint:document.getElementById('riftHint').innerText,hidden:document.getElementById('riftHint').hidden,clock:document.getElementById('hoursClock').innerText})"))
 pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(400)
 print("top", pg.evaluate("({zone:document.body.getAttribute('data-rift-zone'),rift:sessionStorage.getItem('linlan-rift'),hidden:document.getElementById('riftHint').hidden})"))
 pg.locator("#puzzle").scroll_into_view_if_needed(); pg.wait_for_timeout(500)
 print("puzzle", pg.evaluate("({zone:document.body.getAttribute('data-rift-zone'),rift:sessionStorage.getItem('linlan-rift'),hint:document.getElementById('riftHint').innerText})"))
 pg.evaluate("document.getElementById('editorialSign').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500)
 print("editorial", pg.evaluate("({zone:document.body.getAttribute('data-rift-zone'),rift:sessionStorage.getItem('linlan-rift'),hint:document.getElementById('riftHint').innerText})"))
 pg.screenshot(path=str(_b/"screenshots"/"v2-editorial-anomaly.png"), full_page=False)
 print("errs",errs[:8]); b.close()
