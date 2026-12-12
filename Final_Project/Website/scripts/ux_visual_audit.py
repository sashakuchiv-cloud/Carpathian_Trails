"""Responsive visual geometry audit, independent of optional external widgets."""
import json, threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
SHOTS=ROOT.parent/"Screenshots"
OUT=ROOT.parent/"Evidence"/"ux_visual_audit.json"
pages=("index.html","routes.html","planner.html","about.html","contact.html","privacy.html")
widths=(320,375,390,768,1024,1280,1440,1920)
report={"checked_utc":datetime.now(timezone.utc).isoformat(),"browser":"Chrome / Playwright Chromium","themes":["light","dark"],"widths":list(widths),"pages":list(pages),"cases":[],"page_errors":[]}
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_address[1]}/"
try:
  with sync_playwright() as p:
    browser=p.chromium.launch(channel=None if __import__('os').environ.get('CI') else 'chrome',headless=True)
    for theme in ("light","dark"):
      for width in widths:
        page=browser.new_page(viewport={"width":width,"height":1000},color_scheme=theme)
        if theme=="dark": page.add_init_script("localStorage.setItem('carpathian-theme','dark')")
        page.on("pageerror",lambda e:report["page_errors"].append(str(e)))
        for name in pages:
          response=page.goto(base+name,wait_until="domcontentloaded")
          page.wait_for_timeout(80)
          data=page.evaluate("""() => ({width:innerWidth,scroll:document.documentElement.scrollWidth,h1:[...document.querySelectorAll('h1')].length,broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.currentSrc),selects:[...document.querySelectorAll('select')].map(s=>({id:s.id,width:s.getBoundingClientRect().width,container:s.parentElement.getBoundingClientRect().width}))})""")
          checks=[("http",response.status==200), ("no horizontal overflow",data["scroll"]<=width+1), ("one h1",data["h1"]==1), ("images load",not data["broken"]), ("select fits field",all(s["width"]<=s["container"]+1 for s in data["selects"]))]
          for label,ok in checks: report["cases"].append({"page":name,"theme":theme,"width":width,"check":label,"passed":bool(ok),"detail":data if not ok else None})
          if width in (375,1440):
            page.screenshot(path=str(SHOTS/f"ux-{name.removesuffix('.html')}-{theme}-{width}.png"),full_page=True)
        page.close()
    browser.close()
finally:
  server.shutdown()
OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
failed=[x for x in report["cases"] if not x["passed"]]
print(f"{len(report['cases'])-len(failed)}/{len(report['cases'])} checks passed; failures={len(failed)}; page errors={len(report['page_errors'])}")
if failed or report["page_errors"]: raise SystemExit(1)
