#!/usr/bin/env python3
"""
免客气（No-Go Table Pro）可选本地代理与抓取服务
仅使用 Python 3 标准库，零外部依赖。
启动方式：
    python3 scraper_server.py
然后访问：
    http://localhost:8765
"""

import json
import urllib.parse
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class NoGoHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/geocode":
            qs = urllib.parse.parse_qs(parsed.query)
            q = (qs.get("q") or [""])[0].strip()
            if not q:
                self._send_json(400, {"error": "missing query parameter q"})
                return
            url = (
                "https://nominatim.openstreetmap.org/search?format=json&limit=1&q="
                + urllib.parse.quote(q)
            )
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "NoGoTableLocalHelper/1.0"},
            )
            try:
                with urllib.request.urlopen(req, timeout=8) as resp:
                    body = resp.read().decode("utf-8")
                    self._send_json(200, json.loads(body))
            except Exception as exc:
                self._send_json(502, {"error": str(exc)})
            return

        super().do_GET()

    def _send_json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    host, port = "127.0.0.1", 8765
    print(f"免客气本地服务已启动：http://{host}:{port}")
    ThreadingHTTPServer((host, port), NoGoHandler).serve_forever()
