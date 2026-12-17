import os,tempfile,sys
from pathlib import Path
_b=Path(__file__).resolve().parent.parent
_t=_b.parent/".dsh-new-page"/"pw-temp"; _t.mkdir(parents=True,exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_t); tempfile.tempdir=str(_t)
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True); c=b.new_context(viewport={"width":1440,"height":900},locale="zh-CN"); pg=c.new_page(); errs=[]; bad=[]
 pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" else None); pg.on("response",lambda r:bad.append((r.status,r.url)) if r.status>=400 else None)
 pg.goto("http://127.0.0.1:4173/",wait_until="load"); pg.wait_for_timeout(1200)
 print("top url",pg.url,"title",pg.title())
 print("frames",[(f.url,f.name) for f in pg.frames])
 print("errs",errs[:5],"bad",bad[:5])
 fr=[f for f in pg.frames if f!=pg.main_frame][0]
 print("frame info",fr.evaluate("({title:document.title, ed:document.body.getAttribute('data-edition'), hasApp:!!window.__LINLAN__, trace:window.__LINLAN__&&window.__LINLAN__.getTrace(), hint:!!document.getElementById('riftHint'), snd:!!document.getElementById('soundToggle'), topSound:document.getElementById('soundToggle').classList.contains('topline-sound'), hintDrawer:!!document.querySelector('.hint-drawer'), dock:!!document.querySelector('.sound-dock')})"))
 pg.screenshot(path=str(_b/"screenshots"/"v3-shell-top.png"))
 print("view ss",pg.evaluate("sessionStorage.getItem('linlan-view')"))
 b.close()
