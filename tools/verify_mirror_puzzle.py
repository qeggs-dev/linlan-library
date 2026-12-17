# -*- coding: utf-8 -*-
"""对页馆《回望的座位》最终 Edge 验收（lead 统一执行）。"""
import os, sys, json, tempfile, time
from pathlib import Path
_base = Path(__file__).resolve().parent.parent
_tmp = _base.parent / ".dsh-new-page" / "pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"
SHOTS = _base / "screenshots"
report = {"checks": [], "errors": []}
def check(name, cond, detail=None):
    report["checks"].append({"name": name, "ok": bool(cond), "detail": detail if detail is not None else ""})
    print(("ok   " if cond else "FAIL: ")+name, ("" if cond else str(detail)[:300]), flush=True)
def bind(pg, errs, bad):
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
    pg.on("response", lambda r: bad.append(str(r.status)+" "+r.url) if r.status>=400 else None)
def wait_frame(pg, suffix, timeout=9000):
    limit=time.time()+timeout/1000
    while time.time()<limit:
        for f in pg.frames:
            if f==pg.main_frame: continue
            try:
                if f.url.split("?")[0].endswith(suffix) and f.evaluate("document.readyState") in ("interactive","complete"):
                    return f
            except Exception: pass
        pg.wait_for_timeout(100)
    raise RuntimeError("frame not found: "+suffix+"; got "+str([f.url for f in pg.frames]))
def top_reload(pg, suffix):
    before=pg.url; pg.reload(wait_until="load"); f=wait_frame(pg,suffix); f.wait_for_timeout(550); return f, pg.url==before
def wait_rift(pg, want, timeout=3000):
    limit=time.time()+timeout/1000
    while time.time()<limit:
        got=pg.evaluate("sessionStorage.getItem('linlan-rift')")
        if got==want: return got
        pg.wait_for_timeout(100)
    return pg.evaluate("sessionStorage.getItem('linlan-rift')")

