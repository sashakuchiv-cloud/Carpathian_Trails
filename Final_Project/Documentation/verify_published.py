"""Verify both public hosts against the committed final website."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/"Website"
OUT=ROOT/"Evidence"/"published_verification.json"
URLS={
    "GitHub Pages":"https://sashakuchiv-cloud.github.io/Carpathian_Trails/Final_Project/Website/",
    "Netlify":"https://zeleni-stezhky-karpat-c1c44e.netlify.app/",
}
files=("js/widget.js","js/routes.js","js/plugins.js","data.json","css/tailwind.min.css","assets/images/generated/route-hoverla-1200.webp")
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"FinalProjectQA/1.0"})
    with urllib.request.urlopen(req,timeout=30) as response:
        return response.status,response.url,response.read()

result={"checked_utc":datetime.now(timezone.utc).isoformat(),"sites":{}}
with sync_playwright() as playwright:
    browser=playwright.chromium.launch(channel="chrome",headless=True)
    for name,base in URLS.items():
        site={"source":base,"checks":[],"page_errors":[],"console_errors":[]}
        status,landing,body=get(base)
        site["landing_url"]=landing
        site["checks"].append({"name":"landing HTTP 200","passed":status==200})
        site["checks"].append({"name":"final navigation on landing","passed":b"routes.html" in body or b"/routes" in body})
        for path in files:
            local=(SITE/path).read_bytes()
            if Path(path).suffix in {".js", ".json", ".css"}:
                local=local.replace(b"\r\n",b"\n")
            code,_,remote=get(landing+path)
            site["checks"].append({"name":path+" identical to local","passed":code==200 and hashlib.sha256(remote).digest()==hashlib.sha256(local).digest()})
        page=browser.new_page(viewport={"width":390,"height":844})
        page.on("pageerror",lambda error:site["page_errors"].append(str(error)))
        page.on("console",lambda msg:site["console_errors"].append(msg.text) if msg.type=="error" else None)
        page.goto(landing+"routes.html",wait_until="domcontentloaded")
        page.wait_for_selector("#route-list article",timeout=15000)
        site["checks"].append({"name":"five dynamic route cards","passed":page.locator("#route-list article").count()==5})
        page.goto(landing+"planner.html",wait_until="domcontentloaded")
        page.wait_for_selector("#trip-total")
        site["checks"].append({"name":"initial 2,200 UAH budget","passed":"2 200,00" in page.locator("#trip-total").inner_text().replace("\u00a0"," ")})
        site["checks"].append({"name":"no page or console errors","passed":not site["page_errors"] and not site["console_errors"]})
        page.close()
        site["passed"]=all(check["passed"] for check in site["checks"])
        result["sites"][name]=site
    browser.close()
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print([(name,site["passed"],len(site["checks"])) for name,site in result["sites"].items()])
if not all(site["passed"] for site in result["sites"].values()):
    raise SystemExit(1)
