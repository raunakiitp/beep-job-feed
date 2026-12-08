"""Tiny read-only HTTP API over the job feed. Standard library only.

Run:  python app.py        (PORT env var optional, default 8000)

Endpoints:
    GET /health                     -> {"status": "ok", "jobs_loaded": N}
    GET /jobs                       -> {"jobs": [...], "count": N}
    GET /jobs?city=Pune             -> city filter (aliases/case-insensitive)
    GET /jobs?q=analyst             -> case-insensitive title substring
    GET /jobs?fresher_only=false    -> include non-fresher posts (default true)
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "jobs.json")

FALSE_VALUES = {"0", "false", "no", "off"}


def as_bool(raw, default=True):
    """Parse a query-string flag; missing value keeps the default."""
    if raw is None:
        return default
    return raw.strip().lower() not in FALSE_VALUES


class JobHandler(BaseHTTPRequestHandler):
    jobs = []  # loaded once at startup

    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        def first(name, default=None):
            values = params.get(name)
            return values[0] if values else default

        if parsed.path in ("/health", "/healthz"):
            self.send_json({"status": "ok", "jobs_loaded": len(self.jobs)})
            return

        if parsed.path != "/jobs":
            self.send_json(
                {"error": "not found", "path": parsed.path, "try": ["/jobs", "/health"]},
                status=404,
            )
            return

        try:
            jobs = search(
                self.jobs,
                city=first("city"),
                role_contains=first("q"),
                fresher_only=as_bool(first("fresher_only")),
            )
        except (ValueError, KeyError) as exc:  # malformed record or bad flag
            self.send_json({"error": "bad request", "detail": str(exc)}, status=400)
            return

        self.send_json({"jobs": jobs, "count": len(jobs)})


def main():
    port = int(os.environ.get("PORT", "8000"))
    JobHandler.jobs = load(DATA_PATH)
    server = ThreadingHTTPServer(("127.0.0.1", port), JobHandler)
    print(f"loaded {len(JobHandler.jobs)} jobs from {DATA_PATH}")
    print(f"listening on http://127.0.0.1:{port}/jobs")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopping")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