SUBS = [
    ("seats", "mirror-seats", "mirror-seats.html", "#mirrorSeatsInvite", ["反座厅", "编辑", "装订", "左边"]),
    ("bind", "mirror-bind", "mirror-bind.html", "#mirrorBindInvite", ["装订台", "装订", "编目", "左边"]),
    ("proof", "mirror-proof", "mirror-proof.html", "#mirrorProofInvite", ["红笔校样间", "校对", "两端", "编目", "相邻"]),
    ("pupil", "mirror-pupil", "mirror-pupil.html", "#mirrorPupilInvite", ["对瞳室", "回望", "红笔"]),
];
LEAKS=["第三号", "三号椅", "3号椅", "第三把", "校对坐在第"]
with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge", headless=True)
    ctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN")
    pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE+"/", wait_until="load"); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(650)
    top0=pg.url
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.evaluate("document.getElementById('editorialSign').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
    check("home editorial sign arms mirror", f.evaluate("window.__LINLAN__.getRiftZone()")=="mirror" and pg.evaluate("sessionStorage.getItem('linlan-rift')")=="mirror")
    f, same = top_reload(pg, "/planes/mirror.html")
    check("refresh at 校样批注 → 对页馆 inside iframe; URL unchanged", same and pg.url==top0 and f.evaluate("document.body.dataset.plane")=="mirror" and "对页馆" in pg.title())
    check("initial: story visible, gate/invites/ending hidden; backlink locked; lookBack & blink present",
          f.evaluate("document.body.dataset.plane")=="mirror" and "您看见我们了" in f.inner_text("h1")
          and f.locator("#mirrorGate").is_hidden() and f.locator(".mirror-invite:visible").count()==0
          and f.locator("#mirrorDoor").is_hidden() and f.locator("#mirrorBack").is_hidden()
          and f.locator("#lookBack").is_visible() and f.locator("#blink").is_visible())
    f.locator("#lookBack").scroll_into_view_if_needed(); f.click("#lookBack"); f.wait_for_timeout(250)
    check("first lookBack: awake saved; gate 「回望您的那一位，坐的是几号椅？」 + 4 invites shown; links/ending still locked",
          f.inner_text("#mirrorGateTitle")=="回望您的那一位，坐的是几号椅？" and f.locator("#mirrorGate").is_visible()
          and f.locator(".mirror-invite:visible").count()==4 and f.evaluate("localStorage.getItem('linlan-mirror-awake')")=="1"
          and f.evaluate("localStorage.getItem('linlan-mirror-solved')") is None and f.locator("#mirrorDoor").is_hidden()
          and f.locator("#mirrorBack").is_hidden() and "回头了" in f.inner_text("#actOut"))
    attrs=f.evaluate("(()=>{let i=document.getElementById('mirrorGateAnswer');return {type:i.type,inputmode:i.inputMode,min:i.min,max:i.max,step:i.step}})()")
    check("gate uses number input (numeric, min 0 max 999 step 1); no option / free text",
          attrs=={"type":"number","inputmode":"numeric","min":"0","max":"999","step":"1"} and f.locator("select, textarea, [data-mirror-choice]").count()==0 and f.locator("#mirrorGateAnswer[type=number]").count()==1, attrs)
    check("no cross-world attribute and no answer leak in visible page before solve",
          f.locator("[data-next-world]").count()==0 and all(x not in f.inner_text("body") for x in LEAKS) and f.locator("#mirrorDoor").get_attribute("data-next-world") is None)
    for val in ["2","4","0",""]:
        f.fill("#mirrorGateAnswer", val); f.click("#mirrorGateForm button"); f.wait_for_timeout(160)
        check("wrong/empty %r → only 「她还在看您。」; still locked"%val,
              f.inner_text("#mirrorGateOut")=="她还在看您。" and f.locator("#mirrorGateForm").is_visible() and f.evaluate("localStorage.getItem('linlan-mirror-solved')") is None
              and f.locator("#mirrorDoor").is_hidden() and f.locator("#mirrorBack").is_hidden())
    # blink still works after gate; should not reset gate
    f.click("#blink"); f.wait_for_timeout(120)
    check("blink after lookBack keeps old 0.4s feedback and gate intact", "0.4 秒" in f.inner_text("#actOut") and f.locator("#mirrorGate").is_visible() and f.locator("#mirrorGateForm").is_visible())
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/mirror.html"); f.wait_for_timeout(550)
    check("refresh after lookBack keeps awake state: gate and invites visible; ending/back still locked",
          f.locator("#mirrorGate").is_visible() and f.locator(".mirror-invite:visible").count()==4 and f.locator("#mirrorDoor").is_hidden() and f.locator("#mirrorBack").is_hidden())
    for room, view, file, inv, musts in SUBS:
        f.evaluate("document.getElementById('"+inv[1:]+"').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
        check(view+" invite in band arms only "+view, wait_rift(pg,view)==view, pg.evaluate("sessionStorage.getItem('linlan-rift')"))
        f, same = top_reload(pg, "/planes/"+file)
        txt=f.inner_text("body")
        check("→ "+view+": iframe view + title + data-mirror-room", same and f.evaluate("document.body.dataset.plane")=="mirror" and f.evaluate("document.body.dataset.mirrorRoom")==room and musts[0] in pg.title())
        check(view+" clue text present ("+musts[0]+" …)", all(m in txt for m in musts), [m for m in musts if m not in txt])
        check(view+": image loaded; no input/form; no data-next-world; only data-mirror-back (no home return link)",
              f.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and f.locator("input, textarea, select, form").count()==0
              and f.locator("[data-next-world]").count()==0 and f.locator("[data-mirror-back]").count()>0 and f.locator("[data-return]").count()==0)
        check(view+": pre-solve clue page does not leak final answer", all(x not in txt for x in LEAKS))
        pg.screenshot(path=str(SHOTS/("v8-mirror-"+room+".png")))
        f.locator("[data-mirror-back]").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/planes/mirror.html"); f.wait_for_timeout(600)
        check(view+" back → mirror: awake state remains, gate visible; view saved", f.locator("#mirrorGate").is_visible() and pg.evaluate("sessionStorage.getItem('linlan-view')")=="mirror")
    f.fill("#mirrorGateAnswer","3"); f.click("#mirrorGateForm button"); f.wait_for_timeout(400)
    check("answer 3 → success text, form hidden, invites hidden, solved saved",
          f.inner_text("#mirrorGateOut")=="第三号。回望您的，是校对。" and f.locator("#mirrorGateForm").is_hidden()
          and f.locator(".mirror-invite:visible").count()==0 and f.evaluate("localStorage.getItem('linlan-mirror-solved')")=="1", f.inner_text("#mirrorGateOut"))
    check("solved: self-contained ending visible; back link unlocked; no data-next-world",
          f.locator("#mirrorDoor").is_visible() and len(f.inner_text("#mirrorDoor").strip())>10 and f.locator("#mirrorDoor").get_attribute("data-next-world") is None and f.locator("#mirrorBack").is_visible())
    pg.screenshot(path=str(SHOTS/"v8-mirror-puzzle-solved.png"))
    f, same = top_reload(pg, "/planes/mirror.html")
    check("refresh on solved state stays solved: success/ending/back visible, form/invites hidden",
          same and f.evaluate("document.body.dataset.plane")=="mirror" and "第三号" in f.inner_text("#mirrorGateOut") and f.locator("#mirrorGateForm").is_hidden()
          and f.locator(".mirror-invite:visible").count()==0 and f.locator("#mirrorDoor").is_visible() and f.locator("#mirrorBack").is_visible())
    f.locator("#mirrorBack").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1200)
    check("solved mirror: back link returns home inside iframe; URL unchanged; view home", pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home")
    # home re-entry resets via rift.progressKeys
    f.evaluate("document.documentElement.style.scrollBehavior='auto'"); f.evaluate("document.getElementById('editorialSign').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
    f, same = top_reload(pg, "/planes/mirror.html")
    check("re-entering from home resets mirror progress (no old unlock / no skip)",
          same and f.locator("#mirrorGate").is_hidden() and f.locator("#mirrorDoor").is_hidden() and f.locator("#mirrorBack").is_hidden()
          and f.evaluate("localStorage.getItem('linlan-mirror-awake')") is None and f.evaluate("localStorage.getItem('linlan-mirror-solved')") is None)
    check("mirror puzzle flow: no pageerrors / console errors / HTTP≥400", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    for room, view, file, inv, musts in SUBS:
        c=browser.new_context(viewport={"width":390,"height":844}, locale="zh-CN"); mp=c.new_page(); me=[]; mb=[]; bind(mp,me,mb)
        mp.goto(BASE+"/planes/"+file, wait_until="load"); mp.wait_for_timeout(650)
        over=mp.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        ok=over<=0 and not me and not mb and mp.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and mp.locator("[data-mirror-back]").count()>0
        check(view+" mobile 390: no overflow, image loaded, no errors, has back", ok, {"over":over,"errs":me[:2],"bad":mb[:2]})
        if room in ("seats","pupil"): mp.screenshot(path=str(SHOTS/("v8-mirror-mobile-"+room+".png")))
        c.close()
    browser.close()
report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(_base/"docs"/"verification-mirror-puzzle.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("SUMMARY", json.dumps(report["summary"],ensure_ascii=False), flush=True)
if report["errors"]: print("ERRORS",report["errors"],flush=True)
