"""Loopback-only review UI; normalize human-written graphs without fact prediction."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import logging
from pathlib import Path
import sys
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    def log_message(self, format, *args):
        # Exclude graph payloads and literal text from logs.
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), format % args))

    def do_GET(self):
        allowed = {"/", "/index.html"}
        if urlparse(self.path).path not in allowed:
            self.send_error(404)
            return
        super().do_GET()

    def do_POST(self):
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + self.headers.get("Host", ""):
            self.respond(403, {"error": "Use the local review page."})
            return
        if self.path != "/api/normalize":
            self.respond(404, {"error": "Unknown route."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 200_000:
                raise ValueError("Graph request size must be 1–200000 bytes.")
            payload = json.loads(self.rfile.read(length))
            literal = payload.get("penman")
            if not isinstance(literal, str) or not literal.strip():
                raise ValueError("Complete PENMAN is required.")
            import penman
            from penman.models.amr import model

            warnings = []

            class Capture(logging.Handler):
                def emit(self, record):
                    warnings.append(record.getMessage())

            logger = logging.getLogger("penman")
            saved = logger.level, logger.propagate
            capture = Capture(logging.WARNING)
            logger.addHandler(capture)
            logger.setLevel(logging.WARNING)
            logger.propagate = False
            try:
                graph_text = "\n".join(
                    line for line in literal.splitlines()
                    if not line.lstrip().startswith("#")
                )
                graph = penman.decode(graph_text, model=model)
                roundtrip = penman.decode(penman.encode(graph, model=model), model=model)
                if graph.top != roundtrip.top or Counter(graph.triples) != Counter(roundtrip.triples):
                    raise ValueError("PENMAN roundtrip differs.")
                errors = model.errors(graph)
                if errors:
                    raise ValueError("AMR structural errors: " + repr(errors))
                if warnings:
                    raise ValueError("PENMAN warnings: " + "; ".join(warnings))
            finally:
                logger.removeHandler(capture)
                logger.setLevel(saved[0])
                logger.propagate = saved[1]
            self.respond(200, {
                "triples": [list(t) for t in graph.triples],
                "top": graph.top,
                "fact_prediction_performed": False,
            })
        except Exception as exc:
            self.respond(400, {"error": str(exc)})

    def respond(self, status, value):
        body = (json.dumps(value, ensure_ascii=False) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8768)
    parser.add_argument("--dependency-path")
    args = parser.parse_args()
    if args.dependency_path:
        sys.path.insert(0, args.dependency_path)
    import penman
    if penman.__version__ != "1.3.1":
        raise RuntimeError("Use frozen penman==1.3.1.")
    handler = partial(Handler, directory=str(ROOT))
    server = HTTPServer(("127.0.0.1", args.port), handler)
    print(f"Review UI: http://127.0.0.1:{args.port}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
