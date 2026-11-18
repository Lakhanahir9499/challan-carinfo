from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json, os, re, requests

URL = "https://api-ct.carinfo.app/gw/plt/bffctsvc/api/v1/pages/challan/guest/search"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Mobile Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "gzip, deflate",
    "sec-ch-ua-platform": "\"Android\"",
    "source": "m-web",
    "sec-ch-ua": "\"Not;A=Brand\";v=\"8\", \"Chromium\";v=\"150\", \"Brave\";v=\"150\"",
    "x-tenant-id": "CI_INDIA",
    "sec-ch-ua-mobile": "?1",
    "sec-gpc": "1",
    "accept-language": "en-US,en;q=0.8",
    "origin": "https://www.carinfo.app",
    "sec-fetch-site": "same-site",
    "sec-fetch-mode": "cors",
    "sec-fetch-dest": "empty",
    "referer": "https://www.carinfo.app/",
    "priority": "u=1, i",
}


class handler(BaseHTTPRequestHandler):
    def _send(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)

        api_key = os.environ.get("API_KEY")
        if api_key and q.get("key", [""])[0] != api_key:
            return self._send(401, {"error": "invalid key"})

        reg = (q.get("reg_no") or q.get("regNumber") or [""])[0].upper().strip()
        if not reg:
            return self._send(200, {"status": "ok", "usage": "/?reg_no=HR26EV0001"})
        if not re.fullmatch(r"[A-Z]{2}\d{1,2}[A-Z]{0,3}\d{1,4}", reg):
            return self._send(400, {"error": "invalid reg_no"})

        try:
            r = requests.get(URL, params={"regNumber": reg}, headers=HEADERS, timeout=9)
        except requests.RequestException as e:
            return self._send(504, {"error": "upstream failed", "detail": str(e)})

        try:
            data = r.json()
        except ValueError:
            return self._send(502, {"error": "non-json response", "status": r.status_code,
                                    "preview": r.text[:200]})
        return self._send(r.status_code, data)
