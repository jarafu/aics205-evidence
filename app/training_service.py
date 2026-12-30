#!/usr/bin/env python3
"""ICDFA AICS-205 - localhost-only synthetic web service for supervised testing."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

RECORDS = {
    "1": {"case": 1, "owner": "learner", "description": "Fictional approved training case"},
    "2": {"case": 2, "owner": "research-team", "description": "Fictional restricted case data"},
}
PERMISSIONS = {"viewer-lab-token": {"1"}, "owner-lab-token": {"1", "2"}}

class Handler(BaseHTTPRequestHandler):
    mode = "baseline"

    def log_message(self, fmt, *args):
        return

    def respond(self, status, obj):
        data = json.dumps(obj, sort_keys=True).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        route = urlsplit(self.path)
        args = parse_qs(route.query)
        if route.path == "/health":
            return self.respond(200, {"status": "ready", "training_only": True, "mode": self.mode})
        if route.path == "/report":
            case = args.get("case", [""])[0]
            if case not in RECORDS:
                return self.respond(404, {"error": "unknown fictional case"})
            if self.mode == "hardened":
                token = self.headers.get("X-Lab-Token", "")
                if case not in PERMISSIONS.get(token, set()):
                    return self.respond(403, {"error": "restricted case"})
            return self.respond(200, RECORDS[case])
        if route.path == "/quote":
            try:
                units = int(args.get("units", [""])[0])
            except ValueError:
                return self.respond(400, {"error": "units must be an integer"})
            if self.mode == "hardened" and not (1 <= units <= 50):
                return self.respond(400, {"error": "units outside allowed range 1-50"})
            return self.respond(200, {"units": units, "sample_quote": units * 5})
        return self.respond(404, {"error": "unknown route"})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["baseline", "hardened"], default="baseline")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    if not (1024 <= args.port <= 65535):
        p.error("Use a port between 1024 and 65535")
    handler = type("TrainingHandler", (Handler,), {"mode": args.mode})
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"AICS-205 synthetic service on 127.0.0.1:{args.port} ({args.mode})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
