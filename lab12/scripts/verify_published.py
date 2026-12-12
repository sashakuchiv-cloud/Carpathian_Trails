"""Verify the two public self-study deployments in a real Chromium browser."""
import json
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / "evidence" / "selfwork" / "published_results.json"
sites = {
    "GitHub Pages": "https://sashakuchiv-cloud.github.io/Carpathian_Trails/lab12/",
    "Netlify": "https://zeleni-stezhky-karpat-c1c44e.netlify.app/lab12/",
}
results = {"checked_utc": datetime.now(timezone.utc).isoformat(), "sites": {}}
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for name, url in sites.items():
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        home = page.goto(url, wait_until="domcontentloaded", timeout=45000)
        total = " ".join(page.locator("#trip-total").inner_text().replace("\u00a0", " ").split())
        save_enabled = page.locator("#trip-save-budget").is_enabled()
        routes = page.goto(url + "routes.html", wait_until="domcontentloaded", timeout=45000)
        page.locator(".catalog-card").first.wait_for(timeout=15000)
        route_count = page.locator(".catalog-card").count()
        about = page.goto(url + "about.html", wait_until="domcontentloaded", timeout=45000)
        contact = page.goto(url + "contact.html", wait_until="domcontentloaded", timeout=45000)
        has_email = page.locator('a[href="mailto:sashakuchiv@gmail.com"]').count() > 0
        result = {"url": url, "home_status": home.status, "total": total,
            "save_enabled": save_enabled, "routes_status": routes.status,
            "route_count": route_count, "about_status": about.status,
            "contact_status": contact.status, "contact_email": has_email,
            "page_errors": errors}
        result["passed"] = (home.status == routes.status == about.status == contact.status == 200
            and total == "2 200,00 грн" and save_enabled and route_count == 3 and has_email and not errors)
        results["sites"][name] = result
        page.close()
    browser.close()
out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({name: data["passed"] for name, data in results["sites"].items()}, ensure_ascii=False))
assert all(item["passed"] for item in results["sites"].values())
