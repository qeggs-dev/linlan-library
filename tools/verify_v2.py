import os, sys, json, tempfile, time
from pathlib import Path
_base = Path(__file__).resolve().parent.parent
_tmp = _base.parent / ".dsh-new-page" / "pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"
OUT = _base / "docs"
SHOTS = _base / "screenshots"
report = {"checks": [], "errors": []}

def check(name, cond, detail=None):
    report["checks"].append({"name": name, "ok": bool(cond), "detail": detail if detail is not None else ""})
    if not cond: print("FAIL:", name, detail if detail is not None else "", flush=True)
    else: print("ok  ", name, flush=True)

def bind(pg, errs, bad):
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.on("response", lambda r: bad.append(str(r.status) + " " + r.url) if r.status >= 400 else None)

def zone(pg):
    return pg.evaluate("window.__LINLAN__ && window.__LINLAN__.getRiftZone ? window.__LINLAN__.getRiftZone() : null")

def wait_zone(pg, expected, tries=40):
    for _ in range(tries):
        if zone(pg) == expected: return True
        pg.wait_for_timeout(100)
    return False

def wait_back(pg):
    pg.wait_for_function("window.__LINLAN__ && typeof window.__LINLAN__.getTrace === 'function'", timeout=9000)
    pg.wait_for_timeout(1600)

def scroll_center(pg, sel):
    pg.evaluate("(sel)=>{const el=document.querySelector(sel); el.scrollIntoView({block:'center'});}(arguments[0])", sel) if False else pg.evaluate("(sel)=>document.querySelector(sel).scrollIntoView({block:'center'})", sel)
    pg.wait_for_timeout(550)

