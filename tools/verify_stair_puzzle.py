import os, sys, json, tempfile, time
from pathlib import Path
_base = Path(__file__).resolve().parent.parent
_tmp = _base.parent / ".dsh-new-page" / "pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:4173"; SHOTS=_base/"screenshots"
report={"checks":[],"errors":[]}
def check(name,cond,detail=None):
    report["checks"].append({"name":name,"ok":bool(cond),"detail":detail if detail is not None else ""})
    print(("ok   " if cond else "FAIL: ")+name, ("" if cond else str(detail)[:300]), flush=True)
def bind(pg,errs,bad):
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" else None)
    pg.on("response",lambda r:bad.append(str(r.status)+" "+r.url) if r.status>=400 else None)
def wait_frame(pg,suffix,timeout=9000):
    limit=time.time()+timeout/1000
    while time.time()<limit:
        for f in pg.frames:
            if f==pg.main_frame: continue
            try:
                if f.url.split("?")[0].endswith(suffix) and f.evaluate("document.readyState") in ("interactive","complete"): return f
            except Exception: pass
        pg.wait_for_timeout(100)
    raise RuntimeError("frame not found: "+suffix+"; got "+str([f.url for f in pg.frames]))
def top_reload(pg,suffix):
    before=pg.url; pg.reload(wait_until="load"); f=wait_frame(pg,suffix); f.wait_for_timeout(500); return f,pg.url==before
def wait_rift(pg,want,timeout=3000):
    limit=time.time()+timeout/1000
    while time.time()<limit:
        got=pg.evaluate("sessionStorage.getItem('linlan-rift')")
        if got==want: return got
        pg.wait_for_timeout(100)
    return pg.evaluate("sessionStorage.getItem('linlan-rift')")
def scroll_center(f,sel):
    f.evaluate("(s)=>document.querySelector(s).scrollIntoView({block:'center'})",sel); f.wait_for_timeout(700)

