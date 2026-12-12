"""Audit each public final-project page with Lab 12's mobile settings."""
import json
import subprocess
import threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import gettempdir

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT.parent / "Evidence"
EVIDENCE.mkdir(exist_ok=True)
node = Path(gettempdir()) / "lab12-node" / "node-v24.24.0-win-x64" / "node.exe"
cli = Path(gettempdir()) / "lab12-lighthouse-tools" / "node_modules" / "lighthouse" / "cli" / "index.js"
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_address[1]}/"
summary = {"checked_utc":datetime.now(timezone.utc).isoformat(),"settings":"Lighthouse 13.7.0, mobile 412×823, deviceScaleFactor 1.75, simulated throttling","pages":{}}
try:
    for page in ("index.html","routes.html","planner.html","about.html","contact.html"):
        out = EVIDENCE / f"lighthouse_{page.removesuffix('.html')}"
        result = subprocess.run([str(node),str(cli),base+page,
            "--only-categories=performance,accessibility,best-practices,seo", "--form-factor=mobile",
            "--screenEmulation.mobile=true","--screenEmulation.width=412","--screenEmulation.height=823",
            "--screenEmulation.deviceScaleFactor=1.75","--output=json","--output=html",
            f"--output-path={out}","--chrome-flags=--headless --no-sandbox --disable-gpu"],
            capture_output=True,text=True,timeout=180)
        if result.returncode: raise RuntimeError(f"{page}: {result.stderr[-3000:]}")
        report = json.loads(Path(str(out)+".report.json").read_text(encoding="utf-8"))
        summary["pages"][page] = {"scores":{key:round(value["score"]*100) for key,value in report["categories"].items()},
            "metrics":{key:report["audits"][key]["displayValue"] for key in ("first-contentful-paint","largest-contentful-paint","total-blocking-time","cumulative-layout-shift")},
            "json":out.name+".report.json", "html":out.name+".report.html"}
        print(page, summary["pages"][page]["scores"], flush=True)
finally:
    server.shutdown()
    (EVIDENCE / "lighthouse_final_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
