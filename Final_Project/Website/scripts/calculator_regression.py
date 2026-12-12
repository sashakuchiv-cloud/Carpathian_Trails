import json
import os
import threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT.parent / "Evidence"
SHOTS = ROOT.parent / "Screenshots"
EVIDENCE.mkdir(exist_ok=True)
SHOTS.mkdir(exist_ok=True)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_address[1]}/"
report = {"checked_utc": datetime.now(timezone.utc).isoformat(), "cases": [], "page_errors": [], "console_errors": [], "screenshots": []}


def set_value(page, key, value):
    page.locator(f"#trip-{key}").evaluate(
        "(el, value) => { el.value = value; el.dispatchEvent(new Event('input', {bubbles:true})); }", str(value)
    )


def select(page, key, value):
    page.locator(f"#trip-{key}").select_option(value)


def normalized(text):
    return " ".join(text.replace("\xa0", " ").split())


def check(page, name, expected=None, invalid=False, extra=None):
    total = normalized(page.locator("#trip-total").inner_text())
    ok = total == ("—" if invalid else expected)
    if extra:
        ok = ok and extra(page)
    report["cases"].append({"name": name, "actual": total, "expected": "—" if invalid else expected, "pass": ok})
    assert ok, f"{name}: {total}"


def shot(page, name):
    page.locator("#trip-calculator").screenshot(path=str(SHOTS / name))
    report["screenshots"].append(name)


def result_shot(page, name):
    page.locator(".calculator-result").screenshot(path=str(SHOTS / name))
    report["screenshots"].append(name)


def edge_shot(page, name, offset=0):
    page.evaluate("(offset) => window.scrollTo(0, document.querySelector('#trip-calculator').offsetTop + offset)", offset)
    page.wait_for_timeout(80)
    page.screenshot(path=str(SHOTS / name))
    report["screenshots"].append(name)


