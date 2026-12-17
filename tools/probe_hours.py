import os, sys, json, tempfile
from pathlib import Path
_base=Path(__file__).resolve().parent.parent
_tmp=_base.parent/".dsh-new-page"/"pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge", headless=True); ctx=b.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=ctx.new_page()
 pg.goto("http://127.0.0.1:4173/?v=1", wait_until="load"); pg.wait_for_timeout(600)
 pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(200)
 print("at top", pg.evaluate("window.scrollY"), pg.locator("#hoursClock").inner_text())
 geo=pg.evaluate("""() => { const h=document.getElementById('hours'); const st=document.querySelector('.hours-sticky'); const ss=document.getElementById('hoursSteps'); return {hoursTop:h.getBoundingClientRect().top+scrollY, hoursH:h.offsetHeight, stickyH:st.offsetHeight, stepsTop:ss.getBoundingClientRect().top+scrollY, stepsH:ss.offsetHeight, steps:[...document.querySelectorAll('.hours-step')].map(e=>({top:e.getBoundingClientRect().top+scrollY,h:e.offsetHeight})), scrollY:scrollY, vh:innerHeight}; }""")
 print(json.dumps(geo))
 for i in range(7):
  pg.evaluate("i => { const el=document.querySelectorAll('.hours-step')[i]; el.scrollIntoView({block:'center'}); }", i); pg.wait_for_timeout(300)
  out=pg.evaluate("""(i)=>{const r=document.querySelectorAll('.hours-step')[i].getBoundingClientRect(); const a=[...document.querySelectorAll('.hours-step')].findIndex(e=>e.classList.contains('is-active')); return {i, scrollY:scrollY, top:Math.round(r.top), bottom:Math.round(r.bottom), clock:document.getElementById('hoursClock').textContent, active:a};}""", i)
  print(json.dumps(out))
 # test by absolute scroll offset
 pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(200)
 print("after scroll0", pg.locator("#hoursClock").inner_text())
for f in []: pass