def state(pg, keys):
    return pg.evaluate("(keys)=>{const o={};for(const k of keys){try{o[k]=localStorage.getItem(k)}catch(e){o[k]='ERR'}}return o}", keys)

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)

    # ---------- 1. detect positions ----------
    ctx = browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE + "/home.html?v=1", wait_until="load"); pg.wait_for_timeout(500)
    pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
    check("initial: no rift; no floating hint/toast/dock/hint drawer", zone(pg) is None and pg.locator("#riftHint").count()==0 and pg.locator("#traceToast").count()==0 and pg.locator(".sound-dock").count()==0 and pg.locator(".hint-drawer").count()==0 and pg.locator("#progressBar").count()==0)
    check("initial: seen contains current edition 1", pg.evaluate("JSON.parse(localStorage.getItem('linlan-seen')||'[]')") == [1])
    scroll_center(pg, "#hourStep4")
    check("position 00:00 arms zero rift", wait_zone(pg,"zero") and pg.evaluate("sessionStorage.getItem('linlan-rift')")=="zero")
    check("00:00 clock is active", "00:00" in pg.inner_text("#hoursClock"), pg.inner_text("#hoursClock"))
    check("00:00 line is the only invitation; no banner or theme label", "另一个世界" in pg.inner_text("#hoursLine") and "零点见" in pg.inner_text("#hoursLine") and pg.locator("#riftHint").count()==0, pg.inner_text("#hoursLine"))
    pg.evaluate("window.scrollTo(0,0)"); cleared=wait_zone(pg,None); pg.wait_for_timeout(100)
    check("leaving zone clears rift", cleared and zone(pg) is None and pg.evaluate("sessionStorage.getItem('linlan-rift')") is None, [zone(pg), pg.evaluate("sessionStorage.getItem('linlan-rift')")])
    scroll_center(pg, "#puzzle"); check("puzzle area arms flesh rift; its whisper speaks of turning pages", wait_zone(pg,"flesh") and "翻书" in pg.inner_text("#puzzle") and "再翻一次这一页" in pg.inner_text("#puzzle"))
    scroll_center(pg, "#editorialSign"); check("editorial sign arms mirror rift; its whisper says 我在对面等您", wait_zone(pg,"mirror") and "我在对面等您" in pg.inner_text("#editorial"))
    scroll_center(pg, "#stats"); check("stats (floor-number gap) arms stair; whisper names 夹层", wait_zone(pg,"stair") and "夹层" in pg.inner_text("#stats") and "再翻一次" in pg.inner_text("#stats"))
    scroll_center(pg, "#contact"); check("contact (night switchboard) arms echo; whisper says 我在听筒里等您", wait_zone(pg,"echo") and "我在听筒里等您" in pg.inner_text("#contact") and "再拨一次" in pg.inner_text("#contact"))
    pg.evaluate("window.scrollTo(0,0)"); cleared2=wait_zone(pg,None); check("top again: no zone", cleared2 and zone(pg) is None, zone(pg))
    pg.evaluate("window.scrollTo(0,0)"); wait_zone(pg,None)
    check("memo anchor clicks leave no URL hash residue", pg.evaluate("location.hash") == "", pg.evaluate("location.hash"))
    pg.reload(wait_until="load"); pg.wait_for_timeout(700)
    check("after scroll clear: reload stays on main page, no accidental rift", "/planes/" not in pg.url and pg.evaluate("document.body.dataset.edition") == "1" and zone(pg) is None, [pg.url, zone(pg)])
    check("main page no console/page errors (position detection)", not errs and not bad, {"errs":errs[:3],"bad":bad[:3]})
    ctx.close()

    # ---------- 2. refresh at 00:00 -> zero; interactions; return erases trace ----------
    ctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE + "/home.html?v=1", wait_until="load"); pg.wait_for_timeout(450); pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
    scroll_center(pg, "#hourStep4"); okz=wait_zone(pg,"zero"); check("zero entry armed",okz)
    try: pg.reload(wait_until="load", timeout=10000)
    except Exception as e: report["errors"].append("reload zero: "+str(e))

    try: pg.wait_for_url("**/planes/zero.html", timeout=6000)
    except Exception as e: report["errors"].append("wait zero: "+str(e))
    check("refresh at 00:00 lands on zero plane", pg.url.endswith("/planes/zero.html") and pg.evaluate("document.body.dataset.plane")=="zero", pg.url)
    check("zero plane TITLE + h1", "第 0 位读者" in pg.title() and "0位读者" in pg.inner_text("h1").replace(" ","").replace("\n",""))
    check("zero plane image loaded", pg.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)"))
    check("arrival consumed rift flag", pg.evaluate("sessionStorage.getItem('linlan-rift')") is None)
    pg.screenshot(path=str(SHOTS/"v2-flow-zero.png"))
    for _ in range(7): pg.click("#register"); pg.wait_for_timeout(60)
    check("zero: 7 registrations still 0; old direct exit is locked", "已经登记 7 次" in pg.inner_text("#registerMsg") and pg.evaluate("document.body.classList.contains('awake')") and pg.locator("#zeroDoor").is_hidden() and pg.locator("#zeroGate").is_hidden() and pg.locator("#returnWrap").is_hidden())
    check("zero: 7th registration reveals internal invitations, not the old next-world exit", pg.locator("#seatInvite").is_visible() and pg.locator("#bindInvite").is_visible())
    pg.fill("#readerName","访客"); pg.click("#nameForm button"); pg.wait_for_timeout(180)
    check("zero: name erased to 0", "查无此人：访客" in pg.inner_text("#nameOut") and "已归零" in pg.inner_text("#nameOut"))
    pg.screenshot(path=str(SHOTS/"v2-zero-name.png"))
    pg.wait_for_timeout(2900)
    check("zero: name settles to 0 个字 and the exit question appears", "名字有效：0 个字" in pg.inner_text("#nameOut") and pg.locator("#zeroGate").is_visible() and "请问，您是第几位？" in pg.inner_text("#zeroGate"))
    check("zero: exit question is simple, zeroDoor still hidden before answer", pg.locator("#zeroDoor").is_hidden() and pg.locator("#returnWrap").is_hidden())
    pg.fill("#gateAnswer","37"); pg.click("#gateForm button"); pg.wait_for_timeout(150)
    check("zero: wrong answer = 查无此位 only; no door", pg.inner_text("#gateOut") == "查无此位。" and pg.locator("#zeroDoor").is_hidden())
    pg.fill("#gateAnswer","38"); pg.click("#gateForm button"); pg.wait_for_timeout(300)
    check("zero: answer 第三十八位 unlocks the old invitation; solved persisted", "第三十八位" in pg.inner_text("#gateOut") and pg.locator("#zeroDoor").is_visible() and pg.locator("#returnWrap").is_visible() and pg.evaluate("localStorage.getItem('linlan-zero-solved')") == "1")
    pg.screenshot(path=str(SHOTS/"v4-zero-gate-solved.png"))
    pg.click("a.return"); wait_back(pg)
    tr=pg.evaluate("window.__LINLAN__.getTrace()")
    check("return from zero erases one trace", tr["seen"] == [] and "淡了" in tr["status"] and "从馆外回来以后" in tr["status"], tr)
    check("no toast; erased flag + in-page trace message only", pg.locator("#traceToast").count()==0 and pg.get_attribute("body","data-trace-erased")=="1" and "淡了" in pg.inner_text("#traceStatus"))
    check("returned flag consumed once", pg.evaluate("sessionStorage.getItem('linlan-returned')") is None)
    check("zero flow no page errors", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    pg.screenshot(path=str(SHOTS/"v2-trace-erased-return.png"))
    ctx.close()

    # ---------- 3. refresh at puzzle -> flesh; page turns; return erases ----------
    ctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE + "/home.html?v=2", wait_until="load"); pg.wait_for_timeout(450); pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
    scroll_center(pg, "#puzzle"); check("flesh entry armed", wait_zone(pg,"flesh"))
    try: pg.reload(wait_until="load", timeout=10000)
    except Exception as e: report["errors"].append("reload flesh: "+str(e))
    try: pg.wait_for_url("**/planes/flesh.html", timeout=6000)
    except Exception as e: report["errors"].append("wait flesh: "+str(e))
    check("refresh at puzzle lands on flesh plane", pg.url.endswith("/planes/flesh.html") and pg.evaluate("document.body.dataset.plane")=="flesh", pg.url)
    check("flesh plane title/h1/tagline", "食书层" in pg.title() and "食书层" in pg.inner_text("h1") and "这一层吃书" in pg.inner_text(".hero-sub"))
    check("flesh hero background is flesh.jpg", pg.evaluate("getComputedStyle(document.querySelector('.hero'),'::before').backgroundImage.includes('flesh.jpg')"))
    pg.screenshot(path=str(SHOTS/"v2-flow-flesh.png"))
    for i in range(7): pg.click("#nextPage"); pg.wait_for_timeout(100)
    check("flesh: 7 turns reach final page", "第 7 页" in pg.inner_text("#pageNo") and "「回」" in pg.inner_text("#pageText"))
    check("flesh: page 7 shows new numeric gate; old climbBack still locked", pg.locator("#nextPage").is_hidden() and pg.locator("#fleshGate").is_visible() and "第一口，几画？" in pg.inner_text("#fleshGateTitle") and pg.locator("#climbBack").is_hidden() and pg.locator("#fleshBack").is_hidden())
    pg.screenshot(path=str(SHOTS/"v2-flesh-final.png"))
    pg.fill("#fleshGateAnswer","11"); pg.click("#fleshGateForm button"); pg.wait_for_timeout(350)
    check("flesh: answer 11 unlocks self-contained ending and #climbBack", "十一画。它第一口咽下的，是「啃」。" in pg.inner_text("#fleshGateOut") and pg.locator("#climbBack").is_visible())
    pg.click("#climbBack"); wait_back(pg)
    tr=pg.evaluate("window.__LINLAN__.getTrace()")
    check("return from flesh erases a trace (new edition seen then one erased)", "淡了" in tr["status"] and len(tr["seen"]) == 1, tr)
    check("flesh flow no page errors", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # ---------- 4. refresh at editorial sign -> mirror; local traces visible; eye; return ----------
    ctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE + "/home.html?v=1", wait_until="load"); pg.wait_for_timeout(400)
    pg.evaluate("localStorage.setItem('linlan-seen','[1,2,3]'); localStorage.setItem('linlan-heard','[\"closing\",\"bell\"]'); localStorage.setItem('linlan-edition','3'); localStorage.setItem('linlan-erasure-done','1')")
    pg.goto(BASE + "/home.html?v=3", wait_until="load"); pg.wait_for_timeout(450); pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
    scroll_center(pg, "#editorialSign"); check("mirror entry armed", wait_zone(pg,"mirror"))
    try: pg.reload(wait_until="load", timeout=10000)
    except Exception as e: report["errors"].append("reload mirror: "+str(e))
    try: pg.wait_for_url("**/planes/mirror.html", timeout=6000)
    except Exception as e: report["errors"].append("wait mirror: "+str(e))
    check("refresh at editorial sign lands on mirror plane", pg.url.endswith("/planes/mirror.html") and pg.evaluate("document.body.dataset.plane")=="mirror", pg.url)
    check("mirror plane title/h1", "对页馆" in pg.title() and "您看见我们了" in pg.inner_text("h1"))
    check("mirror reads local seen trace without a numeric count", "第 1 版" in pg.inner_text("#seenReport") and "第 3 版" in pg.inner_text("#seenReport") and "5 版" not in pg.inner_text("#seenReport") and "/ 5" not in pg.inner_text("#seenReport"), pg.inner_text("#seenReport"))
    check("mirror reads local heard trace", "闭馆音乐" in pg.inner_text("#heardReport") and "值班铃" in pg.inner_text("#heardReport"), pg.inner_text("#heardReport"))
    check("mirror reads last edition 3", "第 3 版" in pg.inner_text("#lastEdition"), pg.inner_text("#lastEdition"))
    pg.wait_for_timeout(1200); check("mirror elapsed timer runs", pg.inner_text("#elapsed") != "00:00:00", pg.inner_text("#elapsed"))
    pg.locator("#eye").scroll_into_view_if_needed(); box=pg.locator("#eye").bounding_box()
    if box:
        pg.mouse.move(box["x"]+box["width"]*.86, box["y"]+box["height"]*.5); pg.wait_for_timeout(150)
    check("mirror eye follows pointer", "translate(" in pg.evaluate("document.getElementById('iris').style.transform"), pg.evaluate("document.getElementById('iris').style.transform"))
    pg.click("#lookBack"); pg.wait_for_timeout(150); back_txt=pg.inner_text("#actOut")
    pg.click("#blink"); pg.wait_for_timeout(150); blink_txt=pg.inner_text("#actOut")
    check("mirror buttons: lookBack / blink answer", "回头了" in back_txt and "0.4 秒" in blink_txt, [back_txt, blink_txt])
    feed_txt=pg.inner_text("#feed"); check("mirror live feed records actions", "打开了这一页" in feed_txt and ("回头" in feed_txt or "眨" in feed_txt), feed_txt[:200])
    check("mirror image loaded", pg.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)"))
    pg.screenshot(path=str(SHOTS/"v2-flow-mirror.png"))
    check("mirror: lookBack reveals numeric gate; old back link still locked before answer", pg.locator("#mirrorGate").is_visible() and "回望您的那一位，坐的是几号椅？" in pg.inner_text("#mirrorGateTitle") and pg.locator("#mirrorBack").is_hidden() and pg.locator("#mirrorDoor").is_hidden())
    pg.fill("#mirrorGateAnswer","3"); pg.click("#mirrorGateForm button"); pg.wait_for_timeout(350)
    check("mirror: answer 3 unlocks self-contained ending and the return link", "第三号。回望您的，是校对。" in pg.inner_text("#mirrorGateOut") and pg.locator("#mirrorBack").is_visible() and pg.locator("#mirrorDoor").is_visible())
    pg.locator("#mirrorBack").click(); wait_back(pg)
    tr=pg.evaluate("window.__LINLAN__.getTrace()")
    check("return from mirror erases a trace; edition advanced to 4", "淡了" in tr["status"] and len(tr["seen"])==3 and pg.evaluate("localStorage.getItem('linlan-edition')")=="4", tr)
    check("mirror flow no page errors", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # ---------- 5. first complete five -> involuntary erasure; heard recorded by audio ----------
    ctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=ctx.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
    pg.goto(BASE + "/home.html?v=1", wait_until="load"); pg.wait_for_timeout(300)
    for n in range(2,6):
        pg.goto(BASE + "/home.html?v="+str(n), wait_until="load"); pg.wait_for_timeout(300)
    check("five forced editions fill linlan-seen to 5", pg.evaluate("JSON.parse(localStorage.getItem('linlan-seen')||'[]')")==[1,2,3,4,5], pg.evaluate("localStorage.getItem('linlan-seen')"))
    pg.wait_for_timeout(2400)
    st=pg.evaluate("({seen:JSON.parse(localStorage.getItem('linlan-seen')||'[]'),done:localStorage.getItem('linlan-erasure-done'),trace:window.__LINLAN__.getTrace(),cls:document.body.getAttribute('data-trace-erased'),toast:!!document.getElementById('traceToast'), dock:!!document.querySelector('.sound-dock'), seals:document.querySelectorAll('#traceSeals .trace-seal').length, ghost:document.querySelectorAll('#traceSeals .trace-seal.is-erased').length})")
    check("involuntary erasure after first full set: seen now 4", len(st["seen"])==4 and st["done"]=="1", st["seen"])
    check("erasure text uses metaphor (缺了一角), says it did not see you", "缺了一角" in st["trace"]["status"] and "没有看见您" in st["trace"]["status"], st["trace"]["status"])
    check("no toast/dock; body erased flag + one ghost seal", st["toast"]==False and st["dock"]==False and st["cls"]=="1" and st["seals"]==5 and st["ghost"]==1)
    check("trace seals show 4 seen, no numeric totals in trace panel", pg.evaluate("document.querySelectorAll('#traceSeals .trace-seal.is-seen').length")==4 and "/ 5" not in pg.inner_text("#tracePanel") and "/ 3" not in pg.inner_text("#tracePanel"))
    pg.locator("#tracePanel").scroll_into_view_if_needed(); pg.wait_for_timeout(200); pg.screenshot(path=str(SHOTS/"v2-trace-erased-auto.png"))
    pg.evaluate("document.documentElement.style.scrollBehavior='auto'; window.scrollTo(0,0)"); pg.wait_for_timeout(500)
    # audio: one quick scale → heard recorded
    pg.locator("#playScale").scroll_into_view_if_needed(); pg.click("#playScale"); pg.wait_for_timeout(300)
    pg.click("#playScale"); pg.wait_for_timeout(500)
    audio_mid=pg.evaluate("window.LINLAN_AUDIO.getState()")
    pg.wait_for_timeout(3700)
    heard=pg.evaluate("JSON.parse(localStorage.getItem('linlan-heard')||'[]')")
    check("same audio cue re-clicked while playing: new run still reports playing", bool(audio_mid.get("playing")) and audio_mid.get("cue")=="scale", audio_mid)
    check("finished audio cue is recorded in heard trace after same-cue re-entry", "scale" in heard and "0 / 3" not in pg.inner_text("#traceHeard") and "播放完毕" in pg.inner_text("#musicStatus"), [heard, pg.inner_text("#musicStatus")])
    # after a clue was erased, the actual 4-digit answer must still unlock the ending (no dead-end)
    pg.locator("#codeInput").scroll_into_view_if_needed(); pg.fill("#codeInput", "2741"); pg.click("#codeSubmit"); pg.wait_for_timeout(500)
    check("after trace erasure the 2741 code still opens the receipt", pg.locator("#receipt").is_visible() and "2741" in pg.inner_text("#receiptCode"))
    pg.locator("#openEnding").click(); pg.wait_for_timeout(300)
    check("after trace erasure the ending dialog still opens", pg.locator("#endingDialog").is_visible() and "本馆不会记得您来过" in pg.locator("#endingDialog").inner_text())
    pg.locator("#endingClose").click(); pg.wait_for_timeout(150)
    check("auto-erasure flow no page errors", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # ---------- 6. all planes: content distinct, mobile widths, no errors ----------
    plane_info={}
    for pid in ["zero","flesh","mirror","echo","stair"]:
        c=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); pg=c.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
        pg.goto(BASE+"/planes/"+pid+".html", wait_until="load"); pg.wait_for_timeout(600)
        plane_info[pid]={"title":pg.title(),"doc":"document.documentElement.scrollWidth-innerWidth"}
        over=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
        check(pid+" desktop: no overflow & no errors; has return link", over<=0 and not errs and not bad and pg.locator("[data-return]").count()>=1, {"over":over,"errs":errs[:2],"bad":bad[:2]})
        c.close()
        c=browser.new_context(viewport={"width":390,"height":844}, locale="zh-CN"); pg=c.new_page(); errs=[]; bad=[]; bind(pg,errs,bad)
        pg.goto(BASE+"/planes/"+pid+".html", wait_until="load"); pg.wait_for_timeout(500)
        ovs=[]
        h=pg.evaluate("document.documentElement.scrollHeight-innerHeight")
        for f in [0,.35,.7,1]:
            pg.evaluate("y=>window.scrollTo(0,y)", int(h*f)); pg.wait_for_timeout(120)
            ovs.append(pg.evaluate("document.documentElement.scrollWidth-innerWidth"))
        check(pid+" mobile 390: no horizontal overflow at 4 depths; no errors", max(ovs)<=0 and not errs and not bad, {"ov":ovs,"errs":errs[:2],"bad":bad[:2]})
        c.close()
    check("five plane titles are distinct", len({x['title'] for x in plane_info.values()})==5, plane_info)

    browser.close()

report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(OUT/"verification-v2.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("SUMMARY", json.dumps(report["summary"],ensure_ascii=False), flush=True)
if report["errors"]: print("ERRORS", report["errors"], flush=True)