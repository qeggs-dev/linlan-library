import os,tempfile,json
from pathlib import Path
_base=Path(__file__).resolve().parent.parent
_tmp=_base.parent/".dsh-new-page"/"pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
from playwright.sync_api import sync_playwright
out=_base/"screenshots"
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge", headless=True); ctx=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=ctx.new_page()
 for n in range(1,6):
  pg.goto(f"http://127.0.0.1:4173/?v={n}",wait_until="load"); pg.wait_for_timeout(500); pg.screenshot(path=str(out/f"desktop-edition-{n}-top.png"))
  over=pg.evaluate("""() => { const bad=[]; for (const el of document.querySelectorAll('h1,h2,h3,h4,p,li,.lead-title,.hero-title,.book-card,.audio-card,.puzzle')) { if (el.scrollWidth > el.clientWidth + 2) bad.push((el.id||el.className||el.tagName)+':'+el.scrollWidth+'>'+el.clientWidth); } return {doc:document.documentElement.scrollWidth-document.documentElement.clientWidth, bad:bad.slice(0,10)}; }""")
  print(n, json.dumps(over,ensure_ascii=False), pg.title())
 # dialog inner scroll metrics after solve
 pg.goto("http://127.0.0.1:4173/?v=1",wait_until="load"); pg.wait_for_timeout(400)
 pg.evaluate("document.documentElement.style.scrollBehavior='auto'"); pg.fill("#codeInput","2741"); pg.click("#codeSubmit"); pg.wait_for_timeout(500); pg.click("#openEnding"); pg.wait_for_timeout(300)
 m=pg.evaluate("""()=>{const i=document.querySelector('.ending-inner'); const d=document.getElementById('endingDialog'); return {innerSh:i.scrollHeight, innerCh:i.clientHeight, dialogSh:d.scrollHeight,dialogCh:d.clientHeight, overflow:getComputedStyle(i).overflowY}}""")
 print("dialog", json.dumps(m))
 pg.evaluate("document.querySelector('.ending-inner').scrollTop = document.querySelector('.ending-inner').scrollHeight"); pg.wait_for_timeout(200); pg.screenshot(path=str(out/"desktop-v1-ending-bottom.png"))
 b.close()
