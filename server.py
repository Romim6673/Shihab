#!/usr/bin/env python3
"""Muse Chat web — local server.
Run:  python3 server.py   then open http://localhost:8765
The browser sends your API key to this local server, which forwards it to
api.meta.ai. The key is never stored by the server.
"""
import http.server, urllib.request, urllib.error, os

API = "https://api.meta.ai/v1"
HERE = os.path.dirname(os.path.abspath(__file__))

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            data = open(os.path.join(HERE, "index.html"), "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers(); self.wfile.write(data)
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        if not self.path.startswith("/api/"):
            self.send_response(404); self.end_headers(); return
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        req = urllib.request.Request(
            API + self.path[4:], data=body, method="POST",
            headers={"Content-Type": "application/json",
                     "Authorization": self.headers.get("Authorization", "")})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                self.send_response(r.status)
                self.send_header("Content-Type", r.headers.get("Content-Type", "application/json"))
                self.end_headers()
                while True:
                    chunk = r.read(8192)
                    if not chunk: break
                    self.wfile.write(chunk); self.wfile.flush()
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers(); self.wfile.write(data)
        except Exception as e:
            data = ('{"error":{"message":"%s"}}' % str(e).replace('"', "'")).encode()
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers(); self.wfile.write(data)

if __name__ == "__main__":
    print("Muse Chat চলছে: http://localhost:8765  (বন্ধ করতে Ctrl+C)")
    http.server.ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
