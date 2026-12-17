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
    before=pg.url; pg.reload(wait_until="load"); f=wait_frame(pg,suffix); f.wait_for_timeout(500); return f, pg.url==before
def wait_rift(pg, want, timeout=3000):
    limit=time.time()+timeout/1000
    while time.time()<limit:
        got=pg.evaluate("sessionStorage.getItem('linlan-rift')")
        if got==want: return got
        pg.wait_for_timeout(100)
    return pg.evaluate("sessionStorage.getItem('linlan-rift')")

with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge", headless=True)
    ctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN")
    pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE+"/", wait_until="load"); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(650)
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.evaluate("document.getElementById('hourStep4').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    top0=pg.url
    f, same = top_reload(pg, "/planes/zero.html")
    check("fresh zero entry via home 00:00 in iframe; URL constant", same and pg.url==top0 and f.evaluate("document.body.dataset.plane")=="zero")
    check("zero 初始：gate / 3 invitations / zeroDoor / return link all locked", f.locator("#zeroGate").is_hidden() and f.locator("#zeroDoor").is_hidden() and f.locator("#returnWrap").is_hidden() and f.locator(".zero-invite:visible").count()==0)
    check("zero 初始：答案 38 不在可见正文", not f.evaluate("/38|三十八/.test(document.body.innerText)"))
    for _ in range(7): f.click("#register"); f.wait_for_timeout(55)
    f.wait_for_timeout(500)
    check("七次登记：awake；旧 mirror door 锁着；只出现 seat / binding 两处新邀请", f.evaluate("document.body.classList.contains('awake')") and f.locator("#zeroDoor").is_hidden() and f.locator("#zeroGate").is_hidden() and f.locator("#seatInvite").is_visible() and f.locator("#bindInvite").is_visible())
    check("七次登记后 return link 仍锁着（逃出必须先解题）", f.locator("#returnWrap").is_hidden())
    # seat room via refresh
    f.evaluate("document.getElementById('seatInvite').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("seatInvite in center band → linlan-rift zero-seat", wait_rift(pg,"zero-seat")=="zero-seat")
    f, same = top_reload(pg, "/planes/zero-seat.html")
    check("refresh at seat invitation → 空椅间 in iframe, URL unchanged", same and f.evaluate("document.body.dataset.zeroRoom")=="seat" and "空椅间" in f.inner_text("h1"))
    check("空椅间: 图加载、alt 有椅与无人、线索 D 在正文", f.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and "空椅" in f.locator("img").get_attribute("alt") and "0 号椅不挂灯、不入册" in f.inner_text("body") and "正在读这句话的人" in f.inner_text("body"))
    check("空椅间: 不在正文泄露 38 / 三十八", not f.evaluate("/38|三十八/.test(document.body.innerText)"))
    pg.screenshot(path=str(SHOTS/"v4-zero-room-seat.png"))
    f.locator("[data-room-back]").scroll_into_view_if_needed(); f.locator("[data-room-back]").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/planes/zero.html"); f.wait_for_timeout(700)
    check("沿原页边回去 → zero (iframe, same URL)；awake 保留、零门仍锁", pg.url==top0 and f.evaluate("document.body.classList.contains('awake')") and f.locator("#seatInvite").is_visible() and f.locator("#zeroDoor").is_hidden())
    # binding room
    f.evaluate("document.getElementById('bindInvite').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("bindInvite in center band → linlan-rift zero-bind", wait_rift(pg,"zero-bind")=="zero-bind")
    f, same = top_reload(pg, "/planes/zero-bind.html")
    check("refresh at binding invitation → 装订室; URL unchanged", same and f.evaluate("document.body.dataset.zeroRoom")=="bind" and "装订" in f.inner_text("h1"))
    altbing=f.locator("img").get_attribute("alt") or ""; bodybing=f.inner_text("body")
    check("装订室: 生图 alt 点名四本旧册；正文写四册/九页/封皮不算读者/余下每页一位", "四本" in altbing and "四册" in bodybing and "每册连封皮共九页" in bodybing and "封皮无字，不算读者；余下每页，是一位" in bodybing)
    check("装订室: 明确满册才上架，未装订在留灯处", "架上只列满册" in bodybing and "未装订的，在留灯处" in bodybing)
    pg.screenshot(path=str(SHOTS/"v4-zero-room-binding.png"))
    f.evaluate("document.querySelector('[data-next-world]').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("装订室邀请（未装订的，在留灯处）入带 → 上膛 zero-light", wait_rift(pg,"zero-light")=="zero-light")
    f, same = top_reload(pg, "/planes/zero-light.html")
    check("refresh at 留灯处 invitation → 留灯处; URL unchanged", same and f.evaluate("document.body.dataset.zeroRoom")=="light" and "留灯处" in f.inner_text("h1"))
    altlight=f.locator("img").get_attribute("alt") or ""; bodylight=f.inner_text("body")
    check("留灯处: 生图 alt 点名五盏灯；图注五盏；正文：已装订不点灯 / 未装订一人一盏", "五盏" in altlight and "亮着的：五盏" in bodylight and "已装订的册不点灯" in bodylight and "一人一盏灯" in bodylight)
    check("留灯处: 不泄露 38", not f.evaluate("/38|三十八/.test(document.body.innerText)"))
    pg.screenshot(path=str(SHOTS/"v4-zero-room-light.png"))
    f.locator("[data-room-back]").scroll_into_view_if_needed(); f.locator("[data-room-back]").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/planes/zero.html"); f.wait_for_timeout(700)
    check("从装订室链回到 zero 后仍是 awake，邀请仍可再进", pg.url==top0 and f.evaluate("document.body.classList.contains('awake')") and f.locator("#bindInvite").is_visible())
    # name -> gate
    f.fill("#readerName","访客"); f.click("#nameForm button"); f.wait_for_timeout(200)
    check("交名 200ms：已归零文案仍在；gate 未出现", "已归零" in f.inner_text("#nameOut") and f.locator("#zeroGate").is_hidden())
    f.wait_for_timeout(2950)
    check("2.8 秒后：名字有效 0 个字；nameInvite 显示；零点放行口出现且题面简单", "0 个字" in f.inner_text("#nameOut") and f.locator("#nameInvite").is_visible() and f.locator("#zeroGate").is_visible() and f.inner_text("#gateQuestion")=="请问，您是第几位？")
    check("答题前：zeroDoor 与 return link 都锁着", f.locator("#zeroDoor").is_hidden() and f.locator("#returnWrap").is_hidden())
    f.fill("#gateAnswer","37"); f.click("#gateForm button"); f.wait_for_timeout(200)
    check("错答 37 → 只显示「查无此位。」，门不动", f.inner_text("#gateOut")=="查无此位。" and f.locator("#zeroDoor").is_hidden())
    f.fill("#gateAnswer","38"); f.click("#gateForm button"); f.wait_for_timeout(400)
    check("答对数字 38 → 第三十八位。前三十七位，都算。；form 收起；door/return 解锁；internal invites 收起", "第三十八位。前三十七位，都算。" in f.inner_text("#gateOut") and f.locator("#gateForm").is_hidden() and f.locator("#zeroDoor").is_visible() and f.locator("#returnWrap").is_visible() and f.locator(".zero-invite:visible").count()==0 and f.evaluate("localStorage.getItem('linlan-zero-solved')")=="1")
    pg.screenshot(path=str(SHOTS/"v4-zero-puzzle-solved.png"))
    check("解后结局自洽：zeroDoor 改为本篇收束，不再是对页馆邀请/无 data-next-world", "您不是第 0 位。" in f.inner_text("#zeroDoor") and "可您已经把自己数过了。" in f.inner_text("#zeroDoor") and f.locator("#zeroDoor").get_attribute("data-next-world") is None and "您的位置在对面" not in f.inner_text("#zeroDoor"))
    f.evaluate("document.getElementById('zeroDoor').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("解后滚动结局：不再上膛 mirror（独立小故事，不跨位面）", pg.evaluate("sessionStorage.getItem('linlan-rift')") is None, pg.evaluate("sessionStorage.getItem('linlan-rift')"))
    # solved persistence across top reload (same stay)
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/zero.html"); f.wait_for_timeout(700)
    check("solved 状态在同一停留内刷新持久：仍显示答对文案、zeroDoor、return link；form 与 invites 隐藏", pg.url==top0 and "第三十八位" in f.inner_text("#gateOut") and f.locator("#zeroDoor").is_visible() and f.locator("#returnWrap").is_visible() and f.locator("#gateForm").is_hidden() and f.locator(".zero-invite:visible").count()==0 and f.evaluate("document.body.dataset.plane")=="zero")
    f.locator("a.return").click(); pg.wait_for_timeout(250); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(700)
    check("解后点回馆链接正常回主页；URL 始终不变", pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home" and f.url.endswith("/home.html"), [pg.url, f.url])
    check("整条 0 位读者题流程无 pageerror/console error/≥400", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # mobile widths & errors for all 4 subpages
    for name in ["zero-seat","zero-bind","zero-light","zero-zero"]:
        c=browser.new_context(viewport={"width":390,"height":844}, locale="zh-CN"); mpg=c.new_page(); me=[]; mb=[]; bind(mpg,me,mb)
        mpg.goto(BASE+"/planes/"+name+".html", wait_until="load"); mpg.wait_for_timeout(600)
        over=mpg.evaluate("document.documentElement.scrollWidth-innerWidth")
        ok= over<=0 and not me and not mb and mpg.locator("[data-room-back]").count()>=1
        check(name+" mobile 390: no overflow, no errors, has back", ok, {"over":over,"errs":me[:2],"bad":mb[:2]})
        if name in ("zero-seat","zero-light"): mpg.screenshot(path=str(SHOTS/("v4-zero-mobile-"+name.split("-")[1]+".png")))
        c.close()
    browser.close()

report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(_base/"docs"/"verification-zero-puzzle.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("SUMMARY", json.dumps(report["summary"],ensure_ascii=False), flush=True)
if report["errors"]: print("ERRORS", report["errors"], flush=True)
