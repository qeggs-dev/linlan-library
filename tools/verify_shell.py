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

def load_home(browser, viewport=None):
    ctx = browser.new_context(viewport=viewport or {"width":1440,"height":900}, locale="zh-CN")
    pg = ctx.new_page(); errs=[]; bad=[]; bind(pg, errs, bad)
    pg.goto(BASE + "/", wait_until="load")
    f = wait_frame(pg, "/home.html"); f.wait_for_timeout(650)
    return ctx, pg, f, errs, bad

def top_reload(pg, suffix):
    before = pg.url
    pg.reload(wait_until="load")
    f = wait_frame(pg, suffix); f.wait_for_timeout(500)
    return f, pg.url == before

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)

    # ---------- A. boot: address bar stays on /, iframe host, no prompt chrome ----------
    ctx, pg, f, errs, bad = load_home(browser)
    check("home has five plane rifts in LINLAN_RIFT (2 new: echo, stair)", f.evaluate("window.LINLAN_RIFT.RIFTS.map(r=>r.id).join(',')") == 'zero,flesh,mirror,echo,stair' and f.evaluate("window.LINLAN_RIFT.RIFTS.length") == 5, f.evaluate("window.LINLAN_RIFT.RIFTS.map(r=>r.id)"))
    check("entry URL is still / (no query/hash)", pg.url == BASE + "/", pg.url)
    check("entry is an iframe shell: home.html is a child frame, not top-level", f.url.endswith("/home.html") and f != pg.main_frame and pg.main_frame.url == BASE + "/", [pg.main_frame.url, f.url])
    check("top-level document has iframe #siteFrame and no hint chrome", pg.locator("#siteFrame").count()==1 and pg.locator("#siteFrame").get_attribute("title") is not None)
    check("top-level title follows the iframe page", pg.title() == f.title() == "临岚市图书馆 · 第 1 版（0 人在读）", [pg.title(), f.title()])
    chrome = f.evaluate("({h:!!document.getElementById('riftHint'), t:!!document.getElementById('traceToast'), s:!!document.getElementById('soundHint'), d:!!document.querySelector('.sound-dock'), hd:!!document.querySelector('.hint-drawer'), hl:!!document.getElementById('hintList'), pb:!!document.getElementById('progressBar'), flowSound:!!document.querySelector('#topline-sound, .topline-sound')})")
    check("home has no floating hint/toast/dock/sound hint/hint drawer/progress bar", not any(chrome[k] for k in ['h','t','s','d','hd','hl','pb']), chrome)
    check("sound switch exists, inline in the masthead (not fixed)", chrome['flowSound'] and f.evaluate("getComputedStyle(document.querySelector('.topline-sound')).position") == "static", chrome)
    txt = f.inner_text("body")
    check("home no longer declares content counts", all(x not in txt for x in ["共 5 版","共5版","五个版次","提示抽屉","五声","四位取书码"]))
    check("home keeps no hint data in LINLAN_CONTENT", f.evaluate("window.LINLAN_CONTENT.hints === undefined"))
    check("invitation whispers exist (another world at 00:00, 我在对面等您 in editorial)", "另一个世界，零点见" in f.evaluate("window.LINLAN_CONTENT.hours[4].line") and "我在对面等您" in f.inner_text("#editorial") and "再翻一次这一页" in f.inner_text("#puzzle"))
    pg.screenshot(path=str(SHOTS/"v3-shell-top.png"))
    check("boot no page/console/network errors", not errs and not bad, {"errs":errs[:3],"bad":bad[:3]})
    # edition cycling by top-level refresh, URL never changes
    f.evaluate("localStorage.clear()")
    seq=[]; same=True
    for i in range(6):
        pg.reload(wait_until="load"); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(250)
        seq.append(f.evaluate("document.body.getAttribute('data-edition')"))
        same = same and (pg.url == BASE + "/")
    check("top-level refresh cycles editions 1→5→1 inside the same URL", seq == ["1","2","3","4","5","1"] and same, seq)
    check("view state after cycle is home.html", pg.evaluate("sessionStorage.getItem('linlan-view')") == "home")
    # ---------- A2. in-world 夜巡路线: the five home entries are discoverable from page + nav ---
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    check("夜巡路线 exists as an in-world section and a nav link", f.locator("#night-route").count()==1 and "闭馆后的夜巡路线" in f.inner_text("#night-route") and f.locator("nav a[href='#night-route']").count()>=1)
    anchors = f.evaluate("Array.from(document.querySelectorAll('#night-route .night-route-list a')).map(a=>a.getAttribute('href'))")
    check("夜巡路线 links to the five entry locations", anchors == ["#hourStep4","#puzzle","#editorial","#stats","#contact"], anchors)
    for href, zone in [("#hourStep4","zero"),("#puzzle","flesh"),("#editorial","mirror"),("#stats","stair"),("#contact","echo")]:
        f.locator("#night-route .night-route-list a[href='" + href + "']").click()
        try: f.wait_for_function("(z)=>window.__LINLAN__.getRiftZone()===z", arg=zone, timeout=4000)
        except Exception: pass
        z=f.evaluate("window.__LINLAN__.getRiftZone()")
        check("夜巡路线 "+href+" scrolls its quote into the trigger band → "+zone, z==zone, z)
    check("夜巡路线 anchor clicks keep the top URL unchanged (no hash)", pg.url==BASE+"/" and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home")
    ctx.close()

    # ---------- B. home 00:00 → zero (independent story): locked until solved; no cross-plane exit; ending + return ----------
    ctx, pg, f, errs, bad = load_home(browser)
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.evaluate("document.getElementById('hourStep4').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("00:00 in home arms zero with no visible banner", f.evaluate("window.__LINLAN__.getRiftZone()") == "zero" and pg.evaluate("sessionStorage.getItem('linlan-rift')") == "zero" and pg.locator("#riftHint").count()==0)
    pg.screenshot(path=str(SHOTS/"v3-home-0000.png"))
    top0 = pg.url; f, same = top_reload(pg, "/planes/zero.html")
    check("refresh at 00:00 opens zero in the iframe; address bar unchanged", same and pg.url == top0 and f.evaluate("document.body.dataset.plane")=="zero", [pg.url, f.url])
    check("top-level title follows zero plane", pg.title()=="第 0 位读者 · 未编目区", pg.title())
    check("zero view is saved for subsequent refresh", pg.evaluate("sessionStorage.getItem('linlan-view')")=="zero" and pg.evaluate("sessionStorage.getItem('linlan-rift')") is None)
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/zero.html"); f.wait_for_timeout(500)
    check("refreshing inside zero stays in zero (visit counter grows); URL unchanged", f.inner_text("#visitNo")=="2" and pg.url==top0, [f.inner_text("#visitNo"),pg.url])
    for _ in range(7): f.click("#register"); f.wait_for_timeout(55)
    f.wait_for_timeout(500)
    check("zero: after 7 registrations old mirror invitation is gone (self-contained) and internal invitations shown", f.locator("#zeroDoor").is_hidden() and f.locator("#zeroDoor").get_attribute("data-next-world") is None and f.locator("#zeroGate").is_hidden() and f.locator("#seatInvite").is_visible() and f.locator("#bindInvite").is_visible())
    # Full puzzle is covered by verify_zero_puzzle.py; use solved-state shortcut to inspect the independent ending.
    f.evaluate("localStorage.setItem('linlan-zero-awake','1'); localStorage.setItem('linlan-zero-named','1'); localStorage.setItem('linlan-zero-solved','1'); window.scrollTo(0,0)")
    f.wait_for_timeout(700)
    pg.evaluate("sessionStorage.removeItem('linlan-rift')")
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/zero.html"); f.wait_for_timeout(500)
    check("zero: solved unlocks a self-contained ending (not another plane)", f.locator("#zeroDoor").is_visible() and "您不是第 0 位。" in f.inner_text("#zeroDoor") and "可您已经把自己数过了。" in f.inner_text("#zeroDoor") and f.locator("#zeroDoor").get_attribute("data-next-world") is None)
    f.evaluate("document.getElementById('zeroDoor').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("…zero ending in band does NOT arm mirror or any other plane (no cross-world skip)", pg.evaluate("sessionStorage.getItem('linlan-rift')") is None, pg.evaluate("sessionStorage.getItem('linlan-rift')"))
    pg.screenshot(path=str(SHOTS/"v3-zero-door.png"))
    f.locator("a.return").click(); pg.wait_for_timeout(250); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1400)
    check("zero solved: return link brings back home inside iframe; address bar unchanged", pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home" and f.url.endswith("/home.html"), [pg.url, f.url])
    tr=f.evaluate("window.__LINLAN__.getTrace()")
    check("returning after zero still erases one trace; no toast exists", "从馆外回来以后" in tr["status"] and len(tr["seen"])==1 and pg.locator("#traceToast").count()==0, tr)
    check("zero independent-story flow has no errors", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # ---------- C. home→flesh / home→mirror (独立小故事+新数字门；回馆/抹痕用已解快捷态，完整答题见两个专项) ----------
    ctx, pg, f, errs, bad = load_home(browser)
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.evaluate("document.getElementById('puzzle').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("home puzzle card arms flesh", f.evaluate("window.__LINLAN__.getRiftZone()")=="flesh")
    top0=pg.url; f, same = top_reload(pg, "/planes/flesh.html")
    check("refresh at the cabinet card → flesh inside iframe; URL unchanged", same and f.evaluate("document.body.dataset.plane")=="flesh", pg.url)
    check("flesh now starts locked: gate hidden & both return links hidden", f.locator("#fleshGate").is_hidden() and f.locator("#fleshBack").is_hidden() and f.locator("#climbBack").is_hidden())
    f.evaluate("localStorage.setItem('linlan-flesh-awake','1'); localStorage.setItem('linlan-flesh-solved','1')")
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/flesh.html"); f.wait_for_timeout(500)
    check("solved-flesh shortcut: ending visible & #fleshBack unlocked (full new flow in verify_flesh_puzzle.py)", f.locator("#fleshDoor").is_visible() and f.locator("#fleshBack").is_visible())
    f.locator("#fleshBack").scroll_into_view_if_needed(); f.locator("#fleshBack").click(); pg.wait_for_timeout(250); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1300)
    check("back link from flesh returns home via iframe; URL unchanged", pg.url==top0 and f.evaluate("sessionStorage.getItem('linlan-view')")=="home" and "从馆外回来以后" in f.evaluate("window.__LINLAN__.getTrace().status"), pg.url)
    f.evaluate("document.documentElement.style.scrollBehavior='auto'"); f.evaluate("document.getElementById('editorialSign').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("home editorial area (where 我在对面等您 lives) arms mirror", f.evaluate("window.__LINLAN__.getRiftZone()")=="mirror")
    f, same = top_reload(pg, "/planes/mirror.html")
    check("refresh at the editorial area → mirror inside iframe; URL unchanged", same and f.evaluate("document.body.dataset.plane")=="mirror", pg.url)
    check("mirror now starts locked: gate hidden & back link hidden", f.locator("#mirrorGate").is_hidden() and f.locator("#mirrorBack").is_hidden() and f.locator("#mirrorDoor").is_hidden())
    f.evaluate("localStorage.setItem('linlan-mirror-awake','1'); localStorage.setItem('linlan-mirror-solved','1')")
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/mirror.html"); f.wait_for_timeout(500)
    check("solved-mirror shortcut: ending visible & #mirrorBack unlocked (full new flow in verify_mirror_puzzle.py)", f.locator("#mirrorDoor").is_visible() and f.locator("#mirrorBack").is_visible())
    f.locator("#mirrorBack").click(); pg.wait_for_timeout(250); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1300)
    check("back link from mirror returns home; still the same URL", pg.url==top0 and "从馆外回来以后" in f.evaluate("window.__LINLAN__.getTrace().status"), pg.url)
    f.evaluate("window.scrollTo(0,0); document.documentElement.style.scrollBehavior='auto'"); f.wait_for_timeout(400)
    check("after all that, session view remains home and a reload does not accidentally enter a plane", pg.evaluate("sessionStorage.getItem('linlan-view')")=="home")
    pg.reload(wait_until="load"); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(500)
    check("top reload with no armed line reloads home; URL unchanged", pg.url==top0 and f.evaluate("window.__LINLAN__.getRiftZone()") is None)
    check("home→flesh→home→mirror→home flow has no errors", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # ---------- C2. stats→夹层 and contact→总机: independent stories, endings do not cross-jump ----------
    ctx, pg, f, errs, bad = load_home(browser)
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.evaluate("document.getElementById('stats').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("stats section (floor-number gap) arms stair", f.evaluate("window.__LINLAN__.getRiftZone()")=="stair" and "夹层" in f.inner_text("#stats"))
    top0=pg.url; f, same = top_reload(pg, "/planes/stair.html")
    check("refresh at 本馆数据 → 夹层 inside iframe; URL unchanged", same and f.evaluate("document.body.dataset.plane")=="stair" and "夹层" in f.title(), [pg.url, f.title()])
    for _ in range(7): f.click("#climb"); f.wait_for_timeout(65)
    f.wait_for_timeout(500)
    check("stair: seventh climb → 24 steps, gate appears, ending hidden, 4 invites shown", f.inner_text("#stepNo")=="24" and f.locator("#stairGate").is_visible() and f.locator("#stairDoor").is_hidden() and f.locator(".stair-invite:visible").count()==4 and f.locator("#stairDoor").get_attribute("data-next-world") is None, [f.locator("#stairGate").is_visible(),f.locator("#stairDoor").is_hidden(),f.locator(".stair-invite:visible").count()])
    # Full puzzle is covered by verify_stair_puzzle.py; use solved-state shortcut to inspect the independent ending.
    f.evaluate("localStorage.setItem('linlan-stair-awake','1'); localStorage.setItem('linlan-stair-solved','1'); window.scrollTo(0,0)")
    f.wait_for_timeout(700)
    pg.evaluate("sessionStorage.removeItem('linlan-rift')")
    pg.reload(wait_until="load"); f=wait_frame(pg,"/planes/stair.html"); f.wait_for_timeout(500)
    check("stair: solved unlocks a self-contained ending (not 食书层)", f.locator("#stairDoor").is_visible() and "后面仍是一段下行的楼梯" in f.inner_text("#stairDoor") and "它不通向别处。" in f.inner_text("#stairDoor") and f.locator("#stairDoor").get_attribute("data-next-world") is None)
    f.evaluate("document.getElementById('stairDoor').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("…stair ending in band does NOT arm flesh or any other plane", pg.evaluate("sessionStorage.getItem('linlan-rift')") is None, pg.evaluate("sessionStorage.getItem('linlan-rift')"))
    pg.screenshot(path=str(SHOTS/"v4-shell-stair.png"))
    f.locator("#stairBack").click(); pg.wait_for_timeout(250); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1300)
    check("return from solved stair home inside iframe; URL unchanged", pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home")
    f.evaluate("document.documentElement.style.scrollBehavior='auto'"); f.evaluate("document.getElementById('contact').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("contact section (night switchboard) arms echo", f.evaluate("window.__LINLAN__.getRiftZone()")=="echo" and "我在听筒里等您" in f.inner_text("#contact"))
    f, same = top_reload(pg, "/planes/echo.html")
    check("refresh at 联系我们 → 总机 inside iframe; URL unchanged", same and f.evaluate("document.body.dataset.plane")=="echo" and "总机" in f.title(), [pg.url, f.title()])
    f.locator("#dial").scroll_into_view_if_needed()
    for _ in range(20): f.click("#dial"); f.wait_for_timeout(35)
    check("echo: twenty 拨 0 → 20 transcript lines, clock live, ending + two subpage invites shown, no cross-plane next-world", f.locator("#transcript p").count()==20 and f.locator("#echoDoor").is_visible() and f.locator("#echoDoor").get_attribute("data-next-world") is None and f.locator("#listenInvite").is_visible() and f.locator("#wireInvite").is_visible() and f.locator("#dial").is_disabled() and pg.evaluate("sessionStorage.getItem('linlan-echo-called')")=="1")
    check("echo: hang resets transcript/ending/invites and re-dial starts again", (lambda: (f.click("#hang"), f.wait_for_timeout(150), f.click("#dial"), f.wait_for_timeout(120), f.locator("#transcript p").count()==1 and not f.locator("#echoDoor").is_visible() and f.locator("#listenInvite").is_hidden() and f.locator("#wireInvite").is_hidden() and not f.locator("#dial").is_disabled())[-1])())
    for _ in range(19): f.click("#dial"); f.wait_for_timeout(30)
    f.evaluate("window.scrollTo(0,0)"); f.wait_for_timeout(700)
    check("echo: after hang + 19 more dials reaches line 20; ending + invites again, no cross-plane rift", f.locator("#transcript p").count()==20 and f.locator("#echoDoor").is_visible() and f.locator("#listenInvite").is_visible() and pg.evaluate("sessionStorage.getItem('linlan-rift')") is None)
    f.locator("#listenInvite").scroll_into_view_if_needed(); f.evaluate("document.getElementById('listenInvite').scrollIntoView({block:'center'})"); f.wait_for_timeout(700)
    check("echo: listen invitation in band arms echo-listen only (internal subpage)", pg.evaluate("sessionStorage.getItem('linlan-rift')")=="echo-listen", pg.evaluate("sessionStorage.getItem('linlan-rift')"))
    pg.screenshot(path=str(SHOTS/"v4-shell-echo.png"))
    f.locator("a.backlink[data-return]").click(); pg.wait_for_timeout(250); f=wait_frame(pg,"/home.html"); f.wait_for_timeout(1300)
    check("echo ending → return link home; URL unchanged and view home", pg.url==top0 and pg.evaluate("sessionStorage.getItem('linlan-view')")=="home")
    check("stats→stair independent and contact→echo independent flows have no errors", not errs and not bad, {"errs":errs[:4],"bad":bad[:4]})
    ctx.close()

    # ---------- D. plain anchor does not alter top URL; mobile shell; file:// shell ----------
    ctx, pg, f, errs, bad = load_home(browser, viewport={"width":390,"height":844})
    f.evaluate("document.documentElement.style.scrollBehavior='auto'")
    f.locator("nav a[href='#notices']").first.click(); f.wait_for_timeout(700)
    check("anchor navigation happens inside iframe only (top URL/hash unchanged)", pg.url == BASE + "/" and "#notices" in f.url, [pg.url, f.url])
    check("mobile 390 shell: no horizontal overflow at top", f.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")==0)
    pg.screenshot(path=str(SHOTS/"v3-mobile-shell.png"))
    ctx.close()

    fctx=browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN"); fp=fctx.new_page(); ferr=[]; bind(fp,ferr,[])
    fp.goto((_base/"index.html").as_uri(), wait_until="load"); ff=wait_frame(fp,"/home.html"); ff.wait_for_timeout(700)
    ffu=ff.url; t=ff.evaluate("document.documentElement.style.scrollBehavior='auto'"); ff.evaluate("document.getElementById('hourStep4').scrollIntoView({block:'center'})"); ff.wait_for_timeout(800)
    fu=fp.url
    okfile=None
    try:
        fp.reload(wait_until="load"); ff=wait_frame(fp,"/planes/zero.html",timeout=9000); ff.wait_for_timeout(500)
        okfile=(ff.evaluate("document.body.dataset.plane")=="zero" and fp.url==fu)
    except Exception as e:
        report["errors"].append("file shell: "+str(e))
    check("file:// iframe shell: refresh at 00:00 opens zero and address stays index.html", okfile is True, "file URL and top URL were the same before and after refresh")
    fctx.close()

    browser.close()

report["summary"]={"total":len(report["checks"]),"pass":sum(1 for c in report["checks"] if c["ok"]),"fail":sum(1 for c in report["checks"] if not c["ok"])}
(_base/"docs"/"verification-shell.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("SUMMARY", json.dumps(report["summary"],ensure_ascii=False), flush=True)
if report["errors"]: print("ERRORS", report["errors"][:5], flush=True)
