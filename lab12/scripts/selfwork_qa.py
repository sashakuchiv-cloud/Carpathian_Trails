"""Browser checks for the self-study release; writes factual JSON and screenshots."""
import json
import threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "selfwork"
EVIDENCE.mkdir(parents=True, exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_address[1]}/"
results = {"checked_utc": datetime.now(timezone.utc).isoformat(), "cases": [], "page_errors": [], "console_errors": [], "screenshots": []}
def check(name, condition, detail=""):
    results["cases"].append({"name": name, "passed": bool(condition), "detail": detail})
    assert condition, f"{name}: {detail}"
def value(page, key, raw):
    page.locator(f"#trip-{key}").evaluate("(el, value) => {el.value=value; el.dispatchEvent(new Event('input', {bubbles:true}));}", str(raw))
def normalized(text): return " ".join(text.replace("\u00a0", " ").split())
try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(accept_downloads=True, viewport={"width": 1365, "height": 850})
        page = context.new_page()
        page.on("pageerror", lambda error: results["page_errors"].append(str(error)))
        page.on("console", lambda message: results["console_errors"].append(message.text) if message.type == "error" else None)
        page.goto(base + "index.html", wait_until="domcontentloaded")
        page.locator("#trip-total").wait_for()
        check("Default group total", normalized(page.locator("#trip-total").inner_text()) == "2 200,00 грн")
        check("Save enabled for valid budget", page.locator("#trip-save-budget").is_enabled())
        with page.expect_download() as download_info:
            page.locator("#trip-save-budget").click()
        download = download_info.value
        saved_file = EVIDENCE / download.suggested_filename
        download.save_as(saved_file)
        saved_text = saved_file.read_text(encoding="utf-8-sig")
        check("Downloaded budget includes total and formulas", "2 200,00 грн" in normalized(saved_text) and "Харчування:" in saved_text and "УСЯ ГРУПА:" in saved_text)
        check("Last budget stored locally", "2 200,00 грн" in normalized(page.evaluate("localStorage.getItem('carpathian-trails-budget-v1')")))
        page.reload(wait_until="domcontentloaded")
        check("Saved budget survives reload", "2 200,00 грн" in normalized(page.locator("#trip-last-saved").inner_text()))
        value(page, "people", "-1")
        check("Invalid people hide result and disable save", normalized(page.locator("#trip-total").inner_text()) == "—" and not page.locator("#trip-save-budget").is_enabled())
        page.evaluate("window.scrollTo(0, document.querySelector('#trip-calculator').offsetTop)")
        page.screenshot(path=str(EVIDENCE / "calculator-invalid.png"))
        results["screenshots"].append("calculator-invalid.png")
        value(page, "people", "2")
        value(page, "days", "1")
        value(page, "gear-tent-qty", "-1")
        check("One day ignores hidden overnight gear", normalized(page.locator("#trip-total").inner_text()) != "—" and page.locator("#trip-stay-cost").inner_text().strip().startswith("0"))
        page.locator("#trip-stay").select_option("shelter")
        value(page, "days", "2")
        value(page, "gear-tent-qty", "0")
        value(page, "stay-qty", "1")
        check("Too few individual places block budget", normalized(page.locator("#trip-total").inner_text()) == "—" and page.locator("#trip-stay-qty-error").is_visible())
        page.goto(base + "routes.html", wait_until="domcontentloaded")
        page.locator(".catalog-card").first.wait_for()
        check("JSON route catalog loaded", page.locator(".catalog-card").count() == 3)
        page.locator("#route-difficulty").select_option("hard")
        check("Route filter", page.locator(".catalog-card").count() == 1 and "Говерли" in page.locator(".catalog-card h2").inner_text())
        page.locator(".catalog-card a").click()
        check("Route prepopulates calculator", page.locator("#trip-days").input_value() == "1" and page.locator("#trip-route").input_value() == "hard" and "Говерли" in page.locator("#trip-route-advice").inner_text())
        page.goto(base + "index.html#contact", wait_until="domcontentloaded")
        page.evaluate("(() => { window.__mailto=''; HTMLAnchorElement.prototype.click = function(){ if(this.href.startsWith('mailto:')) window.__mailto=this.href; else HTMLElement.prototype.click.call(this); }; })()")
        page.locator("#username").fill("Олександра Кучів")
        page.locator("#email").fill("user@example.com")
        page.locator("#phone").fill("+380501234567")
        page.locator("#message").fill("Прошу пояснити джерела вартості оренди.")
        page.locator("#agreement").check()
        page.locator("#feedbackForm button[type=submit]").click()
        check("Validated contact prepares addressed email", "mailto:sashakuchiv@gmail.com" in page.evaluate("window.__mailto") and "subject=" in page.evaluate("window.__mailto"))
        page.locator("#feedbackDialogClose").click()
        page.goto(base + "index.html#trip-calculator", wait_until="domcontentloaded")
        page.locator(".calculator-result").screenshot(path=str(EVIDENCE / "calculator-desktop-result.png"))
        results["screenshots"].append("calculator-desktop-result.png")
        page.goto(base + "routes.html", wait_until="domcontentloaded")
        page.locator(".catalog-card").first.wait_for()
        page.locator("#content").screenshot(path=str(EVIDENCE / "route-catalog.png"))
        results["screenshots"].append("route-catalog.png")
        mobile = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        mobile_page = mobile.new_page()
        mobile_page.on("pageerror", lambda error: results["page_errors"].append(str(error)))
        mobile_page.goto(base + "index.html#trip-calculator", wait_until="domcontentloaded")
        mobile_page.locator("#trip-calculator").screenshot(path=str(EVIDENCE / "calculator-mobile.png"))
        results["screenshots"].append("calculator-mobile.png")
        mobile_page.locator(".calculator-result").screenshot(path=str(EVIDENCE / "calculator-mobile-result.png"))
        results["screenshots"].append("calculator-mobile-result.png")
        check("Mobile has no horizontal overflow", mobile_page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
        mobile_page.locator(".menu-toggle").click()
        check("Mobile menu opens", mobile_page.locator("#mobile-navigation").is_visible())
        check("No JavaScript page errors", not results["page_errors"], str(results["page_errors"]))
        browser.close()
finally:
    server.shutdown()
    (EVIDENCE / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"passed": sum(item["passed"] for item in results["cases"]), "cases": len(results["cases"]), "page_errors": results["page_errors"], "console_errors": results["console_errors"]}, ensure_ascii=False))
