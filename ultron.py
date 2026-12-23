"""Loopback-only desktop launcher. Requires Python 3.11+."""
import json
import os
import secrets
import threading
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8771
ORIGIN = f"http://{HOST}:{PORT}"
KEY = os.getenv("OPENAI_API_KEY")
TOKEN = secrets.token_hex(32)
BUSY = threading.BoundedSemaphore(1)
PAGE = Path(__file__).with_name("index.html").read_bytes()


def ask(messages):
    payload = dict(model=os.getenv("ULTRON_MODEL", "gpt-4.1-mini"),
                   instructions="You are Ultron, a concise personal assistant. You cannot take actions or access local data. Never claim you did.",
                   input=messages, store=False, max_output_tokens=500)
    request = urllib.request.Request("https://api.openai.com/v1/responses",
                                     json.dumps(payload).encode(),
                                     {"Authorization": "Bearer " + KEY,
                                      "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    return "\n".join(c["text"] for item in result["output"]
                     for c in item.get("content", []) if c.get("type") == "output_text")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body=b"", mime="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def valid(self):
        return self.headers.get("Host") == ORIGIN.split("//")[1]

    def do_GET(self):
        if not self.valid() or self.path != "/":
            return self.reply(404)
        self.reply(200, PAGE.replace(b"__SESSION__", TOKEN.encode() if KEY else b""), "text/html")

    def do_POST(self):
        if not (self.valid() and KEY and self.path == "/ask" and
                self.headers.get("Origin") == ORIGIN and self.headers.get("X-Session") == TOKEN):
            return self.reply(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 48000:
                return self.reply(413)
            messages = json.loads(self.rfile.read(size))
            if not (isinstance(messages, list) and 1 <= len(messages) <= 9 and
                    all(isinstance(m, dict) and set(m) == {"role", "content"} and
                        m["role"] == ("assistant" if i % 2 else "user") and
                        isinstance(m["content"], str) and 0 < len(m["content"]) <= 4000
                        for i, m in enumerate(messages)) and len(messages) % 2):
                return self.reply(400)
        except ValueError:
            return self.reply(400)
        if not BUSY.acquire(False):
            return self.reply(429)
        try:
            answer = ask(messages)
            if not answer:
                raise ValueError()
        except (OSError, ValueError, KeyError, TypeError):
            return self.reply(502)
        finally:
            BUSY.release()
        self.reply(200, answer.encode())


if __name__ == "__main__":
    with ThreadingHTTPServer((HOST, PORT), Handler) as server:
        print("Ultron running at", ORIGIN, "- Ctrl+C to stop")
        webbrowser.open(ORIGIN)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
