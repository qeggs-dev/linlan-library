import json, sys, os, tempfile
from pathlib import Path
_tmp = Path(__file__).resolve().parent.parent.parent / ".dsh-new-page" / "pw-temp"
_tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = os.environ["TMP"] = os.environ["TMPDIR"] = str(_tmp)
tempfile.tempdir = str(_tmp)
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:4173/?v=1"
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(viewport={"width":1440,"height":900}, locale="zh-CN")
    page = ctx.new_page()
    errs=[]; logs=[]
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: logs.append(m.type + ": " + m.text) if m.type in ("error","warning") else None)
    page.goto(url, wait_until="load", timeout=60000)
    page.wait_for_timeout(1200)
    out = page.evaluate("""() => ({title:document.title, ed:document.body.getAttribute("data-edition"), hero:document.getElementById("heroTitle")?.textContent, lead:document.getElementById("leadChar")?.textContent, leadRest:document.getElementById("leadRest")?.textContent, stats:document.getElementById("statsGrid")?.children.length, notices:document.getElementById("noticeList")?.children.length, books:document.getElementById("bookGrid")?.children.length, rules:document.getElementById("ruleList")?.children.length, faqs:document.getElementById("faqList")?.children.length, hints:document.getElementById("hintList")?.children.length, morse:document.getElementById("morseTable")?.children.length, ready:document.body.classList.contains("is-ready"), audio:typeof window.LINLAN_AUDIO, h:document.documentElement.scrollHeight, css:[...document.styleSheets].map(s=>s.href), chapter:document.body.getAttribute("data-chapter")})""")
    print(json.dumps(out, ensure_ascii=False))
    print("PAGEERRORS", json.dumps(errs, ensure_ascii=False))
    print("CONSOLE", json.dumps(logs[:10], ensure_ascii=False))
    browser.close()