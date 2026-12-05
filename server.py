"""NeuroRoute demo server — standard library only.

  python server.py                 # mock mode (no AWS), http://127.0.0.1:8000
  python server.py --live          # real Bedrock calls (needs `aws login --profile reportgen`)
  python server.py --port 9000

  GET  /             the animated walkthrough + live chat (briefing/neuroroute_journey.html)
  GET  /api/health   {"ok": true, "mode": "mock" | "live"}
  POST /api/ask      body {"query": "..."}  ->  NDJSON stream, one event per line (see neuroroute/stream.py)

The page auto-detects this server and animates each event as it arrives.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import queue
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / "briefing" / "neuroroute_journey.html"
MAX_QUERY_CHARS = 2000


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="real Bedrock calls instead of mock")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()

    # Env before importing the package so config picks it up (same as run.py).
    os.environ["NEUROROUTE_MODE"] = "live" if a.live else os.getenv("NEUROROUTE_MODE", "mock")

    from neuroroute import config, controller
    from neuroroute.contracts import Query

    # One long-lived event loop: bedrock.py holds a module-level asyncio.Semaphore that must stay on one loop.
    loop = asyncio.new_event_loop()
    threading.Thread(target=loop.run_forever, daemon=True, name="neuroroute-loop").start()

    class Handler(BaseHTTPRequestHandler):
        server_version = "NeuroRoute"

        def log_message(self, fmt, *args):        # one quiet line per request
            print(f"{self.address_string()}  {fmt % args}")

        def _cors(self):
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

        def _json(self, code: int, obj: dict):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers()
            self.wfile.write(body)

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/index.html"):
                body = PAGE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif path == "/api/health":
                self._json(200, {"ok": True, "mode": config.MODE})
            else:
                self._json(404, {"error": "not found"})

        def do_POST(self):
            if self.path.split("?")[0] != "/api/ask":
                return self._json(404, {"error": "not found"})
            try:
                n = int(self.headers.get("Content-Length") or 0)
                text = str(json.loads(self.rfile.read(n) or b"{}").get("query", "")).strip()
            except (ValueError, AttributeError):
                return self._json(400, {"error": "body must be JSON like {\"query\": \"...\"}"})
            if not text or len(text) > MAX_QUERY_CHARS:
                return self._json(400, {"error": f"query must be 1-{MAX_QUERY_CHARS} characters"})

            events: queue.Queue = queue.Queue()

            async def job():
                try:
                    await controller.run(Query(text), on_event=events.put)
                except Exception as e:             # surface it to the UI instead of a dead stream
                    events.put({"type": "error", "message": f"{type(e).__name__}: {e}"})
                finally:
                    events.put(None)

            fut = asyncio.run_coroutine_threadsafe(job(), loop)
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Accel-Buffering", "no")
            self._cors()
            self.end_headers()
            try:
                while (ev := events.get()) is not None:
                    self.wfile.write((json.dumps(ev) + "\n").encode())
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                fut.cancel()                        # the viewer left; stop spending

    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    srv.daemon_threads = True
    print(f"NeuroRoute  mode={config.MODE}  ->  http://{a.host}:{a.port}/")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()