with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge",headless=True)
    ctx=browser.new_context(viewport={"width":1440,"height":900},locale="zh-CN")
    pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE+"/",wait_until="load"); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(650)
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    scroll_center(f,"#stats"); check("home stats section arms stair", f.evaluate("window.__LINLAN__.getRiftZone()")=="stair")
    top0=pg.url; f,same=top_reload(pg,"/planes/stair.html")
    check("refresh at 本馆数据 → 夹层 in iframe; URL constant", same and pg.url==top0 and f.evaluate("document.body.dataset.plane")=="stair" and "夹层" in f.inner_text("h1"))
    check("夹层初始：17 级、climb 可按；gate/door/back 锁着；4 邀请尚未出现；正文无答案", f.inner_text("#stepNo")=="17" and not f.locator("#climb").is_disabled() and f.locator("#stairGate").is_hidden() and f.locator("#stairDoor").is_hidden() and f.locator("#stairBack").is_hidden() and f.locator(".stair-invite:visible").count()==0 and not f.evaluate("/35|三十五/.test(document.body.innerText)"))
    for _ in range(7): f.click("#climb"); f.wait_for_timeout(65)
    f.wait_for_timeout(500)
    check("七次再上一级 → 24 级；gate 出现；四邀请出现；旧门与回馆仍锁", f.inner_text("#stepNo")=="24" and f.locator("#stairGate").is_visible() and f.locator(".stair-invite:visible").count()==4 and f.locator("#stairDoor").is_hidden() and f.locator("#stairBack").is_hidden() and f.evaluate("document.body.classList.contains('awake')") and f.locator("#climb").is_disabled())
    check("题面改为简单数字题：到门前，左手扶了多久？", f.inner_text("#stairGateTitle")=="到门前，左手扶了多久？" and not f.evaluate("/35|三十五/.test(document.body.innerText)"))
    check("答案是数字输入框而非自由文本/选项", f.locator("#stairGateAnswer").get_attribute("type")=="number" and f.locator("select").count()==0 and f.locator("[data-stair-choice]").count()==0)
    check("四句新邀请都写「把这一页再翻一次」", all("把这一页再翻一次" in f.inner_text(sel) for sel in ["#gaugeInvite","#landingInvite","#lampInvite","#handInvite"]))
    # four rooms in turn
    rooms=[("gaugeInvite","stair-gauge","stair-gauge.html","gauge","刻度阶",["向下的每一跑，仍是十八级","十七级，加转角那一级","末级，即下一平台","刻度阶"]),
           ("landingInvite","stair-landing","stair-landing.html","landing","半级平台",["由 24 级向下到门，共四跑","门的锁只认一个数：到门前，左手扶栏的秒数","四道划痕"]),
           ("lampInvite","stair-lamp","stair-lamp.html","lamp","七秒灯罩",["每 7 秒眨一次；起步时，它刚眨过","恰好 1 秒；中途不停","灯罩"]),
           ("handInvite","stair-hand","stair-hand.html","hand","掌纹扶手",["起步时，右手扶栏","每眨一次灯，扶手换到另一只手","掌纹"])]
    for inv,view,fn,room,cname,needles in rooms:
        scroll_center(f,"#"+inv)
        check(inv+" in center band → linlan-rift "+view, wait_rift(pg,view)==view)
        f,same=top_reload(pg,"/planes/"+fn)
        body=f.inner_text("body"); alt=f.locator("img").get_attribute("alt") or ""
        check(fn+"：夹层子页载入成功、标题/房名、生图加载", same and f.evaluate("document.body.dataset.stairRoom")==room and cname in f.inner_text("h1") and f.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)") and len(alt)>10)
        check(fn+"：线索正文齐全、alt 有对应物；正文不泄答案", all(x in body for x in needles) and not f.evaluate("/35|三十五/.test(document.body.innerText)"))
        pg.screenshot(path=str(SHOTS/("v5-stair-room-"+room+".png")))
        f.locator("[data-stair-back]").scroll_into_view_if_needed(); f.locator("[data-stair-back]").click(); pg.wait_for_timeout(300); f=wait_frame(pg,"/planes/stair.html"); f.wait_for_timeout(650)
        check("从 "+cname+" 沿原级回去 → 夹层；awake 保留；view=stair", pg.url==top0 and f.inner_text("#stepNo")=="24" and f.evaluate("document.body.classList.contains('awake')") and f.locator(".stair-invite:visible").count()==4 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="stair")
    # answer gate
    f.fill("#stairGateAnswer","34"); f.click("#stairGateForm button"); f.wait_for_timeout(200)
    check("错答 34 → 只显示「门没有动。」；门与回馆仍锁", f.inner_text("#stairGateOut")=="门没有动。" and f.locator("#stairDoor").is_hidden() and f.locator("#stairBack").is_hidden())
    f.fill("#stairGateAnswer","35"); f.click("#stairGateForm button"); f.wait_for_timeout(400)
    check("答对数字 35 → 成功文案；form 收起；stairDoor 与回馆解锁；邀请隐藏；solved 持久", "三十五秒。门从最后扶栏的那一侧，让开了。" in f.inner_text("#stairGateOut") and f.locator("#stairGateForm").is_hidden() and f.locator("#stairDoor").is_visible() and f.locator("#stairBack").is_visible() and f.locator(".stair-invite:visible").count()==0 and f.evaluate("localStorage.getItem('linlan-stair-solved')")=="1")
    check("解后结局自洽：stairDoor 改为本篇收束，不再是食书层邀请/无 data-next-world", "后面仍是一段下行的楼梯" in f.inner_text("#stairDoor") and "它不通向别处。" in f.inner_text("#stairDoor") and f.locator("#stairDoor").get_attribute("data-next-world") is None and "再翻一次，就往下掉" not in f.inner_text("#stairDoor"))
    pg.screenshot(path=str(SHOTS/"v5-stair-puzzle-solved.png"))
    scroll_center(f,"#stairDoor"); f.wait_for_timeout(500)
    check("解后滚动结局：不再上膛 flesh（独立小故事，不跨位面）", pg.evaluate("sessionStorage.getItem('linlan-rift')") is None, pg.evaluate("sessionStorage.getItem('linlan-rift')"))
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/stair.html"); f.wait_for_timeout(600)
    check("solved 状态在同一停留内刷新持久：文案/门/回馆仍在，题面表单与邀请隐藏", pg.url==top0 and "三十五秒" in f.inner_text("#stairGateOut") and f.locator("#stairDoor").is_visible() and f.locator("#stairBack").is_visible() and f.locator("#stairGateForm").is_hidden() and f.locator(".stair-invite:visible").count()==0 and f.evaluate("document.body.dataset.plane")=="stair")
    f.locator("#stairBack").click(); pg.wait_for_timeout(250); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(700)
    check("解后点回馆链接正常回主页；URL 始终不变", pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home" and f.url.endswith("/home.html"), [pg.url, f.url])
    check("整条夹层题流程无 pageerror/console error/≥400", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()
    for name in ["stair-landing","stair-lamp","stair-hand","stair-gauge"]:
        c=browser.new_context(viewport={"width":390,"height":844},locale="zh-CN"); mpg=c.new_page(); me=[]; mb=[]; bind(mpg,me,mb)
        mpg.goto(BASE+"/planes/"+name+".html",wait_until="load"); mpg.wait_for_timeout(600)
        over=mpg.evaluate("document.documentElement.scrollWidth-innerWidth")
        check(name+" mobile 390: no overflow, no errors, has back", over<=0 and not me and not mb and mpg.locator("[data-stair-back]").count()>=1, {"over":over,"errs":me[:2],"bad":mb[:2]})
        if name in ("stair-landing","stair-gauge"): mpg.screenshot(path=str(SHOTS/("v5-stair-mobile-"+name.split("-")[1]+".png")))
        c.close()
    browser.close()
report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(_base/"docs"/"verification-stair-puzzle.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("SUMMARY",json.dumps(report["summary"],ensure_ascii=False),flush=True)
if report["errors"]: print("ERRORS",report["errors"],flush=True)
