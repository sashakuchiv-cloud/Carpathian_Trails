"""End-to-end verification and genuine browser evidence for Final_Project."""
import json
import os
import threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE, SHOTS = ROOT.parent / "Evidence", ROOT.parent / "Screenshots"
EVIDENCE.mkdir(exist_ok=True)
SHOTS.mkdir(exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_address[1]}/"
report = {"checked_utc": datetime.now(timezone.utc).isoformat(), "browser": "Chrome / Playwright Chromium", "cases": [], "page_errors": [], "console_errors": [], "failed_local_requests": [], "screenshots": []}
def check(name, expected, actual):
    passed = actual == expected
    report["cases"].append({"name":name,"expected":expected,"actual":actual,"passed":passed})
    assert passed, f"{name}: expected {expected}, got {actual}"
def shot(page, name, selector=None):
    path = SHOTS / name
    (page.locator(selector) if selector else page).screenshot(path=str(path))
    report["screenshots"].append(name)
def value(page, key, raw):
    page.locator(f"#trip-{key}").evaluate("(el, val) => {el.value=val;el.dispatchEvent(new Event('input',{bubbles:true}));}",str(raw))
def normalized(value): return " ".join(value.replace("\u00a0", " ").split())
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=None if os.environ.get("CI") else "chrome", headless=True)
        context = browser.new_context(viewport={"width":1440,"height":900}, color_scheme="light", accept_downloads=True)
        page = context.new_page()
        page.on("pageerror", lambda error: report["page_errors"].append(str(error)))
        page.on("console", lambda msg: report["console_errors"].append(msg.text) if msg.type == "error" else None)
        page.on("response", lambda r: report["failed_local_requests"].append({"url":r.url,"status":r.status}) if r.url.startswith(base) and r.status >= 400 else None)

        r = page.goto(base+"index.html", wait_until="domcontentloaded")
        page.locator(".route-card").first.wait_for(timeout=15000)
        check("Home HTTP",200,r.status)
        check("Five JSON route cards",5,page.locator(".route-card").count())
        check("Brand hero loads",True,page.locator(".hero-visual img").evaluate("el => el.complete && el.naturalWidth > 0"))
        check("Default light theme",False,page.evaluate("document.documentElement.classList.contains('dark')"))
        shot(page,"final-home-light.png")
        page.locator(".theme-toggle").click()
        check("Dark theme selected",True,page.evaluate("document.documentElement.classList.contains('dark')"))
        check("Theme stored", "dark", page.evaluate("localStorage.getItem('carpathian-theme')"))
        shot(page,"final-home-dark.png")
        page.goto(base+"routes.html",wait_until="domcontentloaded")
        page.locator(".catalog-card").first.wait_for()
        shot(page,"final-routes-dark.png")
        page.goto(base+"planner.html",wait_until="domcontentloaded")
        shot(page,"final-planner-dark.png",".calculator-result")
        page.goto(base+"contact.html",wait_until="domcontentloaded")
        shot(page,"final-contact-dark.png","#contact")
        page.goto(base+"about.html",wait_until="domcontentloaded")
        check("Theme persists on another page",True,page.evaluate("document.documentElement.classList.contains('dark')"))
        page.locator(".theme-toggle").focus()
        page.keyboard.press("Enter")
        check("Keyboard toggles light",False,page.evaluate("document.documentElement.classList.contains('dark')"))
        check("Theme choice restored after reload",False,(page.reload(wait_until="domcontentloaded") and page.evaluate("document.documentElement.classList.contains('dark')")))

        page.goto(base+"routes.html",wait_until="domcontentloaded")
        page.locator(".catalog-card").first.wait_for()
        check("Five catalog routes",5,page.locator(".catalog-card").count())
        check("Catalog images have responsive sizes",True,page.locator(".catalog-card img").evaluate_all("xs => xs.every(x => x.srcset.includes('640w') && x.srcset.includes('1200w') && x.sizes && x.loading==='lazy' && x.getAttribute('width')==='1200' && x.getAttribute('height')==='800')"))
        page.locator("#route-region").select_option("zakarpattia")
        check("Region filter",3,page.locator(".catalog-card").count())
        page.locator("#route-difficulty").select_option("easy")
        check("Difficulty filter",2,page.locator(".catalog-card").count())
        page.locator("#route-budget").fill("300")
        check("Budget filter based on formula",2,page.locator(".catalog-card").count())
        page.locator("#route-type").select_option("waterfall")
        check("Rest type filter",1,page.locator(".catalog-card").count())
        check("Matching route is Shypit",True,"Шипіт" in page.locator(".catalog-card h2").inner_text())
        page.locator("#route-days").fill("0")
        check("Duration filter no match message",True,"не знайдено" in page.locator("#routes-status").inner_text())
        page.locator("#route-days").fill("")
        page.locator("#route-budget").fill("-2")
        check("Invalid budget rejected",True,"бюджет" in page.locator("#routes-status").inner_text() and page.locator(".catalog-card").count()==0)
        page.locator("#route-budget").fill("300")
        shot(page,"final-routes-filtered.png","#content")
        page.locator(".catalog-card a").click()
        check("Catalog opens planner",True,"planner.html" in page.url and page.locator("#trip-days").input_value()=="1" and page.locator("#trip-route").input_value()=="easy" and "Шипіт" in page.locator("#trip-route-advice").inner_text())

        page.goto(base+"planner.html",wait_until="domcontentloaded")
        check("Default calculator total","2 200,00 грн",normalized(page.locator("#trip-total").inner_text()))
        shot(page,"final-planner-result.png",".calculator-result")
        with page.expect_download() as info: page.locator("#trip-save-budget").click()
        download = info.value
        saved = EVIDENCE / download.suggested_filename
        download.save_as(saved)
        content = normalized(saved.read_text(encoding="utf-8-sig"))
        check("Saved TXT contains total and breakdown",True,"2 200,00 грн" in content and "Харчування:" in content and "УСЯ ГРУПА:" in content)
        check("Last budget stored",True,"2 200,00 грн" in normalized(page.evaluate("localStorage.getItem('carpathian-trails-budget-v1')")))
        value(page,"people","-1")
        check("Invalid calculator hides result and export",True,page.locator("#trip-total").inner_text().strip()=="—" and not page.locator("#trip-save-budget").is_enabled())
        page.evaluate("scrollTo(0,document.querySelector('#trip-calculator').offsetTop)")
        shot(page,"final-planner-invalid.png")

        page.goto(base+"contact.html",wait_until="domcontentloaded")
        page.evaluate("(() => {window.__mailto='';HTMLAnchorElement.prototype.click=function(){if(this.href.startsWith('mailto:'))window.__mailto=this.href;else HTMLElement.prototype.click.call(this);};})()")
        page.locator("#username").fill("Олександра Кучів")
        page.locator("#email").fill("wrong")
        page.locator("#phone").fill("+380501234567")
        page.locator("#message").fill("Запитання про кошторис походу.")
        page.locator("#agreement").check()
        page.locator("#feedbackForm button[type=submit]").click()
        check("Email RegEx error shown",True,page.locator("#emailError").is_visible() and page.locator("#email").get_attribute("aria-invalid")=="true")
        page.locator("#email").fill("user@example.com")
        page.locator("#feedbackForm button[type=submit]").click()
        check("Valid form prepares addressed mailto",True,"mailto:sashakuchiv@gmail.com" in page.evaluate("window.__mailto") and page.locator("#feedbackSuccessDialog").is_visible())
        shot(page,"final-contact.png","#contact")

        page.goto(base+"index.html",wait_until="domcontentloaded")
        page.locator(".trails-swiper.swiper-initialized").wait_for(timeout=15000)
        check("Five slider images",5,page.locator(".trails-swiper .swiper-slide").count())
        page.locator(".trail-next").click()
        check("Slider next works",1,page.locator(".trails-swiper .swiper-slide-active").count())
        page.locator('[data-fancybox="carpathian-gallery"]').first.click()
        page.locator(".fancybox__container").wait_for(state="visible",timeout=5000)
        check("Gallery opens",True,page.locator(".fancybox__container").is_visible())
        shot(page,"final-gallery-open.png")
        page.keyboard.press("Escape")
        page.locator(".fancybox__container").wait_for(state="hidden",timeout=5000)
        check("Gallery closes with Escape",False,page.locator(".fancybox__container").is_visible())
        video = page.locator("video.local-video")
        check("Video kept with controls",True,video.count()==1 and video.get_attribute("controls") is not None)
        video_url = video.locator("source").get_attribute("src")
        check("Video resource HTTP",200,context.request.get(base+video_url).status)
        reduced_context = browser.new_context(viewport={"width":390,"height":844}, reduced_motion="reduce")
        reduced_page = reduced_context.new_page()
        reduced_page.goto(base+"index.html",wait_until="domcontentloaded")
        reduced_page.locator(".trails-swiper.swiper-initialized").wait_for(timeout=15000)
        check("Reduced motion disables slider autoplay",False,reduced_page.locator(".trails-swiper").evaluate("el => el.swiper.params.autoplay.enabled"))
        check("Reduced motion disables slider transition",0,reduced_page.locator(".trails-swiper").evaluate("el => el.swiper.params.speed"))
        reduced_context.close()
        page.locator(".hero-visual img").scroll_into_view_if_needed()
        check("Hero is not lazy",True,page.locator(".hero-visual img").get_attribute("loading") != "lazy")
        for image in page.locator("img[src*='generated/']").all():
            src=image.get_attribute("src")
            check(f"Generated image {Path(src).name} HTTP",200,context.request.get(base+src).status)

        for name in ("index.html","routes.html","planner.html","about.html","contact.html","privacy.html"):
            for width in (320,375,390,768,1024,1280,1440,1920):
                page.set_viewport_size({"width":width,"height":850})
                response=page.goto(base+name,wait_until="domcontentloaded")
                check(f"{name} HTTP at {width}",200,response.status)
                check(f"{name} no overflow at {width}",True,page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
                check(f"{name} one H1 at {width}",1,page.locator("h1").count())
        page.set_viewport_size({"width":390,"height":844})
        page.goto(base+"planner.html",wait_until="domcontentloaded")
        shot(page,"final-planner-mobile.png",".calculator-result")
        page.locator(".menu-toggle").focus()
        page.keyboard.press("Enter")
        check("Mobile menu keyboard opens",True,page.locator("#mobile-navigation").is_visible())
        page.keyboard.press("Escape")
        check("Mobile menu Escape closes",False,page.locator("#mobile-navigation").is_visible())
        check("No page JavaScript errors",[],report["page_errors"])
        check("No local HTTP errors",[],report["failed_local_requests"])
        browser.close()
finally:
    server.shutdown()
    (EVIDENCE / "final_qa_results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"PASS: {sum(x['passed'] for x in report['cases'])}/{len(report['cases'])} cases; {len(report['page_errors'])} page errors; {len(report['console_errors'])} console errors")
