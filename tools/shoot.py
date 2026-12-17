import os, sys, json, tempfile, argparse
from pathlib import Path
_base = Path(__file__).resolve().parent.parent
_tmp = _base.parent / ".dsh-new-page" / "pw-temp"
_tmp.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = os.environ["TMP"] = os.environ["TMPDIR"] = str(_tmp)
tempfile.tempdir = str(_tmp)
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://127.0.0.1:4173/?v=1")
ap.add_argument("--out", default=str(_base / "screenshots"))
ap.add_argument("--w", type=int, default=1440)
ap.add_argument("--h", type=int, default=900)
ap.add_argument("--name", default="probe")
ap.add_argument("--full", action="store_true")
ap.add_argument("--selector", default="")
args = ap.parse_args()
outdir = Path(args.out); outdir.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(viewport={"width": args.w, "height": args.h}, locale="zh-CN")
    page = ctx.new_page()
    errs=[]; bad=[]
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("response", lambda r: bad.append(str(r.status) + " " + r.url) if r.status >= 400 else None)
    page.goto(args.url, wait_until="load", timeout=60000)
    page.wait_for_timeout(1000)
    info = page.evaluate("""() => ({title:document.title, ed:document.body.getAttribute("data-edition"), h:document.documentElement.scrollHeight, cw:document.documentElement.clientWidth, sw:document.documentElement.scrollWidth, overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth, innerW: window.innerWidth, fonts:document.fonts.status, imgs:[...document.images].map(i=>({src:i.getAttribute("src"),ok:i.complete&&i.naturalWidth>0,w:i.naturalWidth}))})""")
    print(json.dumps(info, ensure_ascii=False))
    print("PAGEERRORS", json.dumps(errs, ensure_ascii=False))
    print("BADRESP", json.dumps(bad[:20], ensure_ascii=False))
    page.screenshot(path=str(outdir / (args.name + "-top.png")))
    if args.selector:
        el = page.locator(args.selector).first
        el.scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        page.screenshot(path=str(outdir / (args.name + "-" + args.selector.replace("#","") + ".png")))
    if args.full:
        page.screenshot(path=str(outdir / (args.name + "-full.png")), full_page=True)
    browser.close()
