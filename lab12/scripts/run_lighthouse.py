"""Repeat the Lab 12 mobile Lighthouse audit on the current local build."""
import json
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import gettempdir

root = Path(__file__).resolve().parents[1]
out = root / "evidence" / "selfwork" / "lighthouse_current"
out.parent.mkdir(parents=True, exist_ok=True)
node = Path(gettempdir()) / "lab12-node" / "node-v24.24.0-win-x64" / "node.exe"
cli = Path(gettempdir()) / "lab12-lighthouse-tools" / "node_modules" / "lighthouse" / "cli" / "index.js"
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(root)))
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_address[1]}/"
try:
    result = subprocess.run([str(node), str(cli), url,
        "--only-categories=performance,accessibility,best-practices,seo",
        "--form-factor=mobile", "--screenEmulation.mobile=true",
        "--screenEmulation.width=412", "--screenEmulation.height=823",
        "--screenEmulation.deviceScaleFactor=1.75",
        "--output=json", "--output=html", f"--output-path={out}",
        "--chrome-flags=--headless --no-sandbox --disable-gpu"], capture_output=True, text=True, timeout=180)
    if result.returncode:
        raise RuntimeError(result.stderr[-3000:])
    report = json.loads(out.with_suffix(".report.json").read_text(encoding="utf-8"))
    metrics = {key: report["audits"][key].get("numericValue") for key in
        ("first-contentful-paint", "largest-contentful-paint", "total-blocking-time", "cumulative-layout-shift")}
    summary = {"requestedUrl": url, "finalUrl": report["finalDisplayedUrl"],
        "categories": {key: round(value["score"] * 100) for key, value in report["categories"].items()},
        "metrics": metrics, "configSettings": report["configSettings"]}
    (out.parent / "lighthouse_current_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"categories": summary["categories"], "metrics": metrics}, ensure_ascii=False))
finally:
    server.shutdown()
