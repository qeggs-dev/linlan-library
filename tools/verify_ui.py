import os, sys, json, tempfile, time
from pathlib import Path
_base = Path(__file__).resolve().parent.parent
_tmp = _base.parent / ".dsh-new-page" / "pw-temp"; _tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"]=os.environ["TMP"]=os.environ["TMPDIR"]=str(_tmp); tempfile.tempdir=str(_tmp)
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:4173"
OUT = _base / "docs"
OUT.mkdir(exist_ok=True)
SHOTS = _base / "screenshots"; SHOTS.mkdir(exist_ok=True)
report = {"checks": [], "errors": []}

def check(name, cond, detail=None):
    report["checks"].append({"name": name, "ok": bool(cond), "detail": detail if detail is not None else ""})
    if not cond: print("FAIL:", name, detail if detail is not None else "")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN")
    page = ctx.new_page()
    errs=[]; bad=[]
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
    page.on("response", lambda r: bad.append(str(r.status)+" "+r.url) if r.status>=400 else None)

    # --- 1. reload rotation 1..5->1 from fresh localStorage ---
    page.goto(BASE + "/home.html", wait_until="load"); page.wait_for_timeout(300)
    page.evaluate("localStorage.clear()")
    page.reload(wait_until="load"); page.wait_for_timeout(300)
    seq=[]
    for i in range(6):
        seq.append(page.evaluate("document.body.getAttribute('data-edition')"))
        if i < 5: page.reload(wait_until="load"); page.wait_for_timeout(300)
    check("refresh rotation 1→5→1", seq == ["1","2","3","4","5","1"], seq)

    # --- 2. forced editions & uniqueness ---
    edinfo=[]
    for n in range(1,6):
        page.goto(BASE + "/home.html?v=" + str(n), wait_until="load"); page.wait_for_timeout(450)
        info=page.evaluate("""() => ({no:document.body.getAttribute('data-edition'), hero:document.getElementById('heroTitle').textContent, mark:document.getElementById('leadChar').textContent, rest:document.getElementById('leadRest').textContent, books:[...document.querySelectorAll('.book-title')].map(x=>x.textContent), log:document.getElementById('dutyTitle').textContent, notices:[...document.querySelectorAll('.notice-title')].map(x=>x.textContent), h1count:document.querySelectorAll('h1').length, overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth})""")
        edinfo.append(info)
    check("five forced editions", [x["no"] for x in edinfo]==["1","2","3","4","5"], [x["no"] for x in edinfo])
    check("five distinct lead marks", [x["mark"] for x in edinfo]==["听","班","请","铃","值"], [x["mark"] for x in edinfo])
    check("lead mark is first char of headline", all(x["mark"]== (x["mark"]+x["rest"])[0] for x in edinfo))
    check("five unique hero titles", len(set(x["hero"] for x in edinfo))==5, [x["hero"] for x in edinfo])
    check("five unique book sets", len(set(tuple(x["books"]) for x in edinfo))==5)
    check("five unique duty log labels", len(set(x["log"] for x in edinfo))==5)
    check("five unique notice sets", len(set(tuple(x["notices"]) for x in edinfo))==5)
    check("one h1 per edition", all(x["h1count"]==1 for x in edinfo), [x["h1count"] for x in edinfo])
    check("no horizontal overflow desktop", all(x["overflow"]<=0 for x in edinfo), [x["overflow"] for x in edinfo])

    # --- 3. search / FAQ / feedback on v1 ---
    page.goto(BASE + "/home.html?v=1", wait_until="load"); page.wait_for_timeout(500)
    page.evaluate("document.documentElement.style.scrollBehavior='auto'")
    page.fill("#searchInput", "临岚风物志"); page.press("#searchInput", "Enter"); page.wait_for_timeout(250)
    sr = page.evaluate("""() => ({hidden:document.getElementById('searchPanel').hidden, n:document.querySelectorAll('#searchResults .search-hit').length, note:document.getElementById('searchNote').textContent, heading:document.getElementById('searchHeading').textContent})""")
    check("search finds book + says unrecorded", (not sr["hidden"]) and sr["n"]>=1 and "未被记录" in sr["note"], sr)
    page.fill("#searchInput", "zzz不存在的词"); page.press("#searchInput", "Enter"); page.wait_for_timeout(200)
    check("search no-result text", "未检索到" in page.locator("#searchResults").inner_text())
    page.click("#searchClose")
    check("search panel closes", page.evaluate("document.getElementById('searchPanel').hidden")==True)

    page.locator("#faqList details summary").first.click(); page.wait_for_timeout(150)
    check("FAQ details opens", page.locator("#faqList details").first.get_attribute("open") is not None)

    page.fill("#feedbackText", "请不要读这条"); page.locator("#feedbackForm button[type=submit]").click(); page.wait_for_timeout(150)
    fb = page.evaluate("document.getElementById('feedbackStatus').textContent")
    check("feedback ignored (箱不开)", "不再开启" in fb and "不会阅读" in fb, fb)
    check("feedback textarea cleared", page.input_value("#feedbackText")=="")

    # --- 4. hours scroll stages ---
    page.evaluate("document.documentElement.style.scrollBehavior='auto'; window.scrollTo(0,0)"); page.wait_for_timeout(200)
    clocks=[]
    for i in range(7):
        page.evaluate("i => { const el=document.querySelectorAll('.hours-step')[i]; el.scrollIntoView({block:'center'}); }", i)
        page.wait_for_timeout(350)
        clocks.append(page.evaluate("document.getElementById('hoursClock').textContent"))
    check("night clock cycles through 7 stages", clocks==["21:00","21:10","22:00","23:00","00:00","03:00","04:00"], clocks)
    active = page.evaluate("[...document.querySelectorAll('.hours-step')].map(e=>e.classList.contains('is-active'))")
    check("last hours step active", active[-1]==True, active)
    check("7 hour dots exist", page.evaluate("document.querySelectorAll('.hours-dot').length")==7)

    # --- 5. audio ---
    dbg = page.evaluate("window.LINLAN_AUDIO ? {numbers:window.LINLAN_AUDIO.DEBUG.closingNumbers, code:window.LINLAN_AUDIO.DEBUG.bellCode, groups:window.LINLAN_AUDIO.DEBUG.bellGroups, enabled:window.LINLAN_AUDIO.isEnabled()} : null")
    check("audio API debug values", dbg is not None and dbg["numbers"]==[3,1,5,2,4] and dbg["code"]=="2741" and dbg["groups"]==["..---","--...","....-",".----"], dbg)
    check("sound default enabled", dbg is not None and dbg["enabled"]==True)
    check("sound toggle aria default", page.get_attribute("#soundToggle","aria-pressed")=="true")
    page.click("#playScale"); page.wait_for_timeout(250)
    st = page.evaluate("window.LINLAN_AUDIO.getState()")
    check("scale starts", st.get("playing")==True and st.get("cue")=="scale", {k:st.get(k) for k in ("playing","cue","durationMs")})
    page.wait_for_function("document.getElementById('musicStatus').textContent.indexOf('播放完毕')!==-1", timeout=10000)
    check("scale completes and status says finished", "播放完毕" in page.locator("#musicStatus").inner_text())
    page.click("#playClosing"); page.wait_for_timeout(250)
    st = page.evaluate("window.LINLAN_AUDIO.getState()")
    check("closing music starts", st.get("cue")=="closingMusic" or st.get("cue")=="closing" or st.get("playing")==True, {k:st.get(k) for k in ("playing","cue")})
    page.wait_for_function("document.getElementById('musicStatus').textContent.indexOf('播放完毕')!==-1", timeout=12000)
    check("closing music completes", "播放完毕" in page.locator("#musicStatus").inner_text())
    page.click("#playBell"); page.wait_for_timeout(250)
    st = page.evaluate("window.LINLAN_AUDIO.getState()")
    check("bell starts", st.get("playing")==True, st.get("cue"))
    page.wait_for_function("document.getElementById('bellStatus').textContent.indexOf('播放完毕')!==-1", timeout=16000)
    check("bell completes", "播放完毕" in page.locator("#bellStatus").inner_text())
    page.click("#soundToggle"); page.wait_for_timeout(150)
    check("mute works", page.evaluate("window.LINLAN_AUDIO.isEnabled()")==False and page.get_attribute("#soundToggle","aria-pressed")=="false")
    check("mute persists off", page.evaluate("localStorage.getItem('linlan-sound')")=="off")
    page.click("#playClosing"); page.wait_for_timeout(150)
    check("muted play gives closed hint", "声音已关闭" in page.locator("#musicStatus").inner_text())
    page.click("#soundToggle"); page.wait_for_timeout(200)
    check("unmute works + removes off", page.evaluate("window.LINLAN_AUDIO.isEnabled()")==True and page.evaluate("localStorage.getItem('linlan-sound')") is None)
    check("no floating dock/hint; sound switch is inline in topline", page.locator("#soundHint").count()==0 and page.locator(".sound-dock").count()==0 and page.locator("#soundToggle.topline-sound").count()==1)

    # --- 6. code invalid / valid / ending ---
    page.locator("#codeInput").scroll_into_view_if_needed(); page.wait_for_timeout(200)
    check("receipt hidden before code", page.evaluate("document.getElementById('receipt').hidden")==True)
    for wrong in ["2740","1958"]:
        page.fill("#codeInput", wrong); page.click("#codeSubmit"); page.wait_for_timeout(150)
        check("wrong code response "+wrong, page.locator("#codeStatus").inner_text()=="取书码不正确。" and page.evaluate("document.getElementById('receipt').hidden")==True, page.locator("#codeStatus").inner_text())
    page.fill("#codeInput", "2741"); page.click("#codeSubmit"); page.wait_for_timeout(700)
    cs = page.locator("#codeStatus").inner_text()
    check("correct code opens receipt", "取书码正确" in cs and page.evaluate("document.getElementById('receipt').hidden")==False, cs)
    check("receipt no = 2741", page.locator("#receiptCode").inner_text().strip()=="2741", page.locator("#receiptCode").inner_text())
    page.screenshot(path=str(SHOTS / "desktop-v1-receipt.png"))
    page.click("#openEnding"); page.wait_for_timeout(500)
    check("ending dialog opens", page.evaluate("document.getElementById('endingDialog').open")==True)
    dd = page.evaluate("""() => ({text:document.getElementById('endingDialog').innerText, rules:document.querySelectorAll('#endingBody .ending-rule').length, coda:document.getElementById('endingBody').innerText})""")
    check("ending contains 12 rules + coda + footnote", dd["rules"]==12 and "本馆不会记得您来过" in dd["coda"] and "04:01" in dd["coda"], {"rules":dd["rules"]})
    page.screenshot(path=str(SHOTS / "desktop-v1-ending.png"))
    page.click("#endingClose"); page.wait_for_timeout(300)
    check("ending dialog closes", page.evaluate("document.getElementById('endingDialog').open")==False)

    # --- 7. internal link + id integrity ---
    lint = page.evaluate("""() => { const ids=[...document.querySelectorAll('[id]')].map(e=>e.id); const dup=ids.filter((x,i)=>ids.indexOf(x)!==i); const miss=[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(h.slice(1))); return {dup:[...new Set(dup)], miss:[...new Set(miss)], links:document.querySelectorAll('a[href^="#"]').length, ids:ids.length}; }""")
    check("no duplicate ids", len(lint["dup"])==0, lint["dup"])
    check("all internal anchors resolve", len(lint["miss"])==0, lint["miss"])
    check("no pageerrors/console errors on desktop flow", len(errs)==0, errs[:5])
    check("no >=400 responses on desktop flow", len(bad)==0, bad[:5])

    # --- 8. images after scroll (lazy) ---
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)"); page.wait_for_timeout(800)
    imgs = page.evaluate("[...document.images].map(i=>({src:i.getAttribute('src'), ok:i.complete&&i.naturalWidth>0, w:i.naturalWidth}))")
    check("all images loaded after scroll", all(i["ok"] for i in imgs), imgs)

    # --- 9. mobile layout ---
    mctx = browser.new_context(viewport={"width":390,"height":844}, locale="zh-CN")
    m = mctx.new_page(); merr=[]
    m.on("pageerror", lambda e: merr.append(str(e)))
    m.goto(BASE + "/home.html?v=1", wait_until="load"); m.wait_for_timeout(500)
    m.evaluate("document.documentElement.style.scrollBehavior='auto'")
    mob = m.evaluate("({cw:document.documentElement.clientWidth, sw:document.documentElement.scrollWidth, h:document.documentElement.scrollHeight, innerW:innerWidth})")
    check("mobile no horizontal overflow (top)", mob["sw"]<=mob["cw"], mob)
    # scroll through to bottom checking overflow at several positions
    ymax = m.evaluate("document.documentElement.scrollHeight - innerHeight")
    over=[]
    for i in range(0,11):
        m.evaluate("y => window.scrollTo(0,y)", int(ymax*i/10)); m.wait_for_timeout(200)
        o=m.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        if o>0: over.append([i,o])
    check("mobile no horizontal overflow (scroll)", len(over)==0, over)
    check("mobile no page errors", len(merr)==0, merr[:3])
    mctx.close()

    report["errors"]=errs[:20]
    ctx.close(); browser.close()

report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(OUT/"verification-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report["summary"], ensure_ascii=True))
for c in report["checks"]:
    if not c["ok"]:
        print("FAIL", c["name"], ascii(c.get("detail"))[:500])