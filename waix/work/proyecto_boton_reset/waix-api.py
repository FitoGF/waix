import json
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler

STEP = [""]
COLMENA_JOBS = [0]
_CL = threading.Lock()

class WaixHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/api/reset":
            with _CL:
                STEP[0] = ""
                COLMENA_JOBS[0] = 0
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True}).encode())
        elif self.path == "/api/vault/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        elif self.path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == "__main__":
    server = HTTPServer(("localhost", 8080), WaixHandler)
    server.serve_forever()
