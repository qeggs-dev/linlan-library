import os,tempfile
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True); c=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=c.new_page()
 pg.goto("http://127.0.0.1:4173/?v=1",wait_until="load"); pg.wait_for_timeout(500)
 print(pg.evaluate("({puzzleTop:document.getElementById('puzzle').getBoundingClientRect().top+scrollY, puzzleH:document.getElementById('puzzle').offsetHeight, hour4Top:document.getElementById('hourStep4').getBoundingClientRect().top+scrollY, hour4H:document.getElementById('hourStep4').offsetHeight, signTop:document.getElementById('editorialSign').getBoundingClientRect().top+scrollY, editorialTop:document.getElementById('editorial').getBoundingClientRect().top+scrollY, editorialH:document.getElementById('editorial').offsetHeight, docH:document.documentElement.scrollHeight})"))
 pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
 for href in ["#hourStep4","#puzzle","#editorialSign"]:
  pg.evaluate("h=>document.querySelector('.anomaly-places a[href=\"'+h+'\"]').click()",href)
  pg.wait_for_timeout(700)
  print(href, pg.evaluate("({y:Math.round(scrollY), z:window.__LINLAN__.getRiftZone(), ck:document.getElementById('hoursClock').textContent})"))
 pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(500); pg.evaluate("document.documentElement.style.scrollBehavior='smooth'")
 pg.evaluate("document.querySelector('.anomaly-places a[href=\"#puzzle\"]').click()"); 
 for i in range(8):
  pg.wait_for_timeout(500); print('smooth',i,pg.evaluate("({y:Math.round(scrollY),z:window.__LINLAN__.getRiftZone()})"))
 b.close()
