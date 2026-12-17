# -*- coding: utf-8 -*-
"""食书层《第一口，几画？》最终 Edge 验收（lead 统一执行）。"""
import os, sys, json, tempfile, time, re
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
    ("bite", "flesh-bite", "flesh-bite.html", "#biteInvite", ["咬痕廊", "口", "缺口"]),
    ("pan", "flesh-pan", "flesh-pan.html", "#panInvite", ["反刍盆", "交", "今", "肯", "爵"]),
    ("tube", "flesh-tube", "flesh-tube.html", "#tubeInvite", ["听胃管", "kěn"]),
    ("sew", "flesh-sew", "flesh-sew.html", "#sewInvite", ["缝字台", "口三画", "止四画", "月四画", "声旁"]),
];
with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge", headless=True)
    ctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN")
    pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE+"/", wait_until="load"); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(650)
    top0=pg.url
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.evaluate("document.getElementById('puzzle').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
    check("home card arms flesh", f.evaluate("window.__LINLAN__.getRiftZone()")=="flesh" and pg.evaluate("sessionStorage.getItem('linlan-rift')")=="flesh")
    f, same = top_reload(pg, "/planes/flesh.html")
    check("refresh at 闭架书库 → 食书层 inside iframe; URL unchanged", same and pg.url==top0 and f.evaluate("document.body.dataset.plane")=="flesh" and "食书层" in pg.title())
    gate=f.locator("#fleshGate")
    check("initial: cover page, no gate/invites/ending, both return links locked; next visible",
          f.evaluate("document.body.dataset.plane")=="flesh" and f.locator("#pageNo").inner_text().find("封面")>=0 and gate.is_hidden()
          and f.locator(".flesh-invite:visible").count()==0 and f.locator("#fleshDoor").is_hidden()
          and f.locator("#climbBack").is_hidden() and f.locator("#fleshBack").is_hidden() and f.locator("#nextPage").is_visible())
    for _ in range(7): f.click("#nextPage"); f.wait_for_timeout(80)
    f.wait_for_timeout(400)
    check("7 turns: page 7 with 「回」 still intact; next hidden", "第 7 页" in f.inner_text("#pageNo") and "「回」" in f.inner_text("#pageText") and f.locator("#nextPage").is_hidden())
    check("after page 7: gate 「第一口，几画？」 + 4 inplane invites; awake saved; links/ending still locked",
          gate.is_visible() and "第一口，几画？" in f.inner_text("#fleshGateTitle") and f.locator(".flesh-invite:visible").count()==4
          and f.evaluate("localStorage.getItem('linlan-flesh-awake')")=="1" and f.evaluate("localStorage.getItem('linlan-flesh-solved')") is None
          and f.locator("#fleshDoor").is_hidden() and f.locator("#climbBack").is_hidden() and f.locator("#fleshBack").is_hidden())
    attrs=f.evaluate("(()=>{let i=document.getElementById('fleshGateAnswer');return {type:i.type,inputmode:i.inputMode,min:i.min,max:i.max,step:i.step}})()")
    check("gate uses number input (numeric, min 0 max 999 step 1); no option / free text",
          attrs=={"type":"number","inputmode":"numeric","min":"0","max":"999","step":"1"} and f.locator("select, textarea, [data-flesh-choice]").count()==0 and f.locator("#fleshGateAnswer[type=number]").count()==1, attrs)
    check("no cross-world attribute and no answer leak in visible story before solve",
          f.locator("[data-next-world]").count()==0 and all(x not in f.inner_text("body") for x in ["啃","十一画","11 画"]) and f.locator("#fleshDoor").get_attribute("data-next-world") is None)
    for val in ["12","10","37",""]:
        f.fill("#fleshGateAnswer", val); f.click("#fleshGateForm button"); f.wait_for_timeout(160)
        check("wrong/empty %r → only 「它还在嚼。」; still locked"%val,
              f.inner_text("#fleshGateOut")=="它还在嚼。" and f.locator("#fleshGateForm").is_visible() and f.evaluate("localStorage.getItem('linlan-flesh-solved')") is None
              and f.locator("#fleshDoor").is_hidden() and f.locator("#climbBack").is_hidden() and f.locator("#fleshBack").is_hidden())
    # same-stay reload keeps awake state and gate, no need to flip again
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/flesh.html"); f.wait_for_timeout(550)
    check("refresh after page 7 keeps wake state: page 7 text, gate and invites visible, links still locked",
          "「回」" in f.inner_text("#pageText") and f.locator("#fleshGate").is_visible() and f.locator(".flesh-invite:visible").count()==4
          and f.locator("#fleshDoor").is_hidden() and f.locator("#climbBack").is_hidden() and f.locator("#fleshBack").is_hidden())
    for room, view, file, inv, musts in SUBS:
        f.evaluate("document.getElementById('"+inv[1:]+"').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
        check(view+" invite in band arms only "+view, wait_rift(pg,view)==view, pg.evaluate("sessionStorage.getItem('linlan-rift')"))
        f, same = top_reload(pg, "/planes/"+file)
        txt=f.inner_text("body")
        check("→ "+view+": iframe view + title + data-flesh-room", same and f.evaluate("document.body.dataset.plane")=="flesh" and f.evaluate("document.body.dataset.fleshRoom")==room and musts[0] in pg.title())
        check(view+" clue text present ("+musts[0]+" …)", all(m in txt for m in musts), [m for m in musts if m not in txt])
        check(view+": image loaded; no input/form; no data-next-world; only data-flesh-back (no home return link)",
              f.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and f.locator("input, textarea, select, form").count()==0
              and f.locator("[data-next-world]").count()==0 and f.locator("[data-flesh-back]").count()>0 and f.locator("[data-return]").count()==0)
        check(view+": pre-solve clue page does not leak final answer", all(x not in txt for x in ["啃","十一画","11 画"]))
        pg.screenshot(path=str(SHOTS/("v8-flesh-"+room+".png")))
        f.locator("[data-flesh-back]").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/planes/flesh.html"); f.wait_for_timeout(600)
        check(view+" back → flesh: awake state remains, gate still visible; view saved", f.locator("#fleshGate").is_visible() and pg.evaluate("sessionStorage.getItem('linlan-view')")=="flesh")
    # solve correctly
    f.fill("#fleshGateAnswer","11"); f.click("#fleshGateForm button"); f.wait_for_timeout(400)
    check("answer 11 → success text, form hidden, invites hidden, solved saved",
          f.inner_text("#fleshGateOut")=="十一画。它第一口咽下的，是「啃」。" and f.locator("#fleshGateForm").is_hidden()
          and f.locator(".flesh-invite:visible").count()==0 and f.evaluate("localStorage.getItem('linlan-flesh-solved')")=="1", f.inner_text("#fleshGateOut"))
    check("solved: self-contained ending visible; both return links unlocked; no data-next-world",
          f.locator("#fleshDoor").is_visible() and "回" in f.inner_text("#fleshDoor") and f.locator("#fleshDoor").get_attribute("data-next-world") is None
          and f.locator("#climbBack").is_visible() and f.locator("#fleshBack").is_visible())
    pg.screenshot(path=str(SHOTS/"v8-flesh-puzzle-solved.png"))
    f, same = top_reload(pg, "/planes/flesh.html")
    check("refresh on solved state stays solved: success/ending/return visible, form/invites hidden",
          same and f.evaluate("document.body.dataset.plane")=="flesh" and "十一画" in f.inner_text("#fleshGateOut") and f.locator("#fleshGateForm").is_hidden()
          and f.locator(".flesh-invite:visible").count()==0 and f.locator("#fleshDoor").is_visible() and f.locator("#fleshBack").is_visible())
    f.locator("#fleshBack").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1200)
    check("solved flesh: back-link returns home in iframe; URL unchanged; view home", pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home")
    # home re-entry resets via rift.progressKeys
    f.evaluate("document.documentElement.style.scrollBehavior='auto'"); f.evaluate("document.getElementById('puzzle').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
    f, same = top_reload(pg, "/planes/flesh.html")
    check("re-entering from home resets flesh progress (no old unlock / no skip)",
          same and f.locator("#pageNo").inner_text().find("封面")>=0 and f.locator("#fleshGate").is_hidden() and f.locator("#fleshDoor").is_hidden()
          and f.evaluate("localStorage.getItem('linlan-flesh-awake')") is None and f.evaluate("localStorage.getItem('linlan-flesh-solved')") is None)
    check("flesh puzzle flow: no pageerrors / console errors / HTTP≥400", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # mobile widths for all four subpages
    for room, view, file, inv, musts in SUBS:
        c=browser.new_context(viewport={"width":390,"height":844}, locale="zh-CN"); mp=c.new_page(); me=[]; mb=[]; bind(mp,me,mb)
        mp.goto(BASE+"/planes/"+file, wait_until="load"); mp.wait_for_timeout(650)
        over=mp.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        ok=over<=0 and not me and not mb and mp.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and mp.locator("[data-flesh-back]").count()>0
        check(view+" mobile 390: no overflow, image loaded, no errors, has back", ok, {"over":over,"errs":me[:2],"bad":mb[:2]})
        if room in ("bite","sew"): mp.screenshot(path=str(SHOTS/("v8-flesh-mobile-"+room+".png")))
        c.close()
    browser.close()
report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(_base/"docs"/"verification-flesh-puzzle.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("SUMMARY", json.dumps(report["summary"],ensure_ascii=False), flush=True)
if report["errors"]: print("ERRORS",report["errors"],flush=True)
