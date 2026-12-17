# -*- coding: utf-8 -*-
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
    limit = time.time() + timeout/1000
    while time.time() < limit:
        for f in pg.frames:
            if f == pg.main_frame: continue
            try:
                if f.url.split("?")[0].endswith(suffix) and f.evaluate("document.readyState") in ("interactive","complete"):
                    return f
            except Exception:
                pass
        pg.wait_for_timeout(100)
    raise RuntimeError("frame not found: "+suffix+"; got "+str([f.url for f in pg.frames]))

def top_reload(pg, suffix):
    before = pg.url
    pg.reload(wait_until="load")
    f = wait_frame(pg, suffix); f.wait_for_timeout(550)
    return f, pg.url == before

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN")
    pg = ctx.new_page(); errs=[]; bad=[]; bind(pg, errs, bad)
    pg.goto(BASE + "/", wait_until="load")
    f = wait_frame(pg, "/home.html"); f.wait_for_timeout(650)
    top0 = pg.url
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.evaluate("document.getElementById('contact').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
    check("home contact invitation arms echo", f.evaluate("window.__LINLAN__.getRiftZone()") == "echo")
    f, same = top_reload(pg, "/planes/echo.html")
    check("refresh at 联系我们 → 总机 in iframe; URL unchanged", same and pg.url==top0 and f.evaluate("document.body.dataset.plane")=="echo", pg.url)

    # --- main echo page: story is expanded to 20 lines; phone can always hang up; no puzzle ---
    check("echo initial: no question input/form, dial enabled, hang/back link visible; ending + invites hidden",
          f.locator("input, textarea, select, form").count()==0 and f.locator("#dial").is_enabled() and f.locator("#hang").is_enabled()
          and f.locator("a.backlink[data-return]").is_visible() and f.locator("#echoDoor").is_hidden()
          and f.locator("#listenInvite").is_hidden() and f.locator("#wireInvite").is_hidden())
    check("echo has no data-next-world portal", f.evaluate("document.querySelectorAll('[data-next-world]').length")==0)
    for _ in range(20): f.click("#dial"); f.wait_for_timeout(35)
    f.wait_for_timeout(500)
    txt=f.inner_text("#transcript")
    check("twenty 拨 0 → 20-line detailed dialogue (1998/switched board/other planes/worldview)",
          f.locator("#transcript p").count()==20 and "1998 年，最后一个值班员离开总机室" in txt and "不挂灯的空椅子" in txt
          and "夹层每下一级正好一秒" in txt and "食书层只剩最后一个字没咽下去" in txt and "本馆不记录您。不记录，不等于没有人听见。" in txt, txt[-280:])
    check("after line 20: dial disabled, ending + two subpage invites visible; hang still available",
          f.locator("#dial").is_disabled() and f.locator("#echoDoor").is_visible() and f.locator("#listenInvite").is_visible()
          and f.locator("#wireInvite").is_visible() and f.locator("#hang").is_enabled()
          and pg.evaluate("sessionStorage.getItem('linlan-echo-called')")=="1")
    check("echo ending is self-contained (no cross-world data attr); both invites are internal views only",
          f.locator("#echoDoor").get_attribute("data-next-world") is None and f.locator("#listenInvite").get_attribute("data-inplane-world")=="echo-listen"
          and f.locator("#wireInvite").get_attribute("data-inplane-world")=="echo-wire" and pg.url==top0)
    pg.screenshot(path=str(SHOTS/"v7-echo-complete.png"))

    # same-stay reload keeps all 20 lines + invites; no dial needed
    f, same = top_reload(pg, "/planes/echo.html")
    check("same-tab refresh keeps finished call: 20 lines, invites + ending visible, dial disabled, URL same",
          same and f.locator("#transcript p").count()==20 and f.locator("#echoDoor").is_visible() and f.locator("#listenInvite").is_visible() and f.locator("#wireInvite").is_visible() and f.locator("#dial").is_disabled())
    # hang resets then can restart
    f.click("#hang"); f.wait_for_timeout(200)
    check("挂断 clears transcript/ending/invites and unlocks dial; called-state removed",
          f.locator("#transcript p").count()==1 and "您挂断了" in f.inner_text("#transcript") and f.locator("#echoDoor").is_hidden()
          and f.locator("#listenInvite").is_hidden() and f.locator("#wireInvite").is_hidden() and f.locator("#dial").is_enabled()
          and f.evaluate("sessionStorage.getItem('linlan-echo-called')") is None)
    f.click("#dial"); f.wait_for_timeout(120)
    check("after hang, first dial gives only the dial tone again", f.locator("#transcript p").count()==1 and "嘟——" in f.inner_text("#transcript"))
    for _ in range(19): f.click("#dial"); f.wait_for_timeout(30)
    f.wait_for_timeout(400)
    check("redial completes 20 lines again and brings the two invitations back", f.locator("#transcript p").count()==20 and f.locator("#listenInvite").is_visible() and f.locator("#wireInvite").is_visible())

    # --- four-floor wiring duct (subpage 1) ---
    f.evaluate("document.getElementById('wireInvite').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
    check("wireInvite in band arms echo-wire only", pg.evaluate("sessionStorage.getItem('linlan-rift')")=="echo-wire", pg.evaluate("sessionStorage.getItem('linlan-rift')"))
    f, same = top_reload(pg, "/planes/echo-wire.html")
    wtxt=f.inner_text("body")
    check("总机 → 四楼配线槽 via in-page invitation (URL unchanged; title follows)", same and pg.url==top0 and f.evaluate("document.body.dataset.plane")=="echo" and "四楼配线槽 · 总机" in pg.title())
    check("配线槽 page has all five labelled lines to other planes + worldview",
          all(s in wtxt for s in ["红 · 零点线","白 · 闭架线","绿 · 对页线","灰 · 三级半线","黑 · 本线","声音不归任何一处","不要把线拔掉","电话可以随时挂断"]))
    check("配线槽: image loaded, no form/answer input, no next-world, back + hang links always visible",
          f.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and f.locator("input, textarea, select, form").count()==0
          and f.locator("[data-next-world]").count()==0 and f.locator("[data-echo-back]").is_visible() and f.locator("[data-return]").is_visible())
    pg.screenshot(path=str(SHOTS/"v7-echo-wire.png"))

    # return to switchboard: call state kept
    f.locator("[data-echo-back]").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/planes/echo.html"); f.wait_for_timeout(600)
    check("echo-wire back → echo: URL same, completed call still there (20 lines/called state)",
          pg.url==top0 and f.locator("#transcript p").count()==20 and f.evaluate("sessionStorage.getItem('linlan-echo-called')")=="1")

    # --- half-beat listening room (subpage 2) ---
    f.evaluate("document.getElementById('listenInvite').scrollIntoView({block:'center'})"); f.wait_for_timeout(800)
    check("listenInvite in band arms echo-listen only", pg.evaluate("sessionStorage.getItem('linlan-rift')")=="echo-listen", pg.evaluate("sessionStorage.getItem('linlan-rift')"))
    f, same = top_reload(pg, "/planes/echo-listen.html")
    ltxt=f.inner_text("body")
    check("总机 → 慢半拍听音室 via in-page invitation (URL unchanged; title follows)", same and pg.url==top0 and f.evaluate("document.body.dataset.plane")=="echo" and "慢半拍听音室 · 总机" in pg.title())
    check("听音室 page: four detailed call records + other-level notes + worldview",
          all(s in ltxt for s in ["录音 01","录音 02","录音 03","录音 04","换台簿","封皮不算人","它唯独没有咽下「回」","它就在您对面","总机不造声","回声不是回来，是迟到"]))
    check("听音室: image loaded, no form/answer input, no next-world, back + hang links always visible",
          f.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and f.locator("input, textarea, select, form").count()==0
          and f.locator("[data-next-world]").count()==0 and f.locator("[data-echo-back]").is_visible() and f.locator("[data-return]").is_visible())
    pg.screenshot(path=str(SHOTS/"v7-echo-listen.png"))

    # from listening room, hang up directly to home even without returning first
    f.locator("[data-return]").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1200)
    check("听音室可以直接挂断回馆：home in iframe, URL same, called state cleared",
          pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home" and f.evaluate("sessionStorage.getItem('linlan-echo-called')") is None)
    check("echo story flow: no pageerrors / console errors / HTTP≥400", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # --- mobile widths for new subpages + main echo (direct files, fresh contexts) ---
    for name, file in [("echo","planes/echo.html"),("echo-wire","planes/echo-wire.html"),("echo-listen","planes/echo-listen.html")]:
        c=browser.new_context(viewport={"width":390,"height":844}, locale="zh-CN"); mp=c.new_page(); me=[]; mb=[]; bind(mp,me,mb)
        mp.goto(BASE+"/"+file, wait_until="load"); mp.wait_for_timeout(700)
        over=mp.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        ok=over<=0 and not me and not mb and mp.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)")
        check(name+" mobile 390: no horizontal overflow, images loaded, no errors", ok, {"over":over,"errs":me[:2],"bad":mb[:2]})
        if name!="echo": mp.screenshot(path=str(SHOTS/("v7-echo-mobile-"+name.split("-")[1]+".png")))
        c.close()

    browser.close()

report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(_base/"docs"/"verification-echo-story.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("SUMMARY", json.dumps(report["summary"],ensure_ascii=False), flush=True)
if report["errors"]: print("ERRORS", report["errors"], flush=True)