try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, **({} if os.environ.get("CI") else {"executable_path":r"C:\Program Files\Google\Chrome\Application\chrome.exe"}))
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda err: report["page_errors"].append(str(err)))
        page.on("console", lambda msg: report["console_errors"].append(msg.text) if msg.type == "error" else None)
        response = page.goto(base + "planner.html", wait_until="domcontentloaded")
        assert response.status == 200
        check(page, "initial concrete budget", "2 200,00 грн")
        shot(page, "revised_01_default.png")
        result_shot(page, "revised_01_budget.png")
        edge_shot(page, "revised_01_overview.png")

        set_value(page, "people", 5)
        set_value(page, "days", 3)
        select(page, "transport", "public")
        set_value(page, "transport-rate", 300)
        for key, qty in {"tent": 2, "bag": 5, "mat": 5, "pack": 5, "poles": 5}.items():
            set_value(page, f"gear-{key}-qty", qty)
        page.locator("#trip-guide").check()
        check(page, "all compatible services", "44 080,00 грн",
              extra=lambda p: normalized(p.locator("#trip-gear-cost").inner_text()) == "7 080,00 грн")
        shot(page, "revised_02_all_services.png")
        result_shot(page, "revised_02_budget.png")

        select(page, "transport", "transfer")
        set_value(page, "transport-rate", 4200)
        check(page, "group transfer is charged once", "46 780,00 грн")
        select(page, "transport", "public")
        set_value(page, "transport-rate", 300)
        select(page, "stay-unit", "tent")
        set_value(page, "stay-qty", 2)
        set_value(page, "stay-rate", "75.50")
        check(page, "camp billed per tent without assumed capacity", "43 382,00 грн")
        select(page, "stay-unit", "place")
        set_value(page, "stay-qty", 3)
        set_value(page, "stay-rate", "250.25")
        check(page, "insufficient individual places blocked", invalid=True,
              extra=lambda p: "щонайменше 5" in p.locator("#trip-stay-qty-error").inner_text())
        set_value(page, "stay-qty", 5)
        check(page, "shelter-style place billing", "45 582,50 грн")
        select(page, "stay-unit", "person")
        set_value(page, "stay-rate", 100)
        set_value(page, "people", 11)
        check(page, "guide capacity for 11 people", "82 480,00 грн")
        set_value(page, "people", 5)
        set_value(page, "stay-rate", 0)
        check(page, "zero paid accommodation tariff allowed", "43 080,00 грн")
        set_value(page, "stay-rate", 100)

        for key, value in [("people", "-1"), ("people", "0"), ("people", ""), ("people", "2.5"),
                           ("people", "99999999999999999999"), ("days", "-2"), ("days", "0"),
                           ("days", ""), ("days", "1.5"), ("breakfast", "-4"), ("breakfast", ""),
                           ("breakfast", "1e309"), ("breakfast", "0.001"), ("gear-tent-qty", "2.5")]:
            previous = page.locator(f"#trip-{key}").input_value()
            set_value(page, key, value)
            check(page, f"invalid {key}={value!r}", invalid=True,
                  extra=lambda p, k=key: p.locator(f"#trip-{k}").get_attribute("aria-invalid") == "true")
            image_names = {
                ("people", "-1"): "revised_edge_negative.png",
                ("people", "99999999999999999999"): "revised_edge_huge.png",
                ("people", ""): "revised_edge_empty.png",
                ("people", "2.5"): "revised_edge_fraction.png",
                ("breakfast", "-4"): "revised_edge_money.png",
            }
            if (key, value) in image_names:
                edge_shot(page, image_names[(key, value)], 200 if key == "breakfast" else 0)
            set_value(page, key, previous)
        shot(page, "revised_03_validation.png") if False else None

        for key in ["route", "food", "stay", "transport", "stay-unit"]:
            control = page.locator(f"#trip-{key}")
            prior = control.input_value()
            control.evaluate("(el) => { el.value = 'tampered'; el.dispatchEvent(new Event('change', {bubbles:true})); }")
            check(page, f"invalid select {key}", invalid=True)
            select(page, key, prior)
        set_value(page, "people", 2)
        set_value(page, "days", 1)
        select(page, "food", "own")
        select(page, "stay", "camp")
        select(page, "transport", "self")
        page.locator("#trip-guide").uncheck()
        for key in ["tent", "bag", "mat", "pack", "poles"]:
            set_value(page, f"gear-{key}-qty", 0)
        check(page, "one day, zero nights and permitted zero costs", "0,00 грн",
              extra=lambda p: p.locator("#trip-nights").input_value() == "0")
        shot(page, "revised_03_one_day.png")
        edge_shot(page, "revised_03_one_day_overview.png")
        set_value(page, "gear-tent-qty", 1)
        check(page, "tent rental excluded without overnight stay", "0,00 грн")
        set_value(page, "gear-pack-qty", 1)
        check(page, "one-day gear respects two-day rental minimum", "280,00 грн")
        set_value(page, "days", 3)
        set_value(page, "gear-tent-qty", "-3")
        check(page, "invalid overnight quantity blocks multi-day budget", invalid=True)
        set_value(page, "days", 1)
        check(page, "previously invalid overnight quantity ignored after removing nights", "280,00 грн")
        for key in ["tent", "bag", "mat"]:
            set_value(page, f"gear-{key}-qty", "-3")
            check(page, f"hidden invalid {key} quantity ignored without nights", "280,00 грн",
                  extra=lambda p, k=key: p.locator(f"#trip-gear-{k}-qty").get_attribute("aria-invalid") == "false")
        for n in [2, 3, 1, 4, 1, 3]:
            set_value(page, "days", n)
        check(page, "hidden invalid quantities revalidated when nights return", invalid=True)
        for key in ["tent", "bag", "mat"]:
            set_value(page, f"gear-{key}-qty", 0)
        check(page, "rapid parameter changes", "820,00 грн")
        for width in [320, 375, 768, 1440]:
            page.set_viewport_size({"width": width, "height": 900})
            page.wait_for_timeout(100)
            overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
            report["cases"].append({"name": f"responsive {width}", "pass": not overflow, "horizontal_overflow": overflow})
            assert not overflow, f"horizontal overflow {width}"
            if width in (375, 1440):
                shot(page, f"revised_04_width_{width}.png")
            if width == 375:
                page.evaluate("document.activeElement.blur(); window.scrollTo(0, document.querySelector('#trip-calculator').offsetTop)")
                page.screenshot(path=str(SHOTS / "revised_05_mobile_viewport.png"))
                report["screenshots"].append("revised_05_mobile_viewport.png")
        page.goto(base + "planner.html", wait_until="domcontentloaded")
        check(page, "Lab 12 calculator regression", "2 200,00 грн")
        page.goto(base + "index.html", wait_until="domcontentloaded")
        page.locator(".route-card").first.wait_for()
        report["cases"].append({"name": "Final route cards loaded", "pass": page.locator(".route-card").count() == 5})
        assert page.locator(".route-card").count() == 5
        browser.close()
finally:
    server.shutdown()
    (EVIDENCE / "calculator_regression_results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

assert not report["page_errors"], report["page_errors"]
print(f"PASS: {len(report['cases'])} cases; {len(report['page_errors'])} JavaScript page errors")
