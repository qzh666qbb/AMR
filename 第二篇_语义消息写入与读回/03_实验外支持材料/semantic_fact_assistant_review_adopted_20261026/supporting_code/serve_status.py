"""Serve the completed review on loopback, without serving private case payloads."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

BUNDLE = Path(__file__).resolve().parents[1]
VIEW = BUNDLE / "review-status"
PUBLIC_ROOT_FILES = {
    "REPORT.md", "RESULT.json", "STATUS.json", "START.md",
    "SHA256.json", "SOURCE_SHA256.json", "VALIDATION.json",
}


class StatusHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "font-src 'self'; object-src 'none'; frame-ancestors 'none'")
        super().end_headers()

    def send_head(self):
        requested = unquote(urlsplit(self.path).path)
        if requested in {"/", "/index.html", "/review.html", "/review-status/"}:
            self.send_response(302)
            self.send_header("Location", "/review-status/review-status.html")
            self.end_headers()
            return None
        candidate = (BUNDLE / requested.lstrip("/")).resolve()
        try:
            relative = candidate.relative_to(BUNDLE)
        except ValueError:
            self.send_error(404)
            return None
        root_file = len(relative.parts) == 1 and relative.name in PUBLIC_ROOT_FILES
        view_file = (
            relative.parts[:1] == ("review-status",)
            and (relative == Path("review-status/review-status.html")
                 or relative.parts[1:2] in {("assets",), ("_shared",)})
            and candidate.suffix in {".js", ".css", ".csv", ".ttf", ".txt", ".json", ".html"}
            and not any(part.startswith(".") for part in relative.parts)
        )
        if not candidate.is_file() or not (root_file or view_file):
            self.send_error(404)
            return None
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=60499)
    args = parser.parse_args()
    server = ThreadingHTTPServer(
        ("127.0.0.1", args.port), partial(StatusHandler, directory=str(BUNDLE)))
    print(f"Completed review: http://127.0.0.1:{args.port}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
